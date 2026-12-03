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
  const profile=fs.mkdtempSync(path.join(os.tmpdir(),'fondeadora-vault-'));let app,browser,ws,closeBrowser;
  try {
    app=spawn(process.env.FINANZAS_TEST_PYTHON||'python3',['-m','tests.browser_fondeadora_fixture'],{stdio:['ignore','pipe','pipe']});
    const setup=await timeout(new Promise((resolve,reject)=>{let out='';app.stdout.on('data',chunk=>{out+=chunk;const url=out.match(/FONDEADORA_TEST_URL=(http:\/\/127\.0\.0\.1:\d+)/),review=out.match(/FONDEADORA_REVIEW=(\{[^\r\n]*\})/),second=out.match(/FONDEADORA_SECOND_REVIEW=(\{[^\r\n]*\})/);if(url&&review&&second)resolve({url:url[1],review:JSON.parse(review[1]),secondReview:JSON.parse(second[1])});});app.on('error',reject);app.on('exit',()=>reject(Error('Servidor de prueba detenido')));}));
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
    const until=async expression=>{for(let i=0;i<180;i++){if(await evaluate(expression))return;await delay(100);}throw Error('No se cumplió: '+expression+'; '+JSON.stringify(await evaluate('JSON.stringify({issues:financialPlan?.issues,review:typeof readFondeadoraVaultReview==="function"?readFondeadoraVaultReview():null,notice:document.querySelector("#notice").textContent})')));};
    await cmd('Page.navigate',{url:setup.url});await until('document.querySelector("#documents .filename")!==null');
    await evaluate('openDocument(state.documents[0].id)');await until('current?.result?.institution==="fondeadora"');
    await evaluate('document.querySelector("#tab-investments").click()');
    await until('document.querySelector("#fondeadora-vault-control").hidden===false');
    const review=setup.review;
    const fill=review=>`(()=>{const r=${JSON.stringify(review)},root=document.querySelector('#fondeadora-vault-form'),set=(k,v)=>{const e=root.querySelector('[data-field="'+k+'"]');e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}));};set('product_name',r.product_name);set('account_reference',r.account_reference);set('period_start',r.period_start);set('period_end',r.period_end);for(const k of ['opening','closing','interest_total','withholding_total'])for(const f of ['amount','quote','locator'])set(k+'.'+f,r[k][f]);while(root.querySelectorAll('[data-row="true"]').length<r.rows.length)document.querySelector('#fondeadora-vault-add-row').click();[...root.querySelectorAll('[data-row="true"]')].forEach((box,i)=>{const row=r.rows[i];for(const k of ['kind','effective_date','amount','quote','locator']){const e=box.querySelector('[data-field="'+k+'"]');e.value=row[k];e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}));}});for(const k of ['ownership_confirmed','complete_review']){const e=root.querySelector('[data-field="'+k+'"]');e.checked=r[k];e.dispatchEvent(new Event('change',{bubbles:true}));}})()`;
    await evaluate(fill(review));
    await evaluate('document.querySelector("#prepare-fondeadora-vault").click()');
    await until('financialPlan?.can_confirm===true && document.querySelector("#confirm").hidden===false');
    const plan=await evaluate('financialPlan');assert.equal(plan.periods[0].product_name,'Bóveda Metal');
    assert.deepEqual(plan.movements.map(m=>m.kind).sort(),['aportacion','interes_cobrado','isr_retenido','retiro'].sort());
    assert.equal(plan.warnings.some(x=>x.includes('origen pendiente')),true);
    assert.ok(await evaluate('document.documentElement.scrollWidth<=innerWidth'),'La revisión desktop desborda el ancho');
    fs.mkdirSync('artifacts',{recursive:true});fs.writeFileSync('artifacts/fondeadora-vault-desktop.png',Buffer.from((await cmd('Page.captureScreenshot',{format:'png',captureBeyondViewport:true})).data,'base64'));
    await evaluate('document.querySelector("#fondeadora-vault-add-row").click()');
    assert.equal(await evaluate('document.querySelectorAll("#fondeadora-vault-rows [data-row=true]").length'),5);
    await evaluate('document.querySelector("#fondeadora-vault-rows .vault-row:last-of-type .vault-remove-row").click()');
    assert.equal(await evaluate('document.querySelectorAll("#fondeadora-vault-rows [data-row=true]").length'),4);
    assert.equal(await evaluate('document.querySelector("#confirm").hidden'),true,'Añadir/quitar una fila debe invalidar el plan');
    await evaluate(`(()=>{const e=document.querySelector('[data-field="product_name"]');e.value='Apartado a 30 dias';e.dispatchEvent(new Event('input',{bubbles:true}));})()`);
    assert.equal(await evaluate('document.querySelector("#confirm").hidden'),true,'Editar datos debe invalidar el plan preparado');
    await evaluate(fill(review));await evaluate('document.querySelector("#prepare-fondeadora-vault").click()');
    await until('financialPlan?.can_confirm===true && document.querySelector("#confirm").hidden===false');
    await cmd('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});await delay(150);
    assert.ok(await evaluate('document.documentElement.scrollWidth<=innerWidth'),'La revisión móvil desborda el ancho');
    fs.writeFileSync('artifacts/fondeadora-vault-mobile.png',Buffer.from((await cmd('Page.captureScreenshot',{format:'png',captureBeyondViewport:true})).data,'base64'));
    await evaluate('document.querySelector("#confirm").click()');await until('financialPlan?.status==="imported"');
    await evaluate(fill(setup.secondReview));await evaluate('document.querySelector("#prepare-fondeadora-vault").click()');
    await until('financialPlan?.can_confirm===true && document.querySelector("#confirm").hidden===false');
    const secondPlan=await evaluate('financialPlan');assert.equal(secondPlan.periods[0].product_name,'Apartado a 30 dias');
    await evaluate('document.querySelector("#confirm").click()');await until('financialPlan?.status==="imported"');
    await evaluate('document.querySelector("#prepare").click()');
    await until('financialPlan?.can_confirm===true && document.querySelector("#confirm").hidden===false');
    const operatingPlan=await evaluate('financialPlan');assert.equal(operatingPlan.periods[0].lane,'debit');
    assert.equal(operatingPlan.movements.length,3);
    await evaluate('document.querySelector("#confirm").click()');await until('financialPlan?.status==="imported"');
    const book=await evaluate("fetch('/api/book').then(r=>r.json())");assert.equal(book.documents,1);assert.equal(book.movements,11);
    assert.equal(book.accounts.length,3);
    assert.deepEqual(new Set(book.accounts.map(account=>account.portfolio).filter(Boolean)),new Set(['Bóveda Metal','Apartado a 30 dias']));
    assert.ok(book.accounts.some(account=>account.lane==='debit'));
    await evaluate('document.querySelector("#book-nav").click()');await until('document.querySelector(".transfer-panel select")!==null');
    await cmd('Emulation.setDeviceMetricsOverride',{width:1440,height:1000,deviceScaleFactor:1,mobile:false});
    assert.ok(await evaluate('document.documentElement.scrollWidth<=innerWidth'),'La conciliación de principal desborda el escritorio');
    const ids=await evaluate("fetch('/api/book/transfers').then(r=>r.json()).then(d=>{const b=document;return {data:d,book:null}})");
    const accounts=await evaluate("fetch('/api/book').then(r=>r.json()).then(d=>({operational:d.accounts.find(a=>a.institution==='fondeadora'&&a.lane==='debit').account,vault:d.accounts.find(a=>a.portfolio==='Bóveda Metal').account}))");
    async function linkPrincipal(from,to,expectedText){
      const pair=ids.data.matches.map(m=>({m,out:ids.data.outgoing.find(x=>x.id===m.outgoing_id),inc:ids.data.incoming.find(x=>x.id===m.incoming_id)}))
        .find(x=>x.out.account===from&&x.inc.account===to);
      assert.ok(pair,'No aparece la pareja de capital seleccionada manualmente');
      await evaluate(`(()=>{const s=document.querySelector('[aria-label="Reducción en cuenta origen"]');s.value=${JSON.stringify(pair.m.outgoing_id)};s.dispatchEvent(new Event('change'));const d=document.querySelector('[aria-label="Aportación en cuenta destino"]');d.value=${JSON.stringify(pair.m.incoming_id)};d.dispatchEvent(new Event('change'));})()`);
      assert.ok((await evaluate('document.querySelector(".transfer-panel").innerText')).includes(expectedText),'Se debe mostrar evidencia textual de ambas patas');
      await evaluate(`(()=>{const e=document.querySelector('[aria-label="Ambas cuentas propias verificadas"]');e.checked=true;e.dispatchEvent(new Event('change'));[...document.querySelectorAll('.transfer-panel button')].find(b=>b.textContent==='Preparar vínculo propio').click();})()`);
      await until('[...document.querySelectorAll(".transfer-panel button")].some(b=>b.textContent==="Confirmar traspaso propio")');
      await evaluate('[...document.querySelectorAll(".transfer-panel button")].find(b=>b.textContent==="Confirmar traspaso propio").click()');
      await until(`fetch('/api/book/transfers').then(r=>r.json()).then(d=>d.links.length>=${ids.data.links.length+1})`);
      const refreshed=await evaluate("fetch('/api/book/transfers').then(r=>r.json())");ids.data=refreshed;ids.data.links.length;
    }
    await linkPrincipal(accounts.operational,accounts.vault,'Capital aportado');
    await linkPrincipal(accounts.vault,accounts.operational,'Capital retirado');
    assert.equal((await evaluate("fetch('/api/book/transfers').then(r=>r.json()).then(d=>d.links.filter(x=>x.status==='linked').length)")),2);
    await cmd('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});
    assert.ok(await evaluate('document.documentElement.scrollWidth<=innerWidth'),'La conciliación de principal desborda el móvil');
    assert.deepEqual(errors,[]);console.log('Fondeadora Chrome: dos productos, cuenta operativa y vínculos manuales principal_in/principal_out desde un original, escritorio/móvil aprobados.');
  } finally {
    if(browser){const closed=browser.exitCode!==null?Promise.resolve():new Promise(resolve=>browser.once('exit',resolve));if(closeBrowser)await Promise.race([closeBrowser().catch(()=>{}),delay(1000)]);try{process.kill(process.platform==='win32'?browser.pid:-browser.pid,'SIGTERM');}catch(error){if(error.code!=='ESRCH')throw error;}await Promise.race([closed,delay(2000)]);}
    if(ws)ws.close();if(app)app.kill();try{fs.rmSync(profile,{recursive:true,force:true,maxRetries:3,retryDelay:200});}catch(error){if(!['ENOTEMPTY','EBUSY'].includes(error.code))throw error;console.log('Perfil sintético temporal pendiente de limpieza.');}
  }
})().catch(error=>{console.error(error.stack||error.message);process.exitCode=1;});
