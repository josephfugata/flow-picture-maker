#!/usr/bin/env -S uv run -q --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow==13.0.0"]
# ///
"""Helper for making pictures in Google Flow with an AI agent's browser: what to send, a page check, and filing what came back.

  flow.py plan FOLDER [--redo ID ...]        the missing orders in sending order, each prompt ready to paste as one JSON string
  flow.py check [SIZE]                       a page script that answers FLOW OK, FLOW CHANGED or FLOW STOP; run it before making pictures
  flow.py tools                              one page script to run once per page load; it adds the short commands __flow.check('16:9'), __flow.list(), __flow.balance(),
                                             __flow.attach('NAME'), __flow.attached(1) and __flow.pics('ID','ID'), so nothing long is typed again
  flow.py upload PICTURE ...                 checks pictures from this computer, then prints the page script to run before each click on Upload
  flow.py js [MEDIA ...]                     a page script that hands over the full pictures with no Save window (all, or only these)
  flow.py file FOLDER ID=MEDIA ... --from F  files them as FOLDER/flow/results/<ID>.jpg; F is the saved answer of that page script, or several
                                             (without --from it looks in Downloads, for pictures saved by hand)
  flow.py start PICTURE [--size 9:16]        animating a still (ANIMATE.md): a copy in the exact video shape, to upload as the start frame
  flow.py clip OUT.mp4 --from F ...          joins the saved answers of __flow.clip(1), __flow.clip(2) ... into the video, checked against its fingerprint
  flow.py known "WORDS"                      fixes that already worked for a trouble like this; ask before a second try
  flow.py caught "WHAT" ["FIX"] [--why "CAUSE"] [--tries N]
                                             adds one line to the ledger on this computer; the tool also adds what it notices by itself
  flow.py account EMAIL [--credits N] [--need N] [--resets "WHEN"] [--use | --backup | --switch]
                                             is this the Google account used last time, and are its credits enough? Keeps only a fingerprint of it.
                                             --use: the user named it for this run; --backup: the user approved it for when credits run out;
                                             --switch: may this run move to it without asking? Only a backup approved in the last 24 hours
  flow.py learning [on|off]                  whether trouble is noted at all; off until the user says yes
  flow.py ledger [--drop N ...]              what was caught and not applied yet
  flow.py apply "WHAT" "FIX" [--covers N ...]  later, on request (APPLY.md): tests your change to this skill, commits it and closes those numbers

FOLDER holds flow/orders.json. MEDIA is the first 8 characters of the picture's data-media-id on the Flow page."""
import argparse,base64,datetime,hashlib,io,json,os,pathlib,re,sys,time
from PIL import Image,ImageDraw,ImageOps
import learn

HERE=pathlib.Path(__file__).resolve().parent
PAGE=json.loads(pathlib.Path(os.environ.get('FLOW_PAGE') or HERE/'flow-page.json').read_text(encoding='utf-8'))
DOWNLOADS=pathlib.Path(os.environ.get('FLOW_DOWNLOADS') or pathlib.Path.home()/'Downloads')
SIZES=('16:9','9:16','1:1','4:3','3:4','3:2','2:3','5:4','4:5','21:9','4:1','1:4','8:1','1:8')

def load(folder):
    """Read flow/orders.json and build each full prompt: scene, what each reference is, style, shape, things to avoid."""
    d=json.loads((folder/'flow/orders.json').read_text(encoding='utf-8')); orders=d['orders']; ids=[o['id'] for o in orders]
    if not ids: sys.exit('orders.json has no orders')
    if len(ids)!=len(set(ids)): sys.exit('two orders share an id')
    by={o['id']:o for o in orders}
    for n,o in enumerate(orders):
        o.setdefault('size',d.get('size','16:9')); o.setdefault('attach',[])
        if not re.fullmatch(r'[\w-]+',o['id']): sys.exit(f"{o['id']}: use only letters, numbers, - and _ in an id")
        if not o.get('prompt'): sys.exit(f"{o['id']}: a prompt is needed")
        if o['size'] not in SIZES: sys.exit(f"{o['id']}: size must be one of {', '.join(SIZES)}")
        if bad:=[a for a in o['attach'] if a not in ids[:n]]: sys.exit(f"{o['id']} attaches {bad}, which is not an earlier order")
        if bad:=[a for a in o['attach'] if not by[a].get('ref')]: sys.exit(f"{bad} needs a \"ref\" line, because {o['id']} attaches it")
    for o in orders:
        refs=o['attach'] and 'REFERENCES: the attached pictures come in no particular order. Recognise each one by what it shows, never by its position.\n'+'\n'.join('- '+by[a]['ref'] for a in o['attach'])
        o['full']='\n\n'.join(x for x in (o['prompt'],refs,d.get('style'),f"COMPOSITION: {o['size']}.",d.get('avoid') and 'AVOID: '+d['avoid']) if x)
    return orders

