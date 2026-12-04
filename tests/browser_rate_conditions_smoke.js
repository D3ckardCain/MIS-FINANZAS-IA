'use strict';
const {spawn,spawnSync}=require('node:child_process');
const fs=require('node:fs');const os=require('node:os');const path=require('node:path');const assert=require('node:assert/strict');
const delay=ms=>new Promise(resolve=>setTimeout(resolve,ms));
const timeout=(promise,ms=30000)=>Promise.race([promise,new Promise((_,reject)=>setTimeout(()=>reject(Error('Tiempo de espera agotado')),ms))]);
(async()=>{
  assert.equal(typeof WebSocket,'function','Se requiere WebSocket nativo de Node');
  const candidates=process.platform==='win32'?[path.join(process.env.PROGRAMFILES||'C:/Program Files','Google/Chrome/Application/chrome.exe'),path.join(process.env['PROGRAMFILES(X86)']||'C:/Program Files (x86)','Google/Chrome/Application/chrome.exe'),path.join(process.env.LOCALAPPDATA||'','Google/Chrome/Application/chrome.exe')]:[];
  const finder=process.platform==='win32'?'where.exe':'which';
  const chrome=process.env.CHROME_BIN||candidates.find(fs.existsSync)||['google-chrome','google-chrome-stable','chromium','chromium-browser'].find(bin=>spawnSync(finder,[bin]).status===0);
  assert.ok(chrome,'Chrome no está instalado en este ejecutor');
  const profile=fs.mkdtempSync(path.join(os.tmpdir(),'rate-conditions-chrome-'));
  let app,browser,ws,closeBrowser;
  try{
    app=spawn(process.env.FINANZAS_TEST_PYTHON||'python3',['-m','tests.browser_rate_conditions_fixture'],{stdio:['ignore','pipe','pipe']});
    const url=await timeout(new Promise((resolve,reject)=>{let output='';app.stdout.on('data',chunk=>{output+=chunk;const match=output.match(/TEST_URL=(http:\/\/127\.0\.0\.1:\d+)/);if(match)resolve(match[1]);});app.on('error',reject);app.on('exit',()=>reject(Error('Servidor de prueba detenido')));}));
    browser=spawn(chrome,['--headless=new','--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-first-run','--no-default-browser-check','--remote-debugging-port=0','--user-data-dir='+profile,'about:blank'],{detached:true,stdio:['ignore','ignore','pipe']});
    const endpoint=await timeout(new Promise((resolve,reject)=>{let output='';browser.stderr.on('data',chunk=>{output+=chunk;const match=output.match(/DevTools listening on (ws:\/\/[^\s]+)/);if(match)resolve(match[1]);});browser.on('error',reject);browser.on('exit',()=>reject(Error('Chrome de prueba detenido')));}));
    ws=new WebSocket(endpoint);await timeout(new Promise((resolve,reject)=>{ws.addEventListener('open',resolve,{once:true});ws.addEventListener('error',reject,{once:true});}));
    let sequence=0;const pending=new Map(),errors=[];
    ws.addEventListener('message',event=>{const message=JSON.parse(event.data);if(message.id){const task=pending.get(message.id);pending.delete(message.id);if(task)(message.error?task.reject(Error(task.method+': '+message.error.message)):task.resolve(message.result));}else if(message.method==='Runtime.exceptionThrown')errors.push(message.params.exceptionDetails.text);});
    const send=(method,params={},sessionId)=>timeout(new Promise((resolve,reject)=>{const id=++sequence;pending.set(id,{resolve,reject,method});ws.send(JSON.stringify({id,method,params,...(sessionId?{sessionId}:{})}));}));
    closeBrowser=()=>send('Browser.close');
    const {targetId}=await send('Target.createTarget',{url:'about:blank'}),{sessionId}=await send('Target.attachToTarget',{targetId,flatten:true});
    const cmd=(method,params={})=>send(method,params,sessionId);
    const evaluate=async expression=>{const response=await cmd('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(response.exceptionDetails)throw Error(response.exceptionDetails.exception?.description||response.exceptionDetails.text);return response.result.value;};
    const until=async expression=>{for(let i=0;i<300;i++){if(await evaluate(expression))return;await delay(100);}throw Error('No se cumplió condición: '+expression);};
    await cmd('Runtime.enable');await cmd('Page.enable');
    await cmd('Emulation.setDeviceMetricsOverride',{width:1440,height:1000,deviceScaleFactor:1,mobile:false});
    await cmd('Page.navigate',{url});await until('typeof state!=="undefined"&&!!state?.token');
    await evaluate('document.querySelector("#rate-nav").click()');
    await until('!document.querySelector("#rate-conditions").hidden&&document.querySelectorAll(".condition-card").length===12');
    const desktop=await evaluate(`(()=>{const cards=[...document.querySelectorAll('.condition-card')];return {note:document.querySelector('#rate-conditions-content').textContent.slice(0,220),cards:cards.map(card=>({text:card.textContent,href:card.querySelector('a')?.href,rel:card.querySelector('a')?.rel,page:card.querySelector('a')?.textContent,rate:card.querySelector('.condition-rate')?.textContent,rect:card.getBoundingClientRect().width})),width:innerWidth,scroll:document.documentElement.scrollWidth}})()`);
    assert.equal(desktop.cards.length,12);assert.equal(desktop.cards.filter(card=>card.text.includes('persona física')).length,6);assert.equal(desktop.cards.filter(card=>card.text.includes('persona moral')).length,6);
    assert.ok(desktop.cards.every(card=>/2026-04-01/.test(card.text)&&/2026-04-30/.test(card.text)&&/2026-04-01/.test(card.text)&&/^\d+\.\d+%$/.test(card.rate)));
    assert.ok(desktop.cards.every(card=>card.href.startsWith('https://supertasas.com/costosycomisiones-04-26.pdf#page=')&&card.rel.includes('noopener')));
    assert.equal(desktop.cards.filter(card=>card.href.endsWith('page=15')&&card.page.includes('página 15')).length,6);
    assert.equal(desktop.cards.filter(card=>card.href.endsWith('page=16')&&card.page.includes('página 16')).length,6);
    assert.match(desktop.note,/ni calcula rendimientos/i);
    assert.ok(desktop.cards.every(card=>card.rect<=desktop.width+1),JSON.stringify(desktop));
    await cmd('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});await delay(150);
    const mobile=await evaluate('({width:innerWidth,scroll:document.documentElement.scrollWidth,content:document.querySelector("#rate-conditions-content").getBoundingClientRect().width,cards:[...document.querySelectorAll(".condition-card")].map(card=>card.getBoundingClientRect().width)})');
    assert.ok(mobile.scroll<=mobile.width+1,JSON.stringify(mobile));assert.ok(mobile.content<=mobile.width+1,JSON.stringify(mobile));assert.ok(mobile.cards.every(width=>width<=mobile.width+1),JSON.stringify(mobile));
    assert.deepEqual(errors,[]);
    console.log('Chrome tasas históricas desktop/móvil OK: 12 condiciones fechadas, dos segmentos y fuentes oficiales enlazadas');
  }finally{
    if(browser){const closed=browser.exitCode!==null?Promise.resolve():new Promise(resolve=>browser.once('exit',resolve));if(closeBrowser)await Promise.race([closeBrowser().catch(()=>{}),delay(1000)]);try{process.kill(process.platform==='win32'?browser.pid:-browser.pid,'SIGTERM');}catch(error){if(error.code!=='ESRCH')throw error;}await Promise.race([closed,delay(2000)]);}
    if(ws)ws.close();if(app)app.kill();try{fs.rmSync(profile,{recursive:true,force:true,maxRetries:3,retryDelay:200});}catch(error){if(!['ENOTEMPTY','EBUSY'].includes(error.code))throw error;console.log('Perfil sintético temporal pendiente de limpieza.');}
  }
})().catch(error=>{console.error(error);process.exitCode=1;});

