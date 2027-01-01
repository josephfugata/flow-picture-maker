"""Animating a still on a pretend page: the settings check, the spending limit, the start frame, and collecting a video in parts.
Run: uv run --no-project --with playwright --with pillow python tests/check_video.py"""
import glob,hashlib,os,pathlib,subprocess,sys,tempfile
from PIL import Image
from playwright.sync_api import sync_playwright
os.environ['FLOW_LEDGER']=os.devnull # a test is not a picture run
H=pathlib.Path(__file__).resolve().parent.parent; bad=0
def say(good,name,got=''): global bad; bad+=not good; print('ok  ' if good else 'BAD ',name,'->',str(got).strip()[:120])
def run(*a): return subprocess.run(['uv','run','-q','--script',str(H/'flow.py'),*map(str,a)],capture_output=True,text=True)
VIDEO=b'\0\0\0\x18ftypmp42'+bytes(i*7%251 for i in range(2_600_000)) # two parts long
PAGE='''<meta charset=utf-8><body><button id=s>Start</button><button id=e>End</button><div role=textbox contenteditable aria-label="What do you want to create?">x</div><button aria-label="Start generation">go</button>
<button aria-label="Settings trigger">Video · 720p · 3s <i>crop_9_16</i> x1</button><button role=radio aria-checked=false>image Image</button><button role=radio aria-checked=true>videocam Video</button>
<button role=radio aria-checked=true>crop_free Frames</button><button role=radio aria-checked=false>16:9</button><button role=radio aria-checked=true>crop_9_16 9:16</button><button role=radio aria-checked=true>720p</button>
<button role=radio aria-checked=true>x1</button><button aria-label="Select model family">Omni 1.2 Flash arrow</button><p>Length <b>3 Sec</b></p><p id=c>Generating will use 9 credits</p>
<div role=group aria-label="A runner"><img alt="Generated video thumbnail" src="data:,"></div>
<button aria-label="Account details" onclick="d.hidden=false">me</button><div id=d role=dialog aria-label="Account settings" hidden><button aria-label="Close account panel" onclick="d.hidden=true">close</button><p>me@example.com</p><p id=n>1,031 Google Flow credits</p><p>Resets Jan 3 at 8:42 AM</p></div>
<script>s.onclick=()=>{const o=document.createElement('div');o.setAttribute('role','option');o.innerText='hero-start.png';o.onclick=()=>{o.remove();const i=new Image(20,20);i.alt='Ingredient image';s.replaceWith(i)};document.body.append(o)}</script></body>'''
with sync_playwright() as p:
    found=sorted(glob.glob(str(pathlib.Path.home()/'Library/Caches/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell')))
    b=p.chromium.launch(**({'executable_path':found[-1]} if found else {}))
    try:
        pg=b.new_page(); pg.route('**/*',lambda r:r.abort() if 'preview' in r.request.url else r.fulfill(body=VIDEO,content_type='video/mp4') if '/video/' in r.request.url else r.fulfill(body=PAGE,content_type='text/html')); tools=run('tools').stdout
        def ev(js):
            try: return pg.evaluate(js)
            except Exception as e: return str(e)
        def fresh(change='',balance=True): pg.goto('https://flow.test/'); pg.evaluate('sessionStorage.clear()'); pg.evaluate(tools); change and pg.evaluate(change); return ev('__flow.balance()') if balance else ''
        fresh(); got=ev('__flow.framed()'); say('run __flow.video first' in got,'nothing is sent before the check',got)
        got=ev('__flow.video()'); say('how many credits the user allows' in got,'a spending limit is needed',got); got=ev('__flow.video({credits:5})'); say('costs 9 credits' in got,'too dear for the limit',got)
        got=ev('__flow.video({credits:18})'); say(got=='VIDEO OK: 9 credits each, 2 allowed in this run','settings as learned',got); got=ev('__flow.framed()'); say('0 frames are' in got,'no start frame yet',got)
        got=ev('__flow.attached(0)'); say('video settings' in got,'a picture order is refused on video settings',got)
        got=ev("__flow.frame('hero-start')"); say(got.startswith('attached: 1'),'start frame by name',got); got=ev('__flow.framed()'); say('9 of 18 used' in got,'first video',got)
        ev('__flow.framed()'); got=ev('__flow.framed()'); say('pass the 18 credits' in got,'the third is over the limit',got); got=ev('__flow.video({credits:18})'); say('18 of the allowed 18' in got,'and a new check does not reset it',got)
        pg.reload(); pg.evaluate(tools); ev('__flow.balance()'); got=ev('__flow.video({credits:18})'); say('18 of the allowed 18' in got,'nor does a reload',got)
        fresh("c.innerText='Generating will use 0 credits'"); ev('__flow.video({credits:1})'); ev("__flow.frame('hero')"); got=ev('__flow.framed()'); say('framed' in got and '0 credits' in got,'a free video is fine',got)
        # the balance of the open account
        got=fresh(); say(got=='BALANCE: me@example.com has 1031 credits, resets Jan 3 at 8:42 AM','address, credits and reset date are read',got); say(pg.evaluate('d.hidden'),'and the panel is closed again')
        fresh('',False); got=ev('__flow.video({credits:18})'); say('read the credits of this account first' in got,'no video before the balance is read',got)
        fresh("n.innerText='4 Google Flow credits'"); got=ev('__flow.video({credits:18})'); say('OUT OF CREDITS: this account has 4' in got,'an account with too few credits',got)
        fresh("n.innerText='0 Google Flow credits'"); got=ev('__flow.video({credits:18})'); say('has 0 left' in got,'an empty account',got)
        fresh("n.innerText='10 Google Flow credits'"); got=ev('__flow.video({credits:90})'); say('1 allowed in this run' in got,'the balance is a limit too',got); ev("__flow.frame('hero')"); ev('__flow.framed()'); got=ev('__flow.framed()'); say('OUT OF CREDITS: this account has 1 left' in got,'it runs out midway',got)
        got=fresh("n.nextElementSibling.innerText='Credits refresh daily at 1:29 PM'"); say(got.endswith('resets daily at 1:29 PM'),'a free account refreshes daily',got)
        fresh("n.innerText='Something new'",False); got=ev('__flow.balance()'); say('no credit line' in got and 'read the credits' in ev('__flow.video({credits:18})'),'a changed panel is not a zero',got)
        fresh("document.querySelector('[aria-label=\"Account details\"]').remove()",False); got=ev('__flow.balance()'); say('open any project first' in got,'the home page has no panel',got)
        for name,change,want in (('longer video',"document.querySelector('b').innerText='8 Sec'",'length shows 8'),('several at once',"[...document.querySelectorAll('[role=radio]')].pop().setAttribute('aria-checked','false')",'"x1" is not selected'),
         ('other model',"document.querySelector('[aria-label=\"Select model family\"]').innerText='Veo 3.1'",'model shows "Veo'),('panel closed',"document.querySelectorAll('[role=radio]').forEach(e=>e.remove())",'Is the settings panel open')):
            fresh(change); got=ev('__flow.video({credits:18})'); say(got.startswith('VIDEO CHANGED') and want in got and 'run __flow.video first' in ev('__flow.framed()'),'refuses: '+name,got)
        fresh(); ev('__flow.video({credits:90})'); ev("__flow.frame('hero')"); ev("c.innerText='Generating will use 24 credits'"); got=ev('__flow.framed()'); say('now costs 24' in got,'the price went up after the check',got)
        fresh(); ev('__flow.video({credits:90})'); ev("__flow.frame('hero')"); ev("e.remove()"); got=ev('__flow.framed()'); say('only the start frame' in got,'an end frame is filled',got)
        got=ev('__flow.list()'); say('VIDEO READY A runner' in got,'a finished video is listed',got); got=ev('__flow.clip()'); say('no video is open' in got,'no video open',got)
        ev("(()=>{const v=document.createElement('video');v.id='pv';v.src='/preview';document.body.append(v)})()"); ev('new Promise(r=>setTimeout(r,300))'); got=ev('__flow.clip()'); say('only the preview' in got,'the tile preview is not the video',got); ev('pv.remove()')
        ev("new Promise(r=>{const v=document.createElement('video');v.src='/video/x';document.body.append(v);setTimeout(r,500)})"); one,two=ev('__flow.clip(1)'),ev('__flow.clip(2)'); say('1/2' in one[:90] and 'last part' in two,'two parts',two[-20:]); say('has 2 parts' in ev('__flow.clip(3)'),'no third')
    finally: b.close()
