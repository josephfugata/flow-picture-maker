(async()=>{
 const P=__PAGE__, SIZE=__SIZE__, stop=[], changed=[], ok=[];
 const txt=e=>(e.innerText||e.textContent||'').replace(/\s+/g,' ').trim(), seen=e=>{const r=e.getBoundingClientRect();return r.width>0&&r.height>0&&getComputedStyle(e).visibility!=='hidden'};
 const named=n=>[...document.querySelectorAll('[aria-label]')].filter(e=>e.getAttribute('aria-label')===n&&seen(e));
 if([...document.querySelectorAll('iframe')].some(f=>/captcha|challenge/i.test(f.src+f.title)&&!/\/anchor\?/.test(f.src)&&seen(f)&&f.offsetHeight>100)) stop.push('a robot check is on the page: tell the user, never try to pass it');
 if(/unusual activity|not a robot/i.test(document.body.innerText)) stop.push('Flow warns about unusual activity: tell the user');
 for(const k of ['box','start','settings']) named(P[k]).length===1?ok.push(k):changed.push(k+' "'+P[k]+'": found '+named(P[k]).length+', expected 1');
 const c=document.body.innerText.match(new RegExp(P.credits));
 if(!c) changed.push('credit line not found: is the settings panel open? If it is, its words changed');
 else if(c[1]!=='0') stop.push('a picture now costs '+c[1]+' credits: ask the user before making any'); else ok.push('0 credits');
 for(const n of P.chosen){const r=[...document.querySelectorAll('[role=radio]')].filter(e=>seen(e)&&(txt(e)===n||txt(e).endsWith(' '+n))); r.length!==1?changed.push('choice "'+n+'": found '+r.length+', expected 1'):r[0].getAttribute('aria-checked')==='true'?ok.push(n):changed.push('choice "'+n+'" is not selected: select it')}
 const s=named(P.settings)[0]; if(s) (txt(s).includes(P.model)&&!/lite|pro/i.test(txt(s)))?ok.push(P.model):changed.push('model shows "'+txt(s)+'", expected '+P.model);
 if(SIZE) named(P.shape+SIZE).length?ok.push(SIZE):changed.push('shape is not '+SIZE+': select it');
 const pic=document.querySelector(P.picture); let note='';
 if(!pic) note=' | full picture not checked: none on the page yet, so check again after the first one';
 else try{const q=await fetch(pic.src.replace(/=s\d+[^=]*$/,P.full)); const i=await createImageBitmap(await q.blob()); i.width*i.height>=P.min_pixels?ok.push('full picture '+i.width+'x'+i.height):changed.push('collecting gives only '+i.width+'x'+i.height)}catch(e){changed.push('collecting failed: '+e)}
 return stop.length?'FLOW STOP: '+[...stop,...changed].join(' ; '):changed.length?'FLOW CHANGED: '+changed.join(' ; ')+' | fine: '+ok.join(', ')+note:'FLOW OK: '+ok.join(', ')+note;
})()
