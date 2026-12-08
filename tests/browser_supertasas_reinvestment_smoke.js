'use strict';
const {spawn,spawnSync}=require('node:child_process');
const fs=require('node:fs'),os=require('node:os'),path=require('node:path'),assert=require('node:assert/strict');
const delay=ms=>new Promise(r=>setTimeout(r,ms));
const timeout=(promise,ms=60000)=>Promise.race([promise,new Promise((_,reject)=>setTimeout(()=>reject(Error('Tiempo de espera agotado')),ms).unref())]);
(async()=>{
  assert.equal(typeof WebSocket,'function','Se requiere WebSocket nativo de Node');
  const candidates=process.platform==='win32'?[path.join(process.env.PROGRAMFILES||'C:/Program Files','Google/Chrome/Application/chrome.exe'),path.join(process.env['PROGRAMFILES(X86)']||'C:/Program Files (x86)','Google/Chrome/Application/chrome.exe'),path.join(process.env.LOCALAPPDATA||'','Google/Chrome/Application/chrome.exe')]:[];
  const finder=process.platform==='win32'?'where.exe':'which',chrome=process.env.CHROME_BIN||candidates.find(fs.existsSync)||['google-chrome','google-chrome-stable','chromium','chromium-browser'].find(bin=>spawnSync(finder,[bin]).status===0);
  assert.ok(chrome,'Chrome no está instalado');
  const profile=fs.mkdtempSync(path.join(os.tmpdir(),'supertasas-reinvestment-'));let app,browser,ws,closeBrowser;
  try {
    app=spawn(process.env.FINANZAS_TEST_PYTHON||'python3',['-m','tests.browser_supertasas_fixture'],{stdio:['ignore','pipe','pipe']});
    const {url,id}=await timeout(new Promise((resolve,reject)=>{let out='';app.stdout.on('data',chunk=>{out+=chunk;const u=out.match(/SUPERTASAS_REINVESTMENT_TEST_URL=(http:\/\/127\.0\.0\.1:\d+)/),d=out.match(/SUPERTASAS_REINVESTMENT_NEXT_ID=([a-f0-9]+)/);if(u&&d)resolve({url:u[1],id:d[1]});});app.on('error',reject);app.on('exit',()=>reject(Error('Servidor SuperTasas detenido')));}));
    browser=spawn(chrome,['--headless=new','--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-first-run','--no-default-browser-check','--remote-debugging-port=0','--user-data-dir='+profile,'about:blank'],{detached:true,stdio:['ignore','ignore','pipe']});
    const endpoint=await timeout(new Promise((resolve,reject)=>{let out='';browser.stderr.on('data',chunk=>{out+=chunk;const m=out.match(/DevTools listening on (ws:\/\/[^\s]+)/);if(m)resolve(m[1]);});browser.on('error',reject);browser.on('exit',()=>reject(Error('Chrome de prueba detenido')));}));
    ws=new WebSocket(endpoint);await timeout(new Promise((resolve,reject)=>{ws.addEventListener('open',resolve,{once:true});ws.addEventListener('error',reject,{once:true});}));
    let seq=0;const pending=new Map(),errors=[];ws.addEventListener('message',event=>{const m=JSON.parse(event.data);if(m.id){const task=pending.get(m.id);pending.delete(m.id);if(task)(m.error?task.reject(Error(m.error.message)):task.resolve(m.result));}else if(m.method==='Runtime.exceptionThrown')errors.push(m.params.exceptionDetails.text);});
    const send=(method,params={},sessionId)=>timeout(new Promise((resolve,reject)=>{const id=++seq;pending.set(id,{resolve,reject});ws.send(JSON.stringify({id,method,params,...(sessionId?{sessionId}:{})}));}));closeBrowser=()=>send('Browser.close');
    const {targetId}=await send('Target.createTarget',{url:'about:blank'}),{sessionId}=await send('Target.attachToTarget',{targetId,flatten:true}),cmd=(method,params={})=>send(method,params,sessionId);
    await cmd('Runtime.enable');await cmd('Page.enable');const evaluate=async expression=>{const r=await cmd('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);return r.result.value;};
  const until=async expression=>{for(let i=0;i<200;i++){if(await evaluate(expression))return;await delay(100);}throw Error('No se cumplió: '+expression+' · '+JSON.stringify(await evaluate('({docs:[...document.querySelectorAll("#documents .filename")].map(e=>e.textContent),current:typeof current!=="undefined"?current.id:null,financialPlan:typeof financialPlan!=="undefined"?financialPlan?.institution:null,proposals:typeof financialPlan!=="undefined"?financialPlan?.reinvestment_proposals?.length:null,hidden:document.querySelector("#financial-plan")?.hidden})')));};
    await cmd('Emulation.setDeviceMetricsOverride',{width:1440,height:1000,deviceScaleFactor:1,mobile:false});await cmd('Page.navigate',{url});await until('document.querySelectorAll("#documents .filename").length===2&&busy===false');
    await evaluate(`(()=>{const e=[...document.querySelectorAll('#documents .filename')].find(x=>x.textContent.includes('siguiente FICTICIO'));(e||document.querySelectorAll('#documents .filename')[1]).click()})()`);
    await until('financialPlan?.reinvestment_proposals?.length===1&&document.querySelector("#financial-plan")?.hidden===false');
    assert.equal(await evaluate('financialPlan.reinvestment_proposals[0].status'),'candidate_requires_review');
    const checkbox='input[aria-label^="Confirmar reinversión SuperTasas"]';
    await evaluate(`(()=>{const c=document.querySelector('${checkbox}');c.checked=true;c.dispatchEvent(new Event('change'));})()`);
    assert.equal(await evaluate('document.querySelector("#confirm").hidden'),true,'La selección invalida confirmación previa');
    await evaluate("(()=>{const native=window.fetch.bind(window);window.__hold=false;window.__held=null;window.__planCalls=0;window.fetch=(...args)=>{if(String(args[0]).includes('/plan'))window.__planCalls++;return native(...args).then(async response=>{if(window.__hold&&String(args[0]).includes('/plan')){window.__hold=false;await new Promise(resolve=>window.__held=()=>{window.__held=null;resolve();});}return response;});};})()");
    await evaluate('document.querySelector("#prepare").click()');await delay(100);
    assert.equal(await evaluate('window.__planCalls'),0,'No se prepara antes de aplicar la selección SuperTasas');
    await evaluate("window.__hold=true;[...document.querySelectorAll('#financial-plan button')].find(b=>b.textContent.includes('Aplicar revisión de reinversión SuperTasas')).click()");
    await until('window.__held!==null');await evaluate(`(()=>{const c=document.querySelector('${checkbox}');c.checked=false;c.dispatchEvent(new Event('change'));window.__held()})()`);await delay(100);
    assert.equal(await evaluate('document.querySelector("#confirm").hidden'),true,'Respuesta obsoleta jamás debe reactivar Confirmar');
    assert.equal(await evaluate(`document.querySelector('${checkbox}').checked`),false);
    await evaluate(`(()=>{const c=document.querySelector('${checkbox}');c.checked=true;c.dispatchEvent(new Event('change'));[...document.querySelectorAll('#financial-plan button')].find(b=>b.textContent.includes('Aplicar revisión de reinversión SuperTasas')).click()})()`);
    await until('financialPlan?.reinvestment_proposals?.[0]?.status==="confirmed_in_plan"&&!document.querySelector("#confirm").hidden');
    const plan=await evaluate('financialPlan');assert.equal(plan.transfers.length,1);assert.equal(plan.transfers[0].principal,'50');
    const linked=plan.movements.filter(m=>m.origin==='reinversion');assert.equal(linked.length,2);assert.equal(linked[0].transfer_id,linked[1].transfer_id);
    assert.equal(plan.movements.find(m=>m.category==='vista_interest').origin,null);assert.ok(plan.reinvestment_proposals[0].previous_document_id);
    assert.ok(await evaluate('document.documentElement.scrollWidth<=innerWidth'),'Desbordamiento escritorio');
    await cmd('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});await delay(100);
    assert.ok(await evaluate('document.documentElement.scrollWidth<=innerWidth'),'Desbordamiento móvil');
    await evaluate('document.querySelector("#confirm").click()');await until('financialPlan?.status==="imported"');
    const evolution=await evaluate("fetch('/api/book/evolution').then(r=>r.json())");assert.equal(evolution.accounts[0].history[0].external_contributions,'0');
    assert.deepEqual(errors,[]);console.log('Chrome SuperTasas: evidencia, selección retrasada, principal neutral, confirmación atómica y desktop/móvil OK.');
  } finally {
    if(browser){const closed=browser.exitCode!==null?Promise.resolve():new Promise(r=>browser.once('exit',r));if(closeBrowser)await Promise.race([closeBrowser().catch(()=>{}),delay(1000)]);try{process.kill(process.platform==='win32'?browser.pid:-browser.pid,'SIGTERM');}catch(error){if(error.code!=='ESRCH')throw error;}await Promise.race([closed,delay(2000)]);}
    if(ws)ws.close();if(app)app.kill();try{fs.rmSync(profile,{recursive:true,force:true,maxRetries:3,retryDelay:200});}catch(error){if(!['ENOTEMPTY','EBUSY'].includes(error.code))throw error;console.log('Perfil ficticio temporal pendiente de limpieza.');}
  }
})().catch(error=>{console.error(error.message);process.exitCode=1;});
