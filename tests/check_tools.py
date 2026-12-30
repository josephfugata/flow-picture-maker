"""The short page commands on a pretend page, and the trouble the page notes by itself.
Run: uv run --no-project --with playwright --with pillow python tests/check_tools.py"""
import glob,io,os,pathlib,subprocess,sys
from PIL import Image
from playwright.sync_api import sync_playwright
os.environ['FLOW_LEDGER']=os.devnull # a test is not a picture run
H=pathlib.Path(__file__).resolve().parent.parent; bad=0
def say(good,name,got=''): global bad; bad+=not good; print('ok  ' if good else 'BAD ',name,'->',str(got).strip()[:120])
def run(f,*a): return subprocess.run(['uv','run','-q','--script',str(f),*a],capture_output=True,text=True)
def pic(w,h): b=io.BytesIO(); Image.new('RGB',(w,h),'red').save(b,'JPEG'); return b.getvalue()
PAGE='''<meta charset=utf-8><body><div role=textbox contenteditable aria-label="What do you want to create?">x</div><button aria-label="Start generation">go</button>
<button aria-label="Settings trigger">Nano Banana 2.1 x1</button><button aria-label="Aspect ratio: 9:16">9:16</button><button role=radio aria-checked=true>Image</button>
<button role=radio aria-checked=true>Medium</button><button role=radio aria-checked=true>x1</button><p>Generating will use 0 credits</p>
<div role=group aria-label="A red door"><img data-media-id="aaaaaaaa-1" src="https://flow.test/asb/pic=s512-rw"></div><div role=group aria-label="A lamp"><img data-media-id="bbbbbbbb-1" src="https://flow.test/asb/pic=s512-rw"></div><div role=group aria-label="A slow cat">43% A slow cat</div><div role=group aria-label="A bad, dog">Failed</div><div role=group aria-label="Media filters">search</div></body>'''
with sync_playwright() as p:
    found=sorted(glob.glob(str(pathlib.Path.home()/'Library/Caches/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell')))
    b=p.chromium.launch(**({'executable_path':found[-1]} if found else {}))
    try:
        pg=b.new_page(); pg.route('**/*',lambda r:r.fulfill(body=pic(768,1376),content_type='image/jpeg') if '/asb/' in r.request.url else r.fulfill(body=PAGE,content_type='text/html'))
        pg.goto('https://flow.test/'); got=pg.evaluate(run(H/'flow.py','tools').stdout); say(got=='FLOW TOOLS READY','tools load',got)
        for name,js,want in (('check, right shape',"__flow.check('9:16')",'FLOW OK'),('check, wrong shape',"__flow.check('4:3')",'FLOW CHANGED: shape is not 4:3'),('check, no shape','__flow.check()','FLOW OK'),
         ('list','__flow.list()','NOT DONE YET 43% A slow cat\nFAILED, will not come A bad, dog\naaaaaaaa A red door\nbbbbbbbb A lamp\n'),('nothing attached is right','__flow.attached(0)','attached: 0'),
         ('one picture','__flow.pics("bbbbbbbb-1")','FLOWEND 1 LEFT  BAD \nFLOWABSENT \nFLOWLOG Flow refused or failed a picture: A bad  dog'),('all pictures','__flow.pics()','FLOWEND 2 LEFT')):
            got=pg.evaluate(js); say(want in got,name,got[-90:])
        def guard(n):
            try: return pg.evaluate(f'__flow.attached({n})')
            except Exception as e: return str(e)
        x=guard(1); say('Do not send' in x,'stops when none is attached',x); say(pg.evaluate("sessionStorage.getItem('__flowlog')") in (None,'[]'),'one miss is normal and not noted'); guard(1)
        pg.evaluate("()=>{const i=new Image();i.alt='Ingredient image';document.body.append(i)}"); say(guard(1)=='attached: 1','passes with one attached',guard(1)); say('Do not send' in guard(2),'stops when one is missing',guard(2))
        got=pg.evaluate('__flow.pics("aaaaaaaa")'); say(got.endswith('FLOWLOG a reference did not attach after two tries'),'trouble goes along with the pictures',got[-90:])
        got=pg.evaluate('__flow.pics("aaaaaaaa")'); say('FLOWLOG' not in got,'and only once',got[-40:])
        pg.reload(); pg.evaluate(run(H/'flow.py','tools').stdout); got=pg.evaluate('__flow.pics("aaaaaaaa")'); say('FLOWLOG the page was reloaded' in got,'a reload is noted',got[-60:])
        # the stops hold in code, not only in the steps
        for name,change,want in (('a cost',"document.querySelector('p').innerText='Generating will use 5 credits'",'costs 5 credits'),('a warning',"document.querySelector('p').innerText='We noticed unusual activity'",'unusual activity'),
         ('a robot check',"(()=>{document.querySelector('p').innerText='';const f=document.createElement('iframe');f.title='recaptcha challenge';f.height=400;document.body.append(f)})()",'robot check')):
            pg.goto('https://flow.test/'); pg.evaluate(run(H/'flow.py','tools').stdout); x=guard(0); first='has not passed' in x; pg.evaluate("__flow.check('9:16')"); fine=guard(0)=='attached: 0'; pg.evaluate(change); x=guard(0); say(first and fine and want in x and 'Do not send' in x,'refuses before sending: '+name,x)
        pg.goto('https://flow.test/'); pg.evaluate(run(H/'flow.py','tools').stdout); pg.evaluate("__flow.check('9:16')")
        # attach by name: a picker that attaches at once, or only after its own button
        def picker(body,second,keeps='true'):
            pg.evaluate('''([body,second,keeps])=>{document.body.innerHTML='<div role=textbox contenteditable aria-label="What do you want to create?">a long prompt</div><button aria-label="Add ingredients to the prompt box" id=o>+</button><div id=p></div>';
              const add=()=>{const i=new Image();i.alt='Ingredient image';document.body.append(i);p.innerHTML='';if(!keeps)document.querySelector('[role=textbox]').innerText=''};
              o.onclick=()=>{p.innerHTML=body;p.querySelectorAll('[role=option]').forEach(e=>e.onclick=()=>{if(second){const b=document.createElement('button');b.innerText='Add to prompt';b.onclick=add;p.append(b)}else add()})}}''',[body,second,keeps=='true'])
            try: return pg.evaluate("__flow.attach('baker-sheet')")
            except Exception as e: return str(e)
        one='<div role=option>01-baker-sheet.png</div><div role=option>02-lamp.png</div>'
        for name,args,want in (('attaches at once',(one,False),'attached: 1 | prompt: 13 characters'),('attaches after a second button',(one,True),'attached: 1 | prompt: 13'),('two with that name',(one+one,False),'2 choices named baker-sheet'),
         ('lost prompt',(one,False,'false'),'the prompt text was lost')): x=picker(*args); say(want in x and ('Do not send' in x)==('attached: 1 |' not in x),'attach by name: '+name,x)
        # a long project: only the pictures near the view are on the page
        pg.evaluate('''()=>{document.body.innerHTML='<div id=s style="height:500px;overflow-y:auto"><div style="height:6000px;position:relative" id=t></div></div>';
          const draw=()=>{t.innerHTML='';for(let k=0;k<20;k++){const y=k*300;if(Math.abs(y-s.scrollTop)<700){const i=new Image();i.dataset.mediaId='pic000'+String(k).padStart(2,'0')+'-1';i.src='https://flow.test/asb/pic=s512-rw';i.style='position:absolute;height:200px;top:'+y+'px';t.append(i)}}};s.onscroll=draw;draw()}''')
        got=pg.evaluate("__flow.pics('pic00001','pic00018','nothere1')"); say('FLOWPIC pic00018' in got and 'FLOWEND 2 LEFT' in got and 'FLOWABSENT nothere1' in got,'scrolls to a picture out of view, names one that is not there',got[-60:])
        say(pg.evaluate('s.scrollTop')==0,'and scrolls back'); say('more may be further down' in pg.evaluate('__flow.list()'),'the list says there is more')
    finally: b.close()
print('PASS' if not bad else f'FAIL: {bad}'); sys.exit(bool(bad))
