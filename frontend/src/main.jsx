import React, {useEffect, useRef, useState} from 'react'
import {createRoot} from 'react-dom/client'
import Markdown from 'react-markdown'
import gfm from 'remark-gfm'
import '@fontsource-variable/inter'
import {chat, connection, newConversation, sourceLinks} from './api'
import './style.css'

const paths = {
  calendar:'M4 5h16v16H4z M8 3v4m8-4v4M4 10h16M8 14h1m3 0h1m3 0h1m-9 3h1m3 0h1',
  home:'M2 11l10-8 10 8M5 9v12h5v-7h4v7h5V9',
  plane:'M3 10l7 1 8-8q4-1 3 3l-8 8 1 7-2 1-3-6-4 3-2-2 3-4-5-2z',
  heart:'M12 21C-6 10 6-2 12 6c6-8 18 4 0 15ZM5 12h4l2-3 2 6 2-3h4',
  arrow:'M6 18 18 6M6 6h12v12', send:'M12 20V4M5 11l7-7 7 7',
  new:'M12 5H5a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-7M10 11l9-9 3 3-9 9-4 1z',
  close:'M5 5l14 14M5 19 19 5', info:'M12 11v5M12 8h.1M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0'
}
function Icon({name}) {
  return <svg aria-hidden="true" viewBox="0 0 24 24" width="20" height="20" fill="none"
    stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round"><path d={paths[name]}/></svg>
}
function Brand() {
  return <strong className="brand"><img src="/mark.svg" alt=""/>PolicyLens</strong>
}
function useConnection() {
  const [state,set] = useState('checking')
  useEffect(()=>{
    let active = true
    async function check(){
      const value = await connection(AbortSignal.timeout(6000))
      if(active) set(value)
    }
    check()
    // Avoid waking idle serverless instances with recurring background polls.
    const id = import.meta.env.VITE_API_URL === 'same-origin' ? null : setInterval(check,30000)
    return ()=>{ active=false; clearInterval(id) }
  },[])
  return [state,set]
}

const suggestions = [
  ['calendar','Leave & attendance','How many days of annual leave do I get?'],
  ['home','Remote work','Can I work from home during probation?'],
  ['plane','Travel & expenses','What is my hotel limit?'],
  ['heart','Health benefits','Who is covered by my health insurance?']
]
function Welcome({send,waiting}){
  return <section className="welcome">
    <img src="/policies.svg" className="hero" alt=""/>
    <h1>What would you like to know?</h1>
    <p>Ask about Asteron’s HR policies and check the original sources.</p>
    <div className="grid">{suggestions.map(([icon,title,q])=>
      <button disabled={waiting} key={title} onClick={()=>send(q)}>
        <span className="tile"><Icon name={icon}/></span>
        <span><b>{title}</b>{q}</span><Icon name="arrow"/>
      </button>)}</div>
  </section>
}

function Sources({citations}){
  const panel = useRef()
  const [index,set] = useState(0)
  const c = citations[index]
  const links = sourceLinks(c)
  return <>
    <div className="row">{citations.map((item,i)=>
      <button key={i} onClick={()=>{set(i);panel.current.showModal()}}>
        <b>{i+1}</b> {item.document_name} · p. {item.page}
      </button>)}</div>
    <dialog ref={panel} aria-label="Policy sources">
      <div className="bar"><b>Policy sources</b>
        <button aria-label="Close sources" onClick={()=>panel.current.close()}><Icon name="close"/></button></div>
      <div className="row">{citations.map((_,i)=>
        <button key={i} aria-pressed={index===i} onClick={()=>set(i)}>Source {i+1}</button>)}</div>
      <h2>{c.document_name}</h2>
      <p>Page {c.page} · Version {c.policy_version} · Effective {c.effective_date}</p>
      <strong>{c.section_id} {c.section}</strong>
      <blockquote>{c.excerpt}</blockquote>
      <div className="row"><a href={links.view} target="_blank" rel="noreferrer">View PDF · page {c.page} ↗</a>
        <a href={links.download} referrerPolicy="no-referrer">Download PDF</a></div>
    </dialog>
  </>
}

function Message({item}){
  if(item.user) return <div className="bubble">{item.user}</div>
  if(item.error) return <p role="alert">{item.error}</p>
  return <article>
    <Brand/> <small>{{clarify:'Clarification needed', insufficient:'Insufficient evidence', refuse:'Request declined'}[item.status]}</small>
    <Markdown remarkPlugins={[gfm]} skipHtml components={{img:()=>null,a:({children})=>children,
      table:({children})=><div className="scroll"><table>{children}</table></div>}}>{item.answer}</Markdown>
    {!!item.citations.length && <Sources citations={item.citations}/>}
  </article>
}

