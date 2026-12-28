"""Pretend Flow page: the page check must pass on the page as learned, and speak up for every kind of change.
Run: uv run --no-project --with playwright --with pillow python tests/check_flow.py"""
import base64,glob,io,json,pathlib,subprocess,sys,tempfile,os
from PIL import Image
from playwright.sync_api import sync_playwright
os.environ.pop('CLAUDE_CODE_SESSION_ID',None) # a test is not a picture run
F=pathlib.Path(__file__).resolve().parent.parent/'flow.py'
js=lambda *a:subprocess.run(['uv','run','-q','--script',str(F),*a],capture_output=True,text=True,check=True).stdout
def pic(w,h): b=io.BytesIO(); Image.new('RGB',(w,h),'red').save(b,'JPEG'); return b.getvalue()
BASE='''<body><div role=textbox contenteditable aria-label="What do you want to create?">x</div><button aria-label="Start generation">go</button>
<button aria-label="Settings trigger">🍌 Nano Banana 2.1 crop x1</button><button aria-label="Aspect ratio: 9:16">9:16</button>
<button role=radio aria-checked=true>image Image</button><button role=radio aria-checked=false>videocam Video</button><button role=radio aria-checked=false>Low</button>
<button role=radio aria-checked=true>Medium</button><button role=radio aria-checked=true>x1</button><button role=radio aria-checked=false>x2</button>
<p>Generating will use 0 credits</p><iframe title=reCAPTCHA src="https://flow.test/recaptcha/anchor?x" style="visibility:hidden" width=256 height=60></iframe>
<img data-media-id="aaaaaaaa-1" src="https://flow.test/asb/pic=s512-rw"></body>'''
CASES=[('as learned','','','FLOW OK'),('restyled and moved','<body>','<body style="direction:rtl;font-size:30px"><h1>New look</h1>','FLOW OK'),
 ('send button renamed','Start generation','Create','FLOW CHANGED: start'),('prompt box renamed','What do you want to create?','Describe it','FLOW CHANGED: box'),
 ('costs credits','use 0 credits','use 5 credits','FLOW STOP: a picture now costs 5'),('credit words changed','Generating will use','This costs','FLOW CHANGED: credit line'),
 ('other model','Banana 2.1 crop','Banana 3 crop','FLOW CHANGED: model'),('lite model','Banana 2.1 crop','Banana 2.1 Lite crop','FLOW CHANGED: model'),
 ('other thinking level','aria-checked=true>Medium','aria-checked=false>Medium','FLOW CHANGED: choice "Medium"'),('wrong shape','Aspect ratio: 9:16','Aspect ratio: 16:9','FLOW CHANGED: shape'),
 ('robot check','</body>','<iframe title="recaptcha challenge" src="https://flow.test/recaptcha/bframe" width=400 height=580></iframe></body>','FLOW STOP: a robot check'),
 ('only previews','asb/pic','asb/small','FLOW CHANGED: collecting gives only 286x512'),('new project','<img data-media-id="aaaaaaaa-1" src="https://flow.test/asb/pic=s512-rw">','','full picture not checked')]
bad=0
with sync_playwright() as p:
    found=sorted(glob.glob(str(pathlib.Path.home()/'Library/Caches/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell'))) # use the one already there on a Mac
    b=p.chromium.launch(**({'executable_path':found[-1]} if found else {}))
    try:
        pg=b.new_page(); html={'v':BASE}
        def serve(r):
            u=r.request.url
            if '/asb/' in u: r.fulfill(body=pic(286,512) if 'small' in u or 's512' in u else pic(768,1376),content_type='image/jpeg')
            elif 'captcha' in u: r.fulfill(body='x',content_type='text/html')
            else: r.fulfill(body='<meta charset=utf-8>'+html['v'],content_type='text/html')
        pg.route('**/*',serve); script=js('check','9:16')
        for name,a_,b_,want in CASES:
            assert not a_ or a_ in BASE,name
            html['v']=BASE.replace(a_,b_) if a_ else BASE; pg.goto('https://flow.test/'); got=pg.evaluate(script); good=want in got; bad+=not good; print('ok  ' if good else 'BAD ',name,'->',got[:130])
        html['v']=BASE; pg.goto('https://flow.test/'); full=pg.evaluate(js('js'))
        html['v']=BASE.replace('asb/pic','asb/small'); pg.goto('https://flow.test/'); small=pg.evaluate(js('js'))
    finally: b.close()
with tempfile.TemporaryDirectory() as d:
    d=pathlib.Path(d); (d/'flow').mkdir(); (d/'flow/orders.json').write_text(json.dumps(dict(film='T',style='s',avoid='a',size='9:16',orders=[dict(id='01-a',title='A',use='u',prompt='p')])))
    for name,t,code,want in (('preview refused',small,1,'small preview'),('full picture filed',full,0,'filed 01-a  768x1376')):
        (d/'got.txt').write_text(t); r=subprocess.run(['uv','run','-q','--script',str(F),'file',str(d),'01-a=aaaaaaaa','--from',str(d/'got.txt')],capture_output=True,text=True); good=r.returncode==code and want in r.stdout; bad+=not good; print('ok  ' if good else 'BAD ',name,'->',(r.stdout+r.stderr).strip()[:110])
print('PASS' if not bad else f'FAIL: {bad}'); sys.exit(bool(bad))
