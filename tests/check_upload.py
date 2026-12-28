"""Pretend pages that open a file window in different ways: the upload script must keep each one closed, name the field, then let go.
Run: uv run --no-project --with playwright --with pillow python tests/check_upload.py"""
import glob,pathlib,subprocess,sys,tempfile,os
from PIL import Image
from playwright.sync_api import sync_playwright
os.environ.pop('CLAUDE_CODE_SESSION_ID',None) # a test is not a picture run
F=pathlib.Path(__file__).resolve().parent.parent/'flow.py'
MAKE="const i=document.createElement('input');i.type='file';i.multiple=true;i.onchange=()=>document.title='got '+i.files[0].name;"
PAGES={'field made at the click, on the page (as learned)':MAKE+'document.body.append(i);i.click()','field never put on the page':MAKE+'i.click()',
 'opened with showPicker':MAKE+'document.body.append(i);i.showPicker()','field already on the page, inside a label':None}
LABEL="<label id=up>Upload<input type=file hidden onchange=\"document.title='got '+this.files[0].name\"></label>"
bad=0
def say(good,name,got): global bad; bad+=not good; print('ok  ' if good else 'BAD ',name,'->',got)
run=lambda *a:subprocess.run(['uv','run','-q','--script',str(F),'upload',*map(str,a)],capture_output=True,text=True)
with tempfile.TemporaryDirectory() as d, sync_playwright() as p:
    pic=pathlib.Path(d)/'my sheet.jpg'; Image.new('RGB',(1376,768),'red').save(pic); pic2=pic.with_name('second.jpg'); Image.new('RGB',(768,768),'blue').save(pic2); note=pathlib.Path(d)/'note.txt'; note.write_text('x'); big=pathlib.Path(d)/'big.png'; big.write_bytes(b'x'*(10*1024*1024+1))
    out=run(pic); script=out.stdout[out.stdout.index('(()=>'):]; say(out.returncode==0,'a good picture is ready','exit '+str(out.returncode))
    for name,f,want in (('text file refused',note,'not a picture'),('over 10 MB refused',big,'over the 10 MB'),('missing file refused',pic.with_name('no.png'),'not found')):
        r=run(f); say(r.returncode==1 and want in r.stdout and '(()=>' not in r.stdout,name,r.stdout.strip()[-60:])
    found=sorted(glob.glob(str(pathlib.Path.home()/'Library/Caches/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell')))
    b=p.chromium.launch(**({'executable_path':found[-1]} if found else {}))
    try:
        for name,js in PAGES.items():
            pg=b.new_page(); pg.set_content(LABEL if js is None else '<button id=up>Upload</button>'); windows=[]; pg.on('filechooser',lambda c:windows.append(c))
            if js: pg.evaluate("js=>document.getElementById('up').onclick=()=>eval(js)",js)
            for turn,f in ((1,pic),(2,pic2)): # it must work again for the next picture
                pg.evaluate("document.title=''"); pg.evaluate(script); pg.click('#up'); pg.wait_for_timeout(150); field=pg.locator('[aria-label="flow-upload-field"]'); n=field.count()
                if n==1: field.set_input_files(str(f))
                t=pg.title(); say(n==1 and not windows and t=='got '+f.name,f'{name}, picture {turn}',f'{n} field, {len(windows)} windows, {t}')
            pg.click('#up'); pg.wait_for_timeout(300); say(len(windows)==1,name+', then the user clicks Upload',f'{len(windows)} window opens as normal'); pg.close()
    finally: b.close()
print('PASS' if not bad else f'FAIL: {bad}'); sys.exit(bool(bad))