function App(){
  const [items,update] = useState([])
  const [draft,edit] = useState('')
  const [follow,pending] = useState(null)
  const [busy,loading] = useState(false)
  const [until,block] = useState(0)
  const [now,tick] = useState(Date.now)
  const wait = Math.max(0, Math.ceil((until-now)/1000))
  useEffect(()=>{
    if (!until) return
    const timer = setInterval(()=>{
      tick(Date.now())
      if(Date.now() >= until) block(0)
    },250)
    return ()=>clearInterval(timer)
  },[until])
  const [service,setService] = useConnection()
  const [slow,setSlow] = useState(false)
  useEffect(()=>{
    if(!busy){setSlow(false); return}
    const timer = setTimeout(()=>setSlow(true),5000)
    return ()=>clearTimeout(timer)
  },[busy])
  const [notice,notify] = useState('')
  const request = useRef()
  const thread = useRef()
  const input = useRef()
  const choices = follow?.choices.length > 0

  useEffect(()=>{
    if(!busy && (service==='ready' || service==='disabled')) notify('')
  },[service,busy])

  useEffect(()=>{
    thread.current.scrollTop = thread.current.scrollHeight
  },[items])
  function reset(){
    newConversation()
    request.current?.abort()
    request.current=null
    notify(''); update([]); pending(null); edit(''); loading(false)
    requestAnimationFrame(()=>input.current?.focus())
  }
  async function send(value){
    if(!value.trim() || request.current || wait) return
    const controller = new AbortController()
    request.current=controller
    notify('')
    // Only repeat read-only checks during startup. Never replay a chat POST.
    if(service==='checking' || service==='starting' || service==='offline'){
      loading(true)
      notify('Connecting to PolicyLens…')
      let state
      for(let i=0; i<3; i++){
        if(i) await new Promise(resolve=>setTimeout(resolve,1000))
        if(controller.signal.aborted) return
        state = await connection(AbortSignal.any([controller.signal,AbortSignal.timeout(4000)]))
        if(controller.signal.aborted) return
        if(state==='ready' || state==='disabled') break
      }
      setService(state)
      if(state==='offline' || state==='starting'){
        request.current=null
        loading(false)
        if(!choices) edit(value)
        notify(state==='starting' ? 'PolicyLens is still starting. Please try again shortly.'
          : 'Cannot reach PolicyLens. Check your connection and try again.')
        return
      }
      notify('')
    }
    loading(true); edit(''); pending(null)
    update(list=>[...list,{user:value.trim()}])
    const result = await chat(value.trim(),follow,AbortSignal.any([controller.signal,AbortSignal.timeout(90000)]))
    if(request.current!==controller) return
    request.current=null
    if(result.error) setService('checking')
    if(result.wait){
      const start = Date.now()
      tick(start)
      block(start + result.wait*1000)
      update(list=>list.slice(0,-1))
      pending(follow)
      if(!choices) edit(value)
      loading(false)
      return
    }
    update(list=>[...list,result])
    pending(result.follow); loading(false)
  }
  return <>
    <header><Brand/><span className="subtitle">HR Policy Assistant</span>
      <button onClick={reset}><Icon name="new"/>New chat</button>
    </header>
    <main ref={thread}>
      {items.length ? <section className="thread" role="log" aria-label="Conversation">
        {items.map((item,i)=><Message key={i} item={item}/>)}
        {busy && !notice && <p role="status" className="loading">{slow ? 'Preparing your answer. The first question can take a little longer…' : 'Checking policies…'}</p>}
      </section> : <Welcome send={send} waiting={busy || wait>0}/>}
    </main>
    <footer>
      {notice && <div role="status" className="delay">{notice}</div>}
      {wait>0 && <div role="status" className="delay">
        Too many requests. Try again in {wait} {wait===1?'second':'seconds'}.
      </div>}
      {follow && <div className="row">{follow.choices.map(choice=>
        <button disabled={busy || wait>0} key={choice} onClick={()=>send(choice)}>{choice.replaceAll('_',' ')}</button>)}
        <button disabled={busy} onClick={()=>{pending(null); notify('')}}>Cancel follow-up</button></div>}
      {!choices && <form onSubmit={e=>{e.preventDefault(); send(draft)}}>
        <textarea ref={input} disabled={busy} rows="1" aria-label="Message" maxLength={follow?300:1000}
          placeholder={follow?'Reply to the clarification…':'Ask a question about HR policies…'}
          value={draft} onChange={e=>edit(e.target.value)}
          onKeyDown={e=>{
            if(e.key==='Enter' && !e.shiftKey && !e.nativeEvent.isComposing){
              e.preventDefault()
              send(draft)
            }
          }}/>
        <button disabled={busy||wait>0||!draft.trim()} aria-label="Send message"><Icon name="send"/></button>
      </form>}
      <div className="notice"><Icon name="info"/>Demo using synthetic HR policies. Answers may be incomplete or incorrect.</div>
    </footer>
  </>
}
createRoot(document.getElementById('root')).render(<App/>)
