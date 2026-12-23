// Vite exposes only a public API origin. Allow same-origin Preview authentication only. Reject redirects.
export function apiOrigin(value) {
  const url = new URL(value)
  if (!['http:', 'https:'].includes(url.protocol) || url.username || url.password ||
      url.pathname !== '/' || url.search || url.hash) throw new Error('Expected an HTTP API origin')
  return url.origin
}

export const origin = apiOrigin(import.meta.env?.VITE_API_URL === 'same-origin'
  ? window.location.origin : import.meta.env?.VITE_API_URL || 'http://127.0.0.1:8000')

export function sourceLinks(citation) {
  const { document_id, page, url, download_url } = citation
  const path = '/api/policies/' + document_id
  if (!/^AGT-\d{2}$/.test(document_id) || !Number.isSafeInteger(page) || page < 1 ||
      url !== path + '#page=' + page || download_url !== path + '/download') {
    throw new Error('Invalid citation')
  }
  return { view: origin + url, download: origin + download_url }
}

export function parseReply(data) {
  const text = value => typeof value === 'string' && value.trim().length > 0
  const choices = data.choices ?? []
  if (!['answer','insufficient','clarify','refuse'].includes(data.status) ||
      !text(data.answer) || !Array.isArray(data.citations) ||
      (data.status === 'answer' && !data.citations.length) ||
      (data.status === 'clarify' && (!/^[\w-]{43}$/.test(data.session_id) ||
        !Array.isArray(choices) || !choices.every(text)))) throw new Error('Invalid response')
  for (const c of data.citations) {
    if (![c.document_name,c.section,c.policy_version,c.excerpt].every(text)) throw new Error('Invalid source')
    sourceLinks(c)
  }
  return { status: data.status, answer: data.answer, citations: data.citations,
    follow: data.status === 'clarify' ? { id: data.session_id, choices } : null }
}

export function errorMessage(status, code) {
  if (status === 409) return 'This follow-up expired. Please ask your original question again.'
  if (status === 422 || status === 413) return 'Check your input and try a shorter question.'
  if (code === 'quota_demo') return 'All demo attempts have been used. This allowance does not reset automatically. Ask the demo owner to renew access.'
  if (code === 'quota_daily') return 'The daily answer limit resets at 00:00 UTC. Try again after that if access is enabled.'
  if (code === 'quota_tokens') return 'This request exceeds the remaining demo budget. Try a shorter question now or ask the demo owner to renew access.'
  if (code === 'quota_size') return 'This request is too long. Shorten your question and try again now.'
  if (code === 'quota_rolling') return 'The rolling usage limit has been reached. Allow up to 24 hours for capacity to return.'
  if (code === 'quota_exhausted') return 'The answer limit is unavailable. Contact the demo owner before trying again.'
  if (status === 429) return 'Too many requests. Please try again shortly.'
  if (code === 'generation_disabled') return 'PolicyLens can’t provide answers right now. Please try again later.'
  if (code === 'generation_unavailable') return 'PolicyLens is temporarily unavailable. Please try again later.'
  if (code === 'runtime_failed' || code === 'accounting_unavailable') return 'PolicyLens is temporarily unavailable. Please try again later.'
  if (code === 'not_ready') return 'PolicyLens is still starting. Please try again shortly.'
  if (status === 503) return 'PolicyLens is temporarily unavailable. Please try again later.'
  return 'The request failed. Please try again later.'
}

const options = { credentials: 'same-origin', redirect: 'error', cache: 'no-store' }

export async function connection(signal) {
  try {
    const health = await fetch(origin + '/health', { ...options, signal })
    if (!health.ok || (await health.json()).status !== 'ok') return 'offline'
    const ready = await fetch(origin + '/ready', { ...options, signal })
    const body = await ready.json()
    if (ready.ok && body.status === 'ready') return 'ready'
    if (body.code === 'generation_disabled') return 'disabled'
    return body.code === 'not_ready' ? 'starting' : 'offline'
  } catch { return 'offline' }
}

// Ephemeral abuse-control bucket, independent of clarification tokens.
const session = crypto.randomUUID()
let conversation = crypto.randomUUID()
export function newConversation(){
  conversation = crypto.randomUUID()
}

export async function chat(input, follow, signal) {
  const body = follow ? { session_id: follow.id, reply: input } : { question: input }
  let response
  try {
    response = await fetch(origin + '/api/chat', { ...options, method: 'POST', signal,
      headers: { 'Content-Type': 'application/json', 'X-PolicyLens-Session': session,
        'X-PolicyLens-Conversation': conversation }, body: JSON.stringify(body) })
  } catch {
    return { error: signal.reason?.name === 'TimeoutError' ? 'The request timed out. Please try later.'
      : 'Cannot reach PolicyLens. Check your connection and try again.' }
  }
  const data = await response.json().catch(() => null)
  if (response.status === 429 && !String(data?.code).startsWith('quota_')) {
    const seconds = Number(response.headers.get('Retry-After'))
    return { wait: Number.isFinite(seconds) && seconds > 0 ? Math.ceil(seconds) : 1 }
  }
  if (!response.ok) return { error: errorMessage(response.status, data?.code) }
  try { return parseReply(data) }
  catch { return { error: 'The response could not be verified. Please try again later.' } }
}
