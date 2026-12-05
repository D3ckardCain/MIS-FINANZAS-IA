'use strict';
const {spawn,spawnSync}=require('node:child_process');
const fs=require('node:fs');const os=require('node:os');const path=require('node:path');
const assert=require('node:assert/strict');
const delay=ms=>new Promise(resolve=>setTimeout(resolve,ms));
const timeout=(promise,ms=60000)=>Promise.race([promise,new Promise((_,reject)=>setTimeout(()=>reject(Error('Tiempo de espera agotado')),ms).unref())]);

(async()=>{
  assert.equal(typeof WebSocket,'function','La prueba requiere WebSocket nativo de Node');
  const candidates=process.platform==='win32'?[path.join(process.env.PROGRAMFILES||'C:/Program Files','Google/Chrome/Application/chrome.exe'),path.join(process.env['PROGRAMFILES(X86)']||'C:/Program Files (x86)','Google/Chrome/Application/chrome.exe'),path.join(process.env.LOCALAPPDATA||'','Google/Chrome/Application/chrome.exe')]:[];
  const finder=process.platform==='win32'?'where.exe':'which';
  const chrome=process.env.CHROME_BIN||candidates.find(fs.existsSync)||['google-chrome','google-chrome-stable','chromium','chromium-browser'].find(bin=>spawnSync(finder,[bin]).status===0);
  assert.ok(chrome,'Chrome no está instalado');
  const profile=fs.mkdtempSync(path.join(os.tmpdir(),'plata-image-chrome-'));let app,browser,ws;
  try {
    app=spawn(process.env.FINANZAS_TEST_PYTHON||'python3',['-m','tests.browser_plata_image_fixture'],{stdio:['ignore','pipe','pipe']});
    const setup=await timeout(new Promise((resolve,reject)=>{let out='';app.stdout.on('data',chunk=>{out+=chunk;const url=out.match(/PLATA_IMAGE_URL=(http:\/\/127\.0\.0\.1:\d+)/),id=out.match(/PLATA_IMAGE_DOC=("[^"]+")/);if(url&&id)resolve({url:url[1],id:JSON.parse(id[1])});});app.on('error',reject);app.on('exit',()=>reject(Error('Servidor de prueba detenido')));}));
    browser=spawn(chrome,['--headless=new','--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-first-run','--no-default-browser-check','--remote-debugging-port=0','--user-data-dir='+profile,'about:blank'],{detached:true,stdio:['ignore','ignore','pipe']});
    const endpoint=await timeout(new Promise((resolve,reject)=>{let out='';browser.stderr.on('data',chunk=>{out+=chunk;const m=out.match(/DevTools listening on (ws:\/\/[^\s]+)/);if(m)resolve(m[1]);});browser.on('error',reject);browser.on('exit',()=>reject(Error('Chrome de prueba detenido')));}));
    ws=new WebSocket(endpoint);await timeout(new Promise((resolve,reject)=>{ws.addEventListener('open',resolve,{once:true});ws.addEventListener('error',reject,{once:true});}));
    let seq=0;const pending=new Map(),errors=[];
    ws.addEventListener('message',event=>{const msg=JSON.parse(event.data);if(msg.id){const task=pending.get(msg.id);pending.delete(msg.id);if(task)(msg.error?task.reject(Error(msg.error.message)):task.resolve(msg.result));}else if(msg.method==='Runtime.exceptionThrown')errors.push(msg.params.exceptionDetails.text);});
    const send=(method,params={},sessionId)=>timeout(new Promise((resolve,reject)=>{const id=++seq;pending.set(id,{resolve,reject});ws.send(JSON.stringify({id,method,params,...(sessionId?{sessionId}:{})}));}));
    const {targetId}=await send('Target.createTarget',{url:'about:blank'}),{sessionId}=await send('Target.attachToTarget',{targetId,flatten:true});
    const cmd=(method,params={})=>send(method,params,sessionId);
    await cmd('Runtime.enable');await cmd('Page.enable');
    const ev=async expression=>{const r=await cmd('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(r.result.exception?.description||r.exceptionDetails.text);return r.result.value;};
    const until=async expression=>{for(let i=0;i<300;i++){if(await ev(expression))return;await delay(100);}throw Error('No se cumplió: '+expression);};
    await cmd('Page.navigate',{url:setup.url});await until(`typeof state!=="undefined"&&state.documents.some(x=>x.id===${JSON.stringify(setup.id)})`);
    await ev(`openDocument(${JSON.stringify(setup.id)})`);await until(`current?.id===${JSON.stringify(setup.id)}&&current?.result?.institution==='plata'`);
    await until('busy===false');await ev('document.querySelector("#prepare").click()');await until('financialPlan?.can_confirm===true&&!document.querySelector("#confirm").hidden');
    let plan=await ev('financialPlan');assert.equal(plan.source_format,'image_ocr');assert.equal(plan.periods.length,2);
    assert.ok(plan.movements.every(m=>m.ocr_evidence?.id&&m.ocr_evidence?.text));
    const evidenceSummary=await ev('[...document.querySelectorAll("#financial-plan details summary")].map(x=>x.textContent).join("|")');assert.match(evidenceSummary,/evidencia OCR/i);
    const original=await ev(`fetch(document.querySelector('#financial-plan details a').href).then(r=>({type:r.headers.get('content-type'),ok:r.ok}))`);assert.equal(original.ok,true);assert.match(original.type,/^image\//);
    assert.ok(await ev('document.documentElement.scrollWidth<=innerWidth'),'La revisión desktop desborda el ancho');
    fs.mkdirSync('artifacts',{recursive:true});fs.writeFileSync('artifacts/plata-image-desktop.png',Buffer.from((await cmd('Page.captureScreenshot',{format:'png',captureBeyondViewport:true})).data,'base64'));
    await cmd('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});await delay(150);
    assert.ok(await ev('document.documentElement.scrollWidth<=innerWidth'),'La revisión móvil desborda el ancho');
    fs.writeFileSync('artifacts/plata-image-mobile.png',Buffer.from((await cmd('Page.captureScreenshot',{format:'png',captureBeyondViewport:true})).data,'base64'));
    await ev('document.querySelector("#confirm").click()');await until('financialPlan?.status==="imported"');
    const audit=await ev(`fetch('/api/documents/${setup.id}/confirmed').then(r=>r.json())`);
    assert.equal(audit.audit_only,true);assert.ok(audit.ocr_evidence?.lines?.length);assert.ok(audit.movements.every(m=>m.ocr_evidence?.id));
    assert.equal(await ev('document.querySelector("#confirm").hidden'),true);
    assert.deepEqual(errors,[]);console.log('Plata imagen Chrome: ambos productos, agregado, evidencia OCR, confirmación atómica y auditoría; escritorio/móvil sin desbordamiento.');
  } finally {
    try{ws?.close();}catch{}
    try{browser?.kill();}catch{}
    try{app?.kill();}catch{}
    try{fs.rmSync(profile,{recursive:true,force:true});}catch{}
  }
})().catch(error=>{console.error(error.stack||error);process.exitCode=1;});