with tempfile.TemporaryDirectory() as d:
    d=pathlib.Path(d); (d/'1').write_text(one); (d/'2').write_text(two); (d/'x').write_text(two.replace('BCD','BCE',1) if 'BCD' in two else two[:90]+('A' if two[90]!='A' else 'B')+two[91:]); out=d/'v'/'a.mp4'
    r=run('clip',out,'--from',d/'1'); say(r.returncode and 'part 2 of 2 is missing' in r.stderr,'a missing part is named',r.stderr); r=run('clip',out,'--from',d/'1',d/'x'); say(r.returncode and 'damaged' in r.stderr,'a damaged video is refused',r.stderr)
    r=run('clip',out,'--from',d/'2',d/'1'); say(not r.returncode and out.read_bytes()==VIDEO,'joined in any order, byte for byte',r.stdout+r.stderr); r=run('clip',out,'--from',d/'1',d/'2'); say(len(list(out.parent.iterdir()))==2,'the older one is kept',r.stdout)
    Image.new('RGB',(768,1376),'red').save(d/'hero.jpg'); r=run('start',d/'hero.jpg'); say((d/'hero-start.png').is_file() and Image.open(d/'hero-start.png').size==(1080,1920),'start frame in the video shape',r.stdout+r.stderr)
print('PASS' if not bad else f'FAIL: {bad}'); sys.exit(bool(bad))
