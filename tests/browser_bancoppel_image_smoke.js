'use strict';
const {spawn,spawnSync}=require('node:child_process');
const fs=require('node:fs'),os=require('node:os'),path=require('node:path');
const assert=require('node:assert/strict');
const delay=ms=>new Promise(resolve=>setTimeout(resolve,ms));
const timeout=(promise,ms=90000)=>Promise.race([promise,new Promise((_,reject)=>setTimeout(()=>reject(Error('Tiempo agotado')),ms).unref())]);
(async()=>{
  assert.equal(typeof WebSocket,'function','Se requiere WebSocket nativo de Node');
  const candidates=process.platform==='win32'?[path.join(process.env.PROGRAMFILES||'C:/Program Files','Google/Chrome/Application/chrome.exe'),path.join(process.env['PROGRAMFILES(X86)']||'C:/Program Files (x86)','Google/Chrome/Application/chrome.exe'),path.join(process.env.LOCALAPPDATA||'','Google/Chrome/Application/chrome.exe')]:[];
  const finder=process.platform==='win32'?'where.exe':'which';
  const chrome=process.env.CHROME_BIN||candidates.find(fs.existsSync)||['google-chrome','google-chrome-stable','chromium','chromium-browser'].find(bin=>spawnSync(finder,[bin]).status===0);
  assert.ok(chrome,'Chrome no está instalado');
  const profile=fs.mkdtempSync(path.join(os.tmpdir(),'bancoppel-image-chrome-'));let app,browser,ws;
  try {
    app=spawn(process.env.FINANZAS_TEST_PYTHON||'python',['-m','tests.browser_bancoppel_image_fixture'],{stdio:['ignore','pipe','pipe']});
    const setup=await timeout(new Promise((resolve,reject)=>{let out='';app.stdout.on('data',chunk=>{out+=chunk;const url=out.match(/BANCOPPEL_IMAGE_URL=(http:\/\/127\.0\.0\.1:\d+)/),id=out.match(/BANCOPPEL_IMAGE_DOC=([a-f0-9]{64})/);if(url&&id)resolve({url:url[1],id:id[1]});});app.stderr.on('data',chunk=>{out+=chunk;});app.on('error',reject);app.on('exit',code=>reject(Error('Servidor de prueba detenido: '+out+' ('+code+')')));}));
    browser=spawn(chrome,['--headless=new','--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-first-run','--no-default-browser-check','--remote-debugging-port=0','--user-data-dir='+profile,'about:blank'],{detached:true,stdio:['ignore','ignore','pipe']});
    const endpoint=await timeout(new Promise((resolve,reject)=>{let out='';browser.stderr.on('data',chunk=>{out+=chunk;const match=out.match(/DevTools listening on (ws:\/\/[^\s]+)/);if(match)resolve(match[1]);});browser.on('error',reject);browser.on('exit',()=>reject(Error('Chrome de prueba detenido')));}));
    ws=new WebSocket(endpoint);await timeout(new Promise((resolve,reject)=>{ws.addEventListener('open',resolve,{once:true});ws.addEventListener('error',reject,{once:true});}));
    let sequence=0;const pending=new Map(),errors=[];
    ws.addEventListener('message',event=>{const message=JSON.parse(event.data);if(message.id){const task=pending.get(message.id);pending.delete(message.id);if(task)(message.error?task.reject(Error(message.error.message)):task.resolve(message.result));}else if(message.method==='Runtime.exceptionThrown')errors.push(message.params.exceptionDetails.text);});
    const send=(method,params={},sessionId)=>timeout(new Promise((resolve,reject)=>{const id=++sequence;pending.set(id,{resolve,reject});ws.send(JSON.stringify({id,method,params,...(sessionId?{sessionId}:{})}));}));
    const {targetId}=await send('Target.createTarget',{url:'about:blank'}),{sessionId}=await send('Target.attachToTarget',{targetId,flatten:true});
    const command=(method,params={})=>send(method,params,sessionId);
    await command('Runtime.enable');await command('Page.enable');
    const evaluate=async expression=>{const result=await command('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(result.exceptionDetails)throw Error(result.result.exception?.description||result.exceptionDetails.text);return result.result.value;};
    const until=async expression=>{for(let i=0;i<300;i++){if(await evaluate(expression))return;await delay(100);}throw Error('No se cumplió: '+expression);};
    await command('Page.navigate',{url:setup.url});await until(`typeof state!=="undefined"&&state.documents.some(document=>document.id===${JSON.stringify(setup.id)})`);
    await evaluate(`openDocument(${JSON.stringify(setup.id)})`);await until(`current?.id===${JSON.stringify(setup.id)}&&current?.result?.institution==='bancoppel'`);
    const original=await evaluate(`fetch('/api/documents/${setup.id}/image').then(r=>({ok:r.ok,type:r.headers.get('content-type')}))`);assert.equal(original.ok,true);assert.match(original.type,/^image\//);
    await evaluate('document.querySelector("#prepare").click()');await until('financialPlan&&typeof financialPlan.can_confirm==="boolean"');
    const plan=await evaluate('financialPlan');assert.equal(plan.source_format,'image_ocr');
    assert.ok(plan.ocr_evidence?.lines?.length>20);
    const evidenceSections=await evaluate('[...document.querySelectorAll("#financial-plan details summary")].map(x=>x.textContent).join("|")');
    assert.match(evidenceSections,/evidencia OCR/i);
    if(plan.can_confirm){
      assert.ok(plan.movements.length>=5);assert.ok(plan.movements.every(row=>row.ocr_evidence?.id&&row.ocr_evidence?.text));
      assert.ok(plan.summary_ocr_evidence?.length>5);assert.match(evidenceSections,/resumen BanCoppel/i);
      assert.equal(await evaluate('document.querySelector("#confirm").hidden'),false);
    }
    else {
      assert.equal(await evaluate('document.querySelector("#confirm").hidden'),true,'OCR con confianza insuficiente no debe ofrecer confirmar');
      assert.match(plan.issues.join(' '),/confianza OCR/i,'El bloqueo debe explicar la confianza insuficiente');
      assert.match(await evaluate('document.querySelector("#financial-plan").textContent'),/confianza OCR/i,'La interfaz debe mostrar el motivo de bloqueo');
      const book=await evaluate('fetch("/api/book").then(r=>r.json())');assert.equal(book.movements,0);assert.equal(book.documents,0);
    }
    assert.ok(await evaluate('document.documentElement.scrollWidth<=innerWidth'),'La revisión desktop desborda el ancho');
    fs.mkdirSync('artifacts',{recursive:true});
    fs.writeFileSync('artifacts/bancoppel-image-desktop.png',Buffer.from((await command('Page.captureScreenshot',{format:'png',captureBeyondViewport:true})).data,'base64'));
    await command('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});await delay(150);
    assert.ok(await evaluate('document.documentElement.scrollWidth<=innerWidth'),'La revisión móvil desborda el ancho');
    fs.writeFileSync('artifacts/bancoppel-image-mobile.png',Buffer.from((await command('Page.captureScreenshot',{format:'png',captureBeyondViewport:true})).data,'base64'));
    if(plan.can_confirm){
      await evaluate('document.querySelector("#confirm").click()');await until('financialPlan?.status==="imported"');
      const audit=await evaluate(`fetch('/api/documents/${setup.id}/confirmed').then(r=>r.json())`);
      assert.equal(audit.audit_only,true);assert.ok(audit.ocr_evidence?.lines?.length>20);assert.ok(audit.movements.every(row=>row.ocr_evidence?.id));
    }else{
      const audit=await evaluate(`fetch('/api/documents/${setup.id}/confirmed').then(r=>r.json())`);assert.deepEqual(audit,{});
      const book=await evaluate('fetch("/api/book").then(r=>r.json())');assert.equal(book.movements,0);assert.equal(book.documents,0);
    }
    assert.deepEqual(errors,[]);console.log(`BanCoppel imagen Chrome: OCR local, original/evidencia y vistas escritorio/móvil aprobados; resultado=${plan.can_confirm?'confirmable':'pendiente por umbral OCR'}.`);
  } finally {
    try{ws?.close();}catch{}
    try{browser?.kill();}catch{}
    try{app?.kill();}catch{}
    try{fs.rmSync(profile,{recursive:true,force:true});}catch{}
  }
})().catch(error=>{console.error(error.stack||error);process.exitCode=1;});
