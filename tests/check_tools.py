"""The short page commands on a pretend page, and the mistake log in a throwaway copy of the repo.
Run: uv run --no-project --with playwright --with pillow python tests/check_tools.py"""
import glob,io,pathlib,shutil,subprocess,sys,tempfile
from PIL import Image
from playwright.sync_api import sync_playwright
H=pathlib.Path(__file__).resolve().parent.parent; bad=0
def say(good,name,got=''): global bad; bad+=not good; print('ok  ' if good else 'BAD ',name,'->',str(got).strip()[:120])
def run(f,*a): return subprocess.run(['uv','run','-q','--script',str(f),*a],capture_output=True,text=True)
def pic(w,h): b=io.BytesIO(); Image.new('RGB',(w,h),'red').save(b,'JPEG'); return b.getvalue()
PAGE='''<meta charset=utf-8><body><div role=textbox contenteditable aria-label="What do you want to create?">x</div><button aria-label="Start generation">go</button>
<button aria-label="Settings trigger">Nano Banana 2.1 x1</button><button aria-label="Aspect ratio: 9:16">9:16</button><button role=radio aria-checked=true>Image</button>
<button role=radio aria-checked=true>Medium</button><button role=radio aria-checked=true>x1</button><p>Generating will use 0 credits</p>
<div role=group aria-label="A red door"><img data-media-id="aaaaaaaa-1" src="https://flow.test/asb/pic=s512-rw"></div><div role=group aria-label="A lamp"><img data-media-id="bbbbbbbb-1" src="https://flow.test/asb/pic=s512-rw"></div><div role=group aria-label="A slow cat">43% A slow cat</div><div role=group aria-label="Media filters">search</div></body>'''
with sync_playwright() as p:
    found=sorted(glob.glob(str(pathlib.Path.home()/'Library/Caches/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell')))
    b=p.chromium.launch(**({'executable_path':found[-1]} if found else {}))
    try:
        pg=b.new_page(); pg.route('**/*',lambda r:r.fulfill(body=pic(768,1376),content_type='image/jpeg') if '/asb/' in r.request.url else r.fulfill(body=PAGE,content_type='text/html'))
        pg.goto('https://flow.test/'); got=pg.evaluate(run(H/'flow.py','tools').stdout); say(got=='FLOW TOOLS READY','tools load',got)
        for name,js,want in (('check, right shape',"__flow.check('9:16')",'FLOW OK'),('check, wrong shape',"__flow.check('4:3')",'FLOW CHANGED: shape is not 4:3'),('check, no shape','__flow.check()','FLOW OK'),
         ('list','__flow.list()','NOT DONE YET 43% A slow cat\naaaaaaaa A red door\nbbbbbbbb A lamp\nattached: 0'),('nothing attached is right','__flow.attached(0)','attached: 0'),
         ('one picture','__flow.pics("bbbbbbbb-1")','FLOWEND 1 LEFT'),('all pictures','__flow.pics()','FLOWEND 2 LEFT')):
            got=pg.evaluate(js); say(want in got,name,got[-90:])
        def guard(n):
            try: return pg.evaluate(f'__flow.attached({n})')
            except Exception as e: return str(e)
        say('Do not send' in guard(1),'stops when none is attached',guard(1))
        pg.evaluate("()=>{const i=new Image();i.alt='Ingredient image';document.body.append(i)}"); say(guard(1)=='attached: 1','passes with one attached',guard(1)); say('Do not send' in guard(2),'stops when one is missing',guard(2))
    finally: b.close()
with tempfile.TemporaryDirectory() as d:
    d=pathlib.Path(d); git=lambda *a:subprocess.run(['git','-C',str(d),*a],capture_output=True,text=True).stdout.strip()
    for f in ('flow.py','flow-page.json','flow-check.js','flow-upload.js','MISTAKES.md'): shutil.copy(H/f,d)
    git('init','-q'); git('config','user.name','t'); git('config','user.email','t@example.com'); git('config','commit.gpgsign','false'); git('add','-A'); git('commit','-qm','start'); F=d/'flow.py'; log=lambda:(d/'MISTAKES.md').read_text()
    r=run(F,'mistake','first thing','fixed so'); say('auto-commit is off' in r.stdout and git('rev-list','--count','HEAD')=='1' and '| first thing | fixed so | Open |' in log(),'off by default: saved, not committed',r.stdout)
    git('config','--local','flowpicturemaker.autocommit','true'); (d/'other.txt').write_text('x'); git('add','other.txt')
    r=run(F,'mistake','second | thing','fixed so'); say('committed, not pushed' in r.stdout and git('show','--name-only','--format=','HEAD')=='MISTAKES.md' and 'other.txt' in git('diff','--cached','--name-only'),'commits that file only',r.stdout)
    n=git('rev-list','--count','HEAD'); r=run(F,'mistake','second / thing','again'); say('already' in r.stdout and git('rev-list','--count','HEAD')==n,'same row is not added twice',r.stdout)
    before=log()
    for x in ('see /Users/bob/film','see ~/film','mail bob@example.com','at https://example.com/x'): r=run(F,'mistake',x,'y'); say(r.returncode==1 and 'NOT SAVED' in r.stderr and log()==before,'private detail refused: '+x,r.stderr)
print('PASS' if not bad else f'FAIL: {bad}'); sys.exit(bool(bad))
