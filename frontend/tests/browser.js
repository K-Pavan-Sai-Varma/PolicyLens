import assert from 'node:assert/strict'
import {spawn} from 'node:child_process'
import {chromium} from 'playwright-core'
import {preview} from 'vite'

const web = 'http://127.0.0.1:4173'
const site=process.env.POLICYLENS_STATIC
const api = site ? web : 'http://127.0.0.1:8000'
const server = await preview({build:{outDir:site || 'dist'},preview:{host:'127.0.0.1',port:4173,strictPort:true}})
let browser, backend
try {
  browser = await chromium.launch({executablePath:process.env.CHROME_PATH ||
    'C:/Program Files/Google/Chrome/Application/chrome.exe'})
  const page = await browser.newPage()
  page.setDefaultTimeout(5000)
  const errors = []
  page.on('pageerror',e=>errors.push(e.message))
  const see = text=>page.getByText(text,{exact:true}).first().waitFor()
  const click = name=>page.getByRole('button',{name}).first().click()
  const box = page.getByRole('textbox')
  async function ask(text){
    await box.fill(text)
    await box.press('Enter')
  }
  async function fit(width,height){
    await page.setViewportSize({width,height})
    assert.ok(await page.evaluate(()=>[document.documentElement,...document.querySelectorAll('main,footer,dialog[open]')]
      .every(el=>el.scrollWidth<=el.clientWidth+1)))
  }
  let local=false, reply, payload, latestSession, latestConversation
  let readiness='starting', posts=0
  await page.route('**/*',async route=>{
    const request=route.request()
    const url=new URL(request.url())
    if(url.origin===web && !['/health','/ready','/api/chat'].includes(url.pathname)) return route.continue()
    if(url.origin!==api) return route.abort()
    if(local) return route.continue()
    const json = (data,status=200)=>route.fulfill({status,json:data,headers:{'Access-Control-Allow-Origin':web,'Access-Control-Expose-Headers':'Retry-After','Retry-After':'2'}})
    if(url.pathname==='/health') return readiness==='offline'?route.abort():json({status:'ok'})
    if(url.pathname==='/ready') return readiness==='starting'?json({code:'not_ready'},503):json({status:'ready'})
    posts++
    latestSession=request.headers()['x-policylens-session']
    latestConversation=request.headers()['x-policylens-conversation']
    payload=request.postDataJSON()
    if(reply==='network') return route.abort()
    if(reply==='slow') await new Promise(resolve=>setTimeout(resolve,650))
    return json(reply.body || {},reply.status)
  })
  await page.goto(web)
  await page.locator('h1').waitFor()
  assert.equal(await page.locator('header [role=status]').count(),0)
  await ask('startup draft')
  await see('Connecting to PolicyLens…')
  await see(/still starting/)
  assert.equal(await box.inputValue(),'startup draft')
  readiness='offline'
  await box.press('Enter')
  await see(/Cannot reach/)
  assert.equal(posts,0)
  readiness='ready'
  reply={body:{status:'insufficient',answer:'Test recovery',citations:[]}}
  await box.press('Enter')
  await see('Test recovery')
  assert.equal(posts,1)
  const initialSession=latestSession, initialConversation=latestConversation
  assert.ok(initialSession && initialConversation)
  assert.equal(await page.getByText(/API ready|API offline|still starting|Cannot reach/i).count(),0)
  await click('New chat')
  for(const [w,h] of [[320,640],[390,844],[1440,900]]){
    await fit(w,h)
    if(process.env.CAPTURE) await page.screenshot({path:'../.cache/web'+w+'.png'})
  }
  const clarification={status:'clarify',answer:'Test choice?',choices:['one','two'],
    session_id:'a'.repeat(43),citations:[]}
  reply={body:clarification}
  await click(/Leave & attendance/)
  await see('one')
  assert.ok(payload.question)
  assert.equal(latestSession,initialSession)
  assert.notEqual(latestConversation,initialConversation)
  const activeConversation=latestConversation
  reply={status:429,body:{code:'rate_limit'}}
  await click('one')
  await see(/Try again in 2 seconds/)
  assert.ok(await page.getByRole('button',{name:'one',exact:true}).isDisabled())
  reply={body:{...clarification,session_id:'b'.repeat(43),choices:[],answer:'Test detail?'}}
  await click('one')
  await see('Test detail?')
  assert.equal(latestConversation,activeConversation)
  assert.deepEqual(payload,{session_id:clarification.session_id,reply:'one'})
  const citation = page=>({document_id:'AGT-01',document_name:'Fixture',section:'Rule',section_id:'S1',
    page,policy_version:'1.0',effective_date:'2026-01-01',excerpt:'Test excerpt '+page,
    url:'/api/policies/AGT-01#page='+page,download_url:'/api/policies/AGT-01/download'})
  reply={body:{status:'answer',answer:'**Test**\n\n- list\n\n|A|B|\n|---|---|\n|1|2|\n\n[unsafe](https://example.org) ![pixel](https://example.org)',
    citations:[citation(1),citation(2)]}}
  await ask('detail')
  await page.locator('td').first().waitFor()
  assert.deepEqual(payload,{session_id:'b'.repeat(43),reply:'detail'})
  assert.equal(await page.locator('article li').count(),1)
  assert.equal(await page.locator('article a[href^="https"],article img[src^="https"]').count(),0)
  await fit(320,640)
  await click(/1 Fixture/)
  await click('Source 2')
  await see('Test excerpt 2')
  await fit(320,640)
  assert.equal(await page.getByText(/View PDF/).getAttribute('href'),api+citation(2).url)
  assert.equal(await page.getByText('Download PDF').getAttribute('href'),api+citation(2).download_url)
  await page.keyboard.press('Escape')
  for(const status of ['insufficient','refuse']){
    reply={body:{status,answer:'Test '+status,citations:[]}}
    await ask('test')
    await see('Test '+status)
    assert.deepEqual(payload,{question:'test'})
  }
  for(const [status,code,match] of [[503,'generation_unavailable',/temporarily unavailable/],
    [429,'quota_demo',/does not reset automatically/],[429,'quota_daily',/00:00 UTC/],[503,'quota_exhausted',/answer limit/],[409,'session_expired',/expired/],[0,'',/Cannot reach/]]){
    reply=status?{status,body:{code}}:'network'
    await ask('test')
    await see(match)
  }
  reply={status:429,body:{code:'rate_limit'}}
  await ask('preserve draft')
  await see(/Try again in 2 seconds/)
  assert.equal(await box.inputValue(),'preserve draft')
  assert.ok(await page.getByRole('button',{name:'Send message'}).isDisabled())
  await page.locator('.delay').waitFor({state:'hidden'})
  reply='slow'
  await ask('reset')
  await see('Checking policies…')
  await click('New chat')
  await page.waitForTimeout(800)
  assert.equal(await page.locator('article,[role=alert],.bubble').count(),0)
  console.log('Mock browser scenarios passed')
  if(process.argv.includes('--local')){
    assert.equal(await fetch(api+'/health').then(()=>true,()=>false),false,'Stop existing API before local test')
    backend=spawn('.venv/Scripts/python.exe',['-B','-m','uvicorn','app.api.main:app',
      '--host','127.0.0.1','--port','8000','--no-access-log','--no-proxy-headers'],{
      cwd:'..',windowsHide:true,stdio:'inherit',env:{...process.env,POLICYLENS_LIVE:'false',
        POLICYLENS_ORIGINS:JSON.stringify([web]),HF_HUB_OFFLINE:'1'}})
    for(let i=0;i<90;i++){
      assert.equal(backend.exitCode,null)
      if(await fetch(api+'/ready').then(r=>r.json(),()=>null).then(b=>b?.code==='generation_disabled')) break
      await page.waitForTimeout(1000)
    }
    local=true
    await page.reload()
    await page.locator('h1').waitFor()
    await click(/Travel & expenses/)
    await click(/^domestic$/i)
    await see(/provide answers right now/)
    for(const path of [citation(2).url,citation(2).download_url]){
      const result=await page.request.get(api+path)
      assert.equal((await result.body()).subarray(0,4).toString(),'%PDF')
    }
    console.log('Local disabled FastAPI clarification, follow-up and both PDF endpoints passed')
  }
  assert.deepEqual(errors,[])
} finally {
  backend?.kill()
  await browser?.close()
  server.httpServer.close()
}
