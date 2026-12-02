'use strict';
const {spawn,spawnSync}=require('node:child_process');
const fs=require('node:fs');const os=require('node:os');const path=require('node:path');
const assert=require('node:assert/strict');
const delay=ms=>new Promise(r=>setTimeout(r,ms));
const timeout=(promise,ms=60000)=>Promise.race([promise,new Promise((_,reject)=>setTimeout(()=>reject(Error('Tiempo de espera agotado')),ms).unref())]);
(async()=>{
  assert.equal(typeof WebSocket,'function','La prueba requiere WebSocket nativo de Node');
  const candidates=process.platform==='win32'?[path.join(process.env.PROGRAMFILES||'C:/Program Files','Google/Chrome/Application/chrome.exe'),path.join(process.env['PROGRAMFILES(X86)']||'C:/Program Files (x86)','Google/Chrome/Application/chrome.exe'),path.join(process.env.LOCALAPPDATA||'','Google/Chrome/Application/chrome.exe')]:[];
  const finder=process.platform==='win32'?'where.exe':'which';
  const chrome=process.env.CHROME_BIN||candidates.find(fs.existsSync)||['google-chrome','google-chrome-stable','chromium','chromium-browser'].find(bin=>spawnSync(finder,[bin]).status===0);
  assert.ok(chrome,'Chrome no está instalado');
  const profile=fs.mkdtempSync(path.join(os.tmpdir(),'hey-browser-'));let app,browser,ws,closeBrowser;
  try {
    app=spawn(process.env.FINANZAS_TEST_PYTHON||'python3',['-m','tests.browser_hey_fixture'],{stdio:['ignore','pipe','pipe']});
    const url=await timeout(new Promise((resolve,reject)=>{let out='';app.stdout.on('data',chunk=>{out+=chunk;const m=out.match(/HEY_TEST_URL=(http:\/\/127\.0\.0\.1:\d+)/);if(m)resolve(m[1]);});app.on('error',reject);app.on('exit',()=>reject(Error('Servidor de prueba detenido')));}));
    browser=spawn(chrome,['--headless=new','--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-first-run','--no-default-browser-check','--remote-debugging-port=0','--user-data-dir='+profile,'about:blank'],{detached:true,stdio:['ignore','ignore','pipe']});
    const endpoint=await timeout(new Promise((resolve,reject)=>{let out='';browser.stderr.on('data',chunk=>{out+=chunk;const m=out.match(/DevTools listening on (ws:\/\/[^\s]+)/);if(m)resolve(m[1]);});browser.on('error',reject);browser.on('exit',()=>reject(Error('Chrome de prueba detenido')));}));
    ws=new WebSocket(endpoint);await timeout(new Promise((resolve,reject)=>{ws.addEventListener('open',resolve,{once:true});ws.addEventListener('error',reject,{once:true});}));
    let seq=0;const pending=new Map(),errors=[];
    ws.addEventListener('message',event=>{const msg=JSON.parse(event.data);if(msg.id){const task=pending.get(msg.id);pending.delete(msg.id);if(task)(msg.error?task.reject(Error(msg.error.message)):task.resolve(msg.result));}else if(msg.method==='Runtime.exceptionThrown')errors.push(msg.params.exceptionDetails.text);});
    const send=(method,params={},sessionId)=>timeout(new Promise((resolve,reject)=>{const id=++seq;pending.set(id,{resolve,reject});ws.send(JSON.stringify({id,method,params,...(sessionId?{sessionId}:{})}));}));
    closeBrowser=()=>send('Browser.close');
    const {targetId}=await send('Target.createTarget',{url:'about:blank'}),{sessionId}=await send('Target.attachToTarget',{targetId,flatten:true});
    const cmd=(method,params={})=>send(method,params,sessionId);
    await cmd('Runtime.enable');await cmd('Page.enable');
    const evaluate=async expression=>{const r=await cmd('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);return r.result.value;};
    const until=async expression=>{for(let i=0;i<150;i++){if(await evaluate(expression))return;await delay(100);}throw Error('No se cumplió: '+expression);};
    await cmd('Page.navigate',{url});await until('document.querySelector("#documents .filename")!==null');
    await evaluate('document.querySelector("#documents .filename").click()');
    await until('financialPlan?.renewal_proposals?.length===1 && document.querySelector("#financial-plan")?.hidden===false');
    assert.equal(await evaluate('financialPlan.renewal_proposals[0].status'),'candidate_requires_review');
    const checkbox='[aria-label="Confirmar reinversión Hey 0000101 a 0000102"]';
    assert.equal(await evaluate(`document.querySelector('${checkbox}').checked`),false);
    await evaluate(`(()=>{const c=document.querySelector('${checkbox}');c.checked=true;c.dispatchEvent(new Event('change'));})()`);
    assert.equal(await evaluate('document.querySelector("#confirm").hidden'),true,'Cambiar selección invalida el plan visible');
    await evaluate("(()=>{const native=window.fetch.bind(window);window.__holdPlan=false;window.__planHeld=null;window.fetch=(...args)=>native(...args).then(async response=>{if(window.__holdPlan && String(args[0]).includes('/plan')){window.__holdPlan=false;await new Promise(resolve=>window.__planHeld=()=>{window.__planHeld=null;resolve();});}return response;});})()");
    const holdNextPlan=async buttonExpr=>{
      await evaluate('window.__holdPlan=true;window.__planHeld=null;');
      await evaluate(buttonExpr);
      await until('window.__planHeld!==null');
      await evaluate(`(()=>{const c=document.querySelector('${checkbox}');c.checked=false;c.dispatchEvent(new Event('change'));})()`);
      await evaluate('window.__planHeld()');
      await delay(100);
      assert.equal(await evaluate('document.querySelector("#confirm").hidden'),true,'Respuesta retrasada no debe restaurar la confirmación');
      assert.equal(await evaluate(`document.querySelector('${checkbox}').checked`),false,'Respuesta retrasada no debe restaurar la selección');
    };
    await holdNextPlan("[...document.querySelectorAll('#financial-plan button')].find(b=>b.textContent==='Aplicar revisión de renovaciones Hey').click()");
    await evaluate(`(()=>{const c=document.querySelector('${checkbox}');c.checked=true;c.dispatchEvent(new Event('change'));})()`);
    await evaluate("[...document.querySelectorAll('#financial-plan button')].find(b=>b.textContent==='Aplicar revisión de renovaciones Hey').click()");
    await until('financialPlan?.renewal_proposals?.[0]?.status==="confirmed_in_plan" && !document.querySelector("#confirm").hidden');
    await holdNextPlan('document.querySelector("#prepare").click()');
    await evaluate(`(()=>{const c=document.querySelector('${checkbox}');c.checked=true;c.dispatchEvent(new Event('change'));})()`);
    await evaluate("[...document.querySelectorAll('#financial-plan button')].find(b=>b.textContent==='Aplicar revisión de renovaciones Hey').click()");
    await until('financialPlan?.renewal_proposals?.[0]?.status==="confirmed_in_plan" && !document.querySelector("#confirm").hidden');
    const state=await evaluate('financialPlan');
    const principal=state.movements.find(m=>m.category==='principal_repayment'),opening=state.movements.find(m=>m.category==='investment_opening');
    const interest=state.movements.find(m=>m.category==='interest_paid'),tax=state.movements.find(m=>m.category==='withholding');
    assert.equal(principal.origin,'reinversion');assert.equal(opening.origin,'reinversion');assert.equal(principal.transfer_id,opening.transfer_id);
    assert.equal(interest.origin,null);assert.equal(tax.origin,null);
    assert.ok(await evaluate('document.documentElement.scrollWidth<=innerWidth'),'La revisión desktop desborda el ancho');
    fs.mkdirSync('artifacts',{recursive:true});
    fs.writeFileSync('artifacts/hey-reinvestment-desktop.png',Buffer.from((await cmd('Page.captureScreenshot',{format:'png',captureBeyondViewport:true})).data,'base64'));
    await cmd('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});
    assert.ok(await evaluate('document.documentElement.scrollWidth<=innerWidth'),'La revisión móvil desborda el ancho');
    fs.writeFileSync('artifacts/hey-reinvestment-mobile.png',Buffer.from((await cmd('Page.captureScreenshot',{format:'png',captureBeyondViewport:true})).data,'base64'));
    await evaluate('document.querySelector("#confirm").click()');await until('financialPlan?.status==="imported"');
    const evo=await evaluate("fetch('/api/book/evolution').then(r=>r.json())");
    const row=evo.accounts[0].history[0];
    assert.equal(row.reinvestment_in,'1000.00');assert.equal(row.reinvestment_out,'1004.00');
    assert.equal(row.external_contributions,'0');
    assert.deepEqual(errors,[]);console.log('Hey Chrome: revisión explícita, neutralidad del principal, interés/ISR separados y móvil aprobados.');
  } finally {
    if(browser){const closed=browser.exitCode!==null?Promise.resolve():new Promise(r=>browser.once('exit',r));if(closeBrowser)await Promise.race([closeBrowser().catch(()=>{}),delay(1000)]);try{process.kill(process.platform==='win32'?browser.pid:-browser.pid,'SIGTERM');}catch(error){if(error.code!=='ESRCH')throw error;}await Promise.race([closed,delay(2000)]);}
    if(ws)ws.close();if(app)app.kill();try{fs.rmSync(profile,{recursive:true,force:true,maxRetries:3,retryDelay:200});}catch(error){if(!['ENOTEMPTY','EBUSY'].includes(error.code))throw error;console.log('Perfil ficticio temporal pendiente de limpieza.');}
  }
})().catch(error=>{console.error(error.message);process.exitCode=1;});
