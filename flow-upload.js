(()=>{ // Run right before clicking Flow's Upload. Flow makes its file field only at that click, then opens a file window Claude cannot see.
 // This keeps that ONE window closed and names the field, so the browser's own file_upload tool can fill it. It sends nothing itself.
 const NAME='flow-upload-field', P=HTMLElement.prototype, S=HTMLInputElement.prototype, click=P.click, show=S.showPicker;
 if(window.__flowUploadOff) window.__flowUploadOff();
 document.querySelectorAll('[aria-label="'+NAME+'"]').forEach(e=>e.removeAttribute('aria-label'));
 const isFile=e=>e instanceof HTMLInputElement&&e.type==='file';
 const off=()=>{P.click=click; S.showPicker=show; document.removeEventListener('click',onClick,true); clearTimeout(timer); delete window.__flowUploadOff};
 const hold=e=>{off(); if(!e.isConnected){e.hidden=true; document.body.appendChild(e)} e.setAttribute('aria-label',NAME)};
 const onClick=e=>{const t=e.composedPath()[0]; if(isFile(t)){e.preventDefault(); hold(t)}};
 P.click=function(){return isFile(this)?hold(this):click.call(this)};
 S.showPicker=function(){return isFile(this)?hold(this):show.call(this)};
 document.addEventListener('click',onClick,true);
 const timer=setTimeout(off,60000); window.__flowUploadOff=off;
 return 'UPLOAD READY for 60 seconds: click Upload once, then find "'+NAME+'"';
})()