def existing(results,i): return next((f for f in sorted(results.glob(i+'.*')) if f.suffix.lower() in ('.jpg','.jpeg','.png','.webp')),None)

def contact_sheet(results,orders):
    made=[(o,f) for o in orders if (f:=existing(results,o['id']))]
    if not made: return
    w,h,cols=300,340,min(4,len(made)); S=Image.new('RGB',(w*cols,h*-(-len(made)//cols)),'#111'); D=ImageDraw.Draw(S)
    for n,(o,f) in enumerate(made):
        x,y=n%cols*w,n//cols*h; im=ImageOps.contain(Image.open(f).convert('RGB'),(w-10,h-30)); S.paste(im,(x+5,y+25)); D.text((x+6,y+6),o['id'],fill='white')
    S.save(results/'sheet.jpg',quality=90); print('look at:',results/'sheet.jpg')

def plan(orders,results,redo):
    left=[o for o in orders if o['id'] in redo or (not redo and not existing(results,o['id']))]; ids={o['id'] for o in left}
    if not left: print('nothing missing'); return
    if need:={a for o in left for a in o['attach']}-ids: print('must already be in the Flow project (else make them there first):',', '.join(sorted(need)))
    n=0
    while left:
        waiting={o['id'] for o in left}; ready=sorted((o for o in left if not set(o['attach'])&waiting),key=lambda o:o['size']); left=[o for o in left if o not in ready]; n+=1
        if n==1: print(f"FIRST: on the Flow page with the settings open, run the script from `flow.py check {ready[0]['size']}`. Send only after FLOW OK.")
        print(f'\n=== wave {n}: send these one after another, no waiting')
        for o in ready: print(f"\n{o['id']} | size {o['size']} | attach {', '.join(o['attach']) or 'nothing'}\n{json.dumps(o['full'],ensure_ascii=False)}")

# Asks for the best JPEG. The browser tool cuts a long answer (seen at about 3.3 million characters), so it stops well before that and names the rest.
# Flow keeps only the pictures near the view on the page, so for named ones it scrolls until each is found, and names those that never showed.
COLLECT='''(async()=>{const want=__WANT__, seen=new Set(), out=[],left=[],bad=[]; let n=0;
const take=async()=>{for(const i of [...document.querySelectorAll(__PICTURE__)]){const m=i.dataset.mediaId.slice(0,8); if(seen.has(m)||want.length&&!want.includes(m)) continue; seen.add(m); if(n>2400000){left.push(m);continue}
 const q=await fetch(i.src.replace(/=s\\d+[^=]*$/,__FULL__)); if(!q.ok){bad.push(m+':'+q.status);continue}
 const b=await q.blob(); const d=await new Promise(r=>{const f=new FileReader();f.onload=()=>r(f.result);f.readAsDataURL(b)}); n+=d.length; out.push('FLOWPIC '+m+' '+d)}};
const missing=()=>want.filter(m=>!seen.has(m)); await take();
if(missing().length){const b=__SCROLLER__; if(b){const at=b.scrollTop; for(let y=0;missing().length&&y<b.scrollHeight&&y<60000;y+=Math.max(300,b.clientHeight*.7)){b.scrollTop=y; await new Promise(r=>setTimeout(r,600)); await take()} b.scrollTop=at}}
return out.join('\\n')+'\\nFLOWEND '+out.length+' LEFT '+left.join(' ')+' BAD '+bad.join(' ')+'\\nFLOWABSENT '+missing().join(' ')})()'''
SCROLLER="[...document.querySelectorAll('*')].filter(e=>e.scrollHeight>e.clientHeight+100&&(e===document.scrollingElement||/auto|scroll/.test(getComputedStyle(e).overflowY))).sort((a,b)=>b.clientHeight*b.clientWidth-a.clientHeight*a.clientWidth)[0]"

def unpack(paths):
    """The pictures in the saved answers (one file can hold several answers), and why any other is not there."""
    pics={}; why={}
    for path in paths:
        t=pathlib.Path(path).read_text(encoding='utf-8'); ends=re.findall(r'FLOWEND (\d+) LEFT ([\w ]*?) BAD ([\w: ]*)',t); came=re.findall(r'FLOWPIC (\w{8}) data:image/\w+;base64,([A-Za-z0-9+/=]+)',t)
        if not came and not ends: sys.exit(f'{path} is not an answer of __flow.pics. Give the file that Claude Code named.')
        if not ends or sum(int(e[0]) for e in ends)!=len(came): learn.caught('an answer was cut short: too many pictures collected at once'); sys.exit(f'{path} is cut short. Collect again, fewer at a time.')
        for page in re.findall(r'FLOWLOG ([\w ,.:%-]+)',t): [learn.caught(*x.strip().split(': ',1)) for x in page.split(',')]
        pics|={m:base64.b64decode(b) for m,b in came}
        for _,left,bad in ends:
            why|={m:'the answer was full: collect it again' for m in left.split()}
            if bad.strip(): learn.caught('the page would not give a picture',bad); why|={x[:8]:'the page would not give it ('+x[9:]+')' for x in bad.split()}
        for absent in re.findall(r'FLOWABSENT ([\w ]*)',t): why|={m:'it is not in this Flow project: run __flow.list() for the right number' for m in absent.split()}
    return pics,{m:w for m,w in why.items() if m not in pics}

def bars(im):
    """Black strips along two opposite edges, as words, or ''. A strip counts only when it ends in a straight line, so a dark room or background is not a bar."""
    g=im.convert('L')
    def strip(turn):
        t=g.rotate(turn,expand=True); w,h=t.size; line=lambda x:t.crop((x,0,x+1,h)); n=0
        while n<w//3 and line(n).getextrema()[1]<32: n+=1
        return n if n>=3 and sum(line(n+3).histogram()[40:])>=.4*h else 0
    left,top,right,bottom=map(strip,(0,90,180,270)); return ' and '.join(x for x in (left and right and f'{left} px left, {right} px right',top and bottom and f'{top} px top, {bottom} px bottom') if x)

def file(orders,results,pairs,source):
    by={o['id']:o for o in orders}; pics,why=unpack(source) if source else (None,{}); log=results/'made.json'; made=json.loads(log.read_text(encoding='utf-8')) if log.exists() else {}; wrong=0
    for i,m in pairs:
        if pics is not None: found=[pics[m]] if m in pics else []
        else: found=[f.read_bytes() for f in DOWNLOADS.glob(f'*_{m}*.*') if f.suffix.lower() in ('.jpg','.jpeg','.png','.webp')] if len(m)==8 else []
        if len(found)!=1:
            wrong+=1; print(f'  NOT FILED {i}: '+(f'{m}: {why[m]}' if m in why else f'{len(found)} pictures match {m}. Was it in the collect command?')); continue
        im=Image.open(io.BytesIO(found[0])); im.load(); w,h=im.size; a,b=map(int,by[i]['size'].split(':'))
        if abs(w/h/(a/b)-1)>.05: wrong+=1; learn.caught('a picture came out in the wrong shape',f"{w}x{h}, not {by[i]['size']}"); print(f"  NOT FILED {i}: {w}x{h} is not {by[i]['size']}"); continue
        if w*h<PAGE['min_pixels']: wrong+=1; learn.caught('only a small preview was collected',f'{w}x{h}'); print(f'  NOT FILED {i}: only {w}x{h}, a small preview and not the full picture'); continue
        if b:=bars(im): learn.caught('a picture has black bars at its edges',b); print(f'  LOOK {i}: black bars at the edges ({b}). Crop them off before using it')
        results.mkdir(parents=True,exist_ok=True)
        if old:=existing(results,i): (results/'old').mkdir(exist_ok=True); old.replace(results/'old'/f'{old.stem}-{int(time.time()*1000)}{old.suffix}')
        (results/f"{i}.{im.format.lower().replace('jpeg','jpg')}").write_bytes(found[0]); print(f'  filed {i}  {w}x{h}')
        made[i]=dict(size=f'{w}x{h}',media=m,filed=datetime.datetime.now().astimezone().isoformat(timespec='minutes')); log.write_text(json.dumps(made,indent=1),encoding='utf-8')
    contact_sheet(results,orders); missing=[o['id'] for o in orders if not existing(results,o['id'])]; print('still missing:',', '.join(missing) or 'nothing')
    if not missing:
        if open_:=learn.unexplained(): print('EXPLAIN in one command, only what you know: '+' ; '.join(f'flow.py caught "{w}" "what solved it" --why "the cause" --tries N' for w in open_))
        if not learn.state(): print('MENTION LEARNING once, as a statement (SKILL.md, step 7)'); learn.SWITCH.write_text('off\n',encoding='utf-8')
    return wrong

def check_script(size): return (HERE/'flow-check.js').read_text(encoding='utf-8').replace('__PAGE__',json.dumps(PAGE)).replace('__SIZE__',size).strip().rstrip(';')
def collect_script(want): return COLLECT.replace('__WANT__',want).replace('__PICTURE__',json.dumps(PAGE['picture'])).replace('__FULL__',json.dumps(PAGE['full'])).replace('__SCROLLER__',SCROLLER)

# The same check and collect scripts, kept on the page under short names.
TOOLS='''(()=>{const count=()=>document.querySelectorAll(__ATTACHED__).length;
const log=x=>{const k='__flowlog',a=JSON.parse(sessionStorage.getItem(k)||'[]'); if(x&&!a.includes(x)) a.push(x); sessionStorage.setItem(k,JSON.stringify(x===null?[]:a)); return a};
if(sessionStorage.getItem('__flowpage')===location.pathname) log('the page was reloaded during the run'); sessionStorage.setItem('__flowpage',location.pathname);
let miss=0, passed=false, unit=0, cap=0, film=false, have=null, used=+(sessionStorage.getItem('__flowused')||0), want='', held=null; const failed=[], V=__VIDEO__, A=__ACCOUNT__, flat=e=>(e.innerText||e.textContent||'').replace(/\\s+/g,' ').trim(), shown=e=>e.getClientRects().length>0;
const guard=()=>{const no=x=>{passed=false; throw new Error('FLOW STOP: '+x+'. Do not send')}, t=document.body.innerText, c=t.match(new RegExp(__CREDITS__));
 if([...document.querySelectorAll('iframe')].some(f=>/captcha|challenge/i.test(f.src+f.title)&&!/\\/anchor\\?/.test(f.src)&&f.offsetHeight>100&&getComputedStyle(f).visibility!=='hidden')) no('a robot check is on the page');
 if(/unusual activity|I.m not a robot/i.test(t)) no('Flow warns about unusual activity'); if(c&&+c[1]>unit) no('a picture now costs '+c[1]+' credits');
 if(!passed) no('the page check has not passed yet, run __flow.check first')};
window.__flow={check:async S=>{unit=0; film=false; const r=await __CHECK__; passed=r.startsWith('FLOW OK'); if(/STOP|found |collecting/.test(r)) log('page check: '+r.replace(/[^\\w .:%-]/g,' ').slice(0,110)); return r},
balance:async()=>{have=null; const S=ms=>new Promise(r=>setTimeout(r,ms)), by=n=>[...document.querySelectorAll('[aria-label]')].find(e=>e.getAttribute('aria-label')===n&&shown(e)), stop=x=>{throw new Error('BALANCE NOT READ: '+x)};
 let p=by(A.panel); if(!p){const o=by(A.open); if(!o) stop('no button "'+A.open+'" here. It is only inside a project: open any project first'); o.click()}
 let t='', m=null; for(let k=0;k<20&&!m;k++){await S(500); p=by(A.panel); t=p?p.innerText:''; m=t.match(new RegExp(A.credits))}
 const who=t.match(/[^\\s@]+@[^\\s@]+/), when=t.match(new RegExp(A.resets)); by(A.close)?.click(); for(let k=0;k<10&&by(A.panel);k++) await S(300);
 if(!m||!who) stop('the account panel shows no '+(who?'credit line':'address')); have=+m[1].replace(/\\D/g,''); return 'BALANCE: '+who[0]+' has '+have+' credits'+(when?', resets '+when[1].trim():'')},
pics:async(...W)=>{const r=await __COLLECT__, a=log(); log(null); return r+(a.length?'\\nFLOWLOG '+a.join(', '):'')},
attached:n=>{if(film) throw new Error('FLOW STOP: these are video settings, so use __flow.framed(). Do not send'); guard(); const c=count(); miss=c===n?0:miss+1; if(miss>1) log('a reference did not attach after two tries'); if(c!==n) throw new Error('attached: '+c+', expected '+n+'. Do not send'); return 'attached: '+c},
attach:async(name,slot)=>{guard(); const S=ms=>new Promise(r=>setTimeout(r,ms)), vis=e=>e.getClientRects().length>0, was=count(), stop=x=>{throw new Error(x+'. Do not send')};
 const box=()=>{const b=[...document.querySelectorAll('[aria-label]')].find(e=>e.getAttribute('aria-label')===__BOX__&&vis(e)); return (b?.value||b?.innerText||'').trim().length}, typed=box();
 const open=slot?[...document.querySelectorAll('button')].find(e=>vis(e)&&flat(e)===slot):[...document.querySelectorAll('[aria-label]')].find(e=>e.getAttribute('aria-label')===__INGREDIENTS__&&vis(e)); if(!open) stop('attach: no button "'+(slot||__INGREDIENTS__)+'"'); open.click();
 let o=[]; for(let k=0;k<15&&!o.length;k++){await S(700); o=[...document.querySelectorAll('[role=option]')].filter(e=>vis(e)&&(e.innerText||'').includes(name))}
 if(o.length!==1) stop('attach: '+o.length+' choices named '+name+', expected 1'); o[0].click();
 for(let k=0;k<12&&count()===was;k++){await S(1200); if(count()===was) [...document.querySelectorAll('button')].find(e=>vis(e)&&e.innerText.trim()===__ADD__)?.click()}
 if(count()!==was+1) {log('a reference did not attach by name'); stop('attached: '+count()+', expected '+(was+1))} if(typed&&box()<typed) stop('attach: the prompt text was lost, type it again'); return 'attached: '+count()+' | prompt: '+box()+' characters'},
video:async({size='9:16',seconds=3,credits}={})=>{passed=false; unit=0; film=false; const bad=[], t=document.body.innerText, c=t.match(new RegExp(__CREDITS__)), n=t.match(new RegExp(V.length)), stop=x=>{throw new Error('FLOW STOP: '+x+'. Do not send')};
 if(!(credits>0)) stop('say how many credits the user allows for this run: __flow.video({credits:N})');
 for(const k of [...V.chosen,size]){const r=[...document.querySelectorAll('[role=radio]')].filter(e=>shown(e)&&(flat(e)===k||flat(e).endsWith(' '+k))); if(r.length!==1) bad.push('choice "'+k+'": found '+r.length+', expected 1. Is the settings panel open?'); else if(r[0].getAttribute('aria-checked')!=='true') bad.push('choice "'+k+'" is not selected: select it')}
 const m=[...document.querySelectorAll('[aria-label]')].find(e=>e.getAttribute('aria-label')===V.family&&shown(e)); if(!m||!flat(m).startsWith(V.model)) bad.push('model shows "'+(m?flat(m):'nothing')+'", expected '+V.model);
 if(!n||+n[1]!==seconds) bad.push('length shows '+(n?n[1]:'nothing')+', expected '+seconds+' seconds'); if(!c) bad.push('credit line not found');
 if(bad.length) return 'VIDEO CHANGED: '+bad.join(' ; '); if(used+ +c[1]>credits) stop('one video costs '+c[1]+' credits and '+used+' of the allowed '+credits+' are used');
 if(+c[1]&&have===null) stop('read the credits of this account first: close the panel and run __flow.balance()'); if(+c[1]&&+c[1]>have) stop('OUT OF CREDITS: this account has '+have+' left and one video costs '+c[1]+'. See "When credits run out" in SKILL.md');
 unit=+c[1]; cap=credits; want=seconds+'s'; passed=film=true; guard(); return 'VIDEO OK: '+unit+' credits each, '+Math.floor(Math.min(cap-used,unit?have:cap)/Math.max(unit,1))+' allowed in this run'},
frame:name=>window.__flow.attach(name,V.first),
framed:()=>{const stop=x=>{throw new Error('FLOW STOP: '+x+'. Do not send')}; if(!film) stop('run __flow.video first, with the settings panel open'); guard();
 const s=[...document.querySelectorAll('[aria-label]')].find(e=>e.getAttribute('aria-label')===__SETTINGS__&&shown(e)), g=s?flat(s):''; if(!g.startsWith('Video')||!g.split(/[^\\w]+/).includes(want)||!/x1$/.test(g)) stop('the settings now read "'+g+'"');
 const slot=x=>[...document.querySelectorAll('button')].some(e=>shown(e)&&flat(e)===x); if(count()!==1||slot(V.first)||!slot(V.last)) stop('only the start frame should be filled, and '+count()+' frames are');
 if(used+unit>cap) stop('this would pass the '+cap+' credits the user allowed'); if(unit&&unit>have) stop('OUT OF CREDITS: this account has '+have+' left and one video costs '+unit+'. See "When credits run out" in SKILL.md'); if(unit) have-=unit; used+=unit; sessionStorage.setItem('__flowused',used); return 'framed: start frame set | '+unit+' credits, '+used+' of '+cap+' used'},
clip:async(part=1)=>{const v=[...document.querySelectorAll('video')].find(e=>e.currentSrc); if(!v) throw new Error('no video is open: click its tile first');
 if(held?.src!==v.currentSrc){let q; try{q=await fetch(v.currentSrc)}catch(e){throw new Error('this is only the preview: click the tile again until the address has /edit/ in it')} if(!q.ok) throw new Error('the page would not give the video: '+q.status); const b=await q.arrayBuffer(), h=new Uint8Array(await crypto.subtle.digest('SHA-256',b)); const d=await new Promise(r=>{const f=new FileReader();f.onload=()=>r(f.result);f.readAsDataURL(new Blob([b]))});
  held={src:v.currentSrc,sha:[...h].map(x=>x.toString(16).padStart(2,'0')).join(''),data:d.slice(d.indexOf(',')+1)}}
 const size=2400000, all=Math.ceil(held.data.length/size); if(part<1||part>all) throw new Error('this video has '+all+' parts'); return 'FLOWVID '+held.sha+' '+part+'/'+all+' '+held.data.slice((part-1)*size,part*size)+' FLOWVIDEND'+(part<all?' | next: __flow.clip('+(part+1)+')':' | last part')},
making:()=>[...document.querySelectorAll('[role=group]')].filter(g=>!g.querySelector(__PICTURE__)).map(g=>[(g.innerText||'').match(/\\d+%|Queued|Failed/i)?.[0],(g.getAttribute('aria-label')||'').slice(0,60)]).filter(x=>x[0]).map(([s,l])=>{if(!/failed/i.test(s)) return 'NOT DONE YET '+s+' '+l+'\\n'; if(!failed.includes(l)){failed.push(l); log('Flow refused or failed a picture: '+l.replace(/[^\\w .-]/g,' '))} return 'FAILED, will not come '+l+'\\n'}).join(''),
list:()=>window.__flow.making()+[...document.querySelectorAll(V.tile)].map(i=>'VIDEO READY '+(i.closest('[role=group]')?.getAttribute('aria-label')||'')+'\\n').join('')+[...document.querySelectorAll(__PICTURE__)].map(i=>i.dataset.mediaId.slice(0,8)+' '+(i.closest('[role=group]')?.getAttribute('aria-label')||'')).join('\\n')+((b=>b&&b.scrollHeight>b.clientHeight+300)(__SCROLLER__)?'\\nmore may be further down the page':'')+'\\nattached: '+count()};
return 'FLOW TOOLS READY'})()'''
def tools(): return TOOLS.replace('__VIDEO__',json.dumps(PAGE['video'])).replace('__ACCOUNT__',json.dumps(PAGE['account'])).replace('__SETTINGS__',json.dumps(PAGE['settings'])).replace('__ATTACHED__',json.dumps(PAGE['attached'])).replace('__CREDITS__',json.dumps(PAGE['credits'])).replace('__BOX__',json.dumps(PAGE['box'])).replace('__INGREDIENTS__',json.dumps(PAGE['ingredients'])).replace('__ADD__',json.dumps(PAGE['add'])).replace('__CHECK__',check_script("(S||'')")).replace('__COLLECT__',collect_script('W.map(x=>x.slice(0,8))')).replace('__PICTURE__',json.dumps(PAGE['picture'])).replace('__SCROLLER__',SCROLLER)

UPLOAD_TYPES=('.png','.jpg','.jpeg','.webp','.gif','.heif','.heic') # pictures Flow's own file field accepts
UPLOAD_MAX=10*1024*1024 # limit of the browser's file_upload tool

def upload(paths):
    wrong=0
    for x in paths:
        f=pathlib.Path(x).expanduser().resolve()
        why='not found' if not f.is_file() else f'{f.suffix or "no ending"} is not a picture Flow takes' if f.suffix.lower() not in UPLOAD_TYPES else f'{f.stat().st_size/1048576:.1f} MB, over the 10 MB limit: save a smaller copy' if f.stat().st_size>UPLOAD_MAX else ''
        wrong+=bool(why); print(f'  NOT READY {f}: {why}' if why else f'  ready {f}')
    if wrong: sys.exit(1)
    print('\nRun this before EACH click on Upload, one picture at a time:\n'+(HERE/'flow-upload.js').read_text(encoding='utf-8').strip())

def start(picture,size):
    """A start frame in the exact video shape, so Flow does not crop or stretch it and the video's first frame matches the still."""
    f=pathlib.Path(picture).expanduser().resolve(); a,b=map(int,size.split(':')); w,h=(1080,1080*b//a) if a<b else (1080*a//b,1080); im=Image.open(f).convert('RGB')
    if b_:=bars(im): print(f'  LOOK: black bars at the edges ({b_}). The video will keep them')
    out=f.with_name(f.stem+'-start.png'); ImageOps.fit(im,(w,h),Image.LANCZOS).save(out); print(f'  start frame {w}x{h}: {out}')
    if min(im.size)<700: print(f'  LOOK: the still is only {im.width}x{im.height}, so the start will look soft')

def clip(out,paths):
    """Joins the parts of one video and files it only when it is whole and unchanged."""
    parts={}; shas=set(); total=set()
    for path in paths:
        for sha,n,all_,data in re.findall(r'FLOWVID (\w{64}) (\d+)/(\d+) ([A-Za-z0-9+/=]+) FLOWVIDEND',pathlib.Path(path).read_text(encoding='utf-8')): parts[int(n)]=data; shas.add(sha); total.add(int(all_))
    if not parts: sys.exit('NOT FILED: no whole part of a video in these answers. Collect again with __flow.clip(1)')
    if len(shas)!=1: sys.exit('NOT FILED: these parts are from different videos')
    if gone:=[n for n in range(1,max(total)+1) if n not in parts]: sys.exit(f'NOT FILED: part {", ".join(map(str,gone))} of {max(total)} is missing: __flow.clip({gone[0]})')
    data=base64.b64decode(''.join(parts[n] for n in sorted(parts)))
    if hashlib.sha256(data).hexdigest()!=shas.pop(): sys.exit('NOT FILED: the video arrived damaged. Collect it again')
    if data[4:8]!=b'ftyp': sys.exit('NOT FILED: this is not an MP4 video')
    f=pathlib.Path(out).expanduser().resolve(); f.parent.mkdir(parents=True,exist_ok=True)
    if f.exists(): old=f.with_name(f'{f.stem}-old-{int(time.time())}{f.suffix}'); f.replace(old); print('  the older one is kept as',old.name)
    f.write_bytes(data); print(f'  filed {f}  {len(data)/1048576:.1f} MB, whole')

RUN_HOURS=24 # an approval is for one run, so it does not outlive a day

def account(email,use=False,backup=False,switch=False,credits=None,need=None,resets=''):
    """Is this the right Google account, and does it have enough credits? Accounts are kept as fingerprints, so no address is ever stored."""
    f=HERE/'account.txt'; r=HERE/'run.json'; me=hashlib.sha256(email.strip().lower().encode()).hexdigest()[:16]; old=f.read_text(encoding='utf-8').strip() if f.exists() else ''
    run=json.loads(r.read_text(encoding='utf-8')) if r.exists() else {}
    if time.time()-run.get('at',0)>RUN_HOURS*3600: run={}
    known=run.get('accounts',{})
    if switch:
        if me not in known: sys.exit('NOT APPROVED for this run. Do not use this account. ASK THE USER; if they are away, finish what costs no credits and ask in the last message')
        if credits is not None: known[me]=credits; r.write_text(json.dumps(run),encoding='utf-8')
        if credits is not None and credits<(need or 1): sys.exit(f'APPROVED, but it has only {credits} credits, {need or 1} needed. Try the next approved account, or go on without credits')
        print('APPROVED for this run: go on with this account'); return
    if backup:
        if not known: sys.exit('Name the main account first: flow.py account EMAIL --use')
        if credits is None: sys.exit('Read its credits first, in its own Flow page: __flow.balance(). A backup that was never opened may not be signed in')
        known[me]=credits; need=run.get('need') if need is None else need
    elif use:
        f.write_text(me+'\n',encoding='utf-8'); run={'at':time.time(),'need':need,'accounts':{me:credits}}; known=run['accounts']
    elif not old: f.write_text(me+'\n',encoding='utf-8')
    if use or backup: run['need']=need; r.write_text(json.dumps(run),encoding='utf-8')
    if use: print('NOW THE USUAL ACCOUNT: go on')
    elif backup: print('BACKUP APPROVED for this run')
    else: print(('SAME ACCOUNT as last time. ' if old==me else 'DIFFERENT ACCOUNT from last time. ' if old else 'FIRST ACCOUNT. ')+'ASK THE USER which account to use, unless they or the project already named it; then run this again with --use')
    if need is None or credits is None: return
    total=sum(v or 0 for v in known.values()) if backup else credits; when=f' They reset {resets}.' if resets else ''
    if total>=need: print(f'ENOUGH CREDITS: {total} here, {need} needed for the whole job')
    else: print(f'NOT ENOUGH CREDITS: {total} here, {need} needed for the whole job, {need-total} short.{when} ASK NOW whether this is the right account, and offer to switch or to add a backup account')

def main():
    for s in (sys.stdout,sys.stderr): s.reconfigure(encoding='utf-8')
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); c=p.add_subparsers(dest='what',required=True)
    x=c.add_parser('plan'); x.add_argument('folder'); x.add_argument('--redo',nargs='+',default=[])
    x=c.add_parser('check'); x.add_argument('size',nargs='?',default='')
    c.add_parser('tools'); x=c.add_parser('caught',aliases=['mistake']); x.add_argument('wrong'); x.add_argument('fix',nargs='?',default=''); x.add_argument('--why',default=''); x.add_argument('--tries',type=int,default=0)
    x=c.add_parser('known'); x.add_argument('words',nargs='+'); x=c.add_parser('learning'); x.add_argument('to',nargs='?',choices=('on','off'))
    x=c.add_parser('account'); x.add_argument('email'); x.add_argument('--credits',type=int); x.add_argument('--need',type=int); x.add_argument('--resets',default=''); g=x.add_mutually_exclusive_group(); [g.add_argument('--'+k,action='store_true') for k in ('use','backup','switch')]
    x=c.add_parser('ledger'); x.add_argument('--drop',nargs='+',type=int)
    x=c.add_parser('apply'); x.add_argument('wrong'); x.add_argument('fix'); x.add_argument('--covers',nargs='+',type=int,default=[])
    x=c.add_parser('upload'); x.add_argument('pictures',nargs='+')
    x=c.add_parser('start'); x.add_argument('picture'); x.add_argument('--size',default='9:16',choices=('9:16','16:9')); x=c.add_parser('clip'); x.add_argument('out'); x.add_argument('--from',dest='source',nargs='+',required=True)
    x=c.add_parser('js'); x.add_argument('media',nargs='*')
    x=c.add_parser('file'); x.add_argument('folder'); x.add_argument('pairs',nargs='+'); x.add_argument('--from',dest='source',nargs='+')
    a=p.parse_args(); J=json.dumps
    if a.what=='check': print(check_script(J(a.size))); return
    if a.what=='tools': print(tools()); return
    if a.what in ('caught','mistake'): learn.caught(a.wrong,fix=a.fix,why=a.why,tries=a.tries); return
    if a.what=='known': learn.known(' '.join(a.words)); return
    if a.what=='account': account(a.email,a.use,a.backup,a.switch,a.credits,a.need,a.resets); return
    if a.what=='learning': learn.switch(a.to); return
    if a.what=='ledger': learn.drop(a.drop) if a.drop else learn.show(); return
    if a.what=='apply': learn.apply(a.wrong,a.fix,a.covers); return
    if a.what=='upload': upload(a.pictures); return
    if a.what=='start': start(a.picture,a.size); return
    if a.what=='clip': clip(a.out,a.source); return
    if a.what=='js': print(collect_script(J([m[:8] for m in a.media]))); return
    folder=pathlib.Path(a.folder).expanduser().resolve(); orders=load(folder); results=folder/'flow/results'; ids={o['id'] for o in orders}
    pairs=[(x.split('=',1)[0],x.split('=',1)[1][:8]) for x in a.pairs if '=' in x] if a.what=='file' else []
    if a.what=='file' and len(pairs)!=len(a.pairs): sys.exit('write each picture as ID=MEDIA')
    if bad:=[i for i in [*getattr(a,'redo',[]),*(i for i,_ in pairs)] if i not in ids]: sys.exit(f'no such order: {bad}')
    if a.what=='plan':
        for i in a.redo: learn.caught('a picture had to be made again',i)
    if a.what=='plan': plan(orders,results,a.redo)
    else: sys.exit(1 if file(orders,results,pairs,a.source) else 0)

if __name__=='__main__': main()
