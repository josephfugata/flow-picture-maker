"""What SECURITY.md promises: no network code, no reading of sign-ins, no push, nothing noted without a yes.
Run: uv run --no-project --with playwright --with pillow python tests/check_safe.py"""
import ast,pathlib,re,subprocess,sys
H=pathlib.Path(__file__).resolve().parent.parent; bad=0
def say(good,name,got=''): global bad; bad+=not good; print('ok  ' if good else 'BAD ',name,'->',' '.join(str(got).split())[:130])
ALLOWED={'argparse','base64','concurrent','datetime','hashlib','io','json','os','pathlib','re','subprocess','sys','time','PIL','learn'}
PROGRAMS={'git','uv'}; GIT={'rev-parse','status','show','add','diff','commit'}
say({f.name for f in H.glob('*.py')}=={'flow.py','learn.py'} and {f.name for f in H.glob('*.js')}=={'flow-check.js','flow-upload.js'},'no other code files')
for f in (H/'flow.py',H/'learn.py'):
    t=ast.parse(f.read_text(encoding='utf-8')); used=set(); runs=set(); verbs=set(); calls=set()
    for n in ast.walk(t):
        if isinstance(n,ast.Import): used|={a.name.split('.')[0] for a in n.names}
        if isinstance(n,ast.ImportFrom): used.add((n.module or '').split('.')[0])
        if isinstance(n,ast.Call):
            name=ast.unparse(n.func); calls.add(name)
            if name.startswith('subprocess.'): runs.add(n.args[0].elts[0].value if n.args and isinstance(n.args[0],ast.List) and isinstance(n.args[0].elts[0],ast.Constant) else ast.unparse(n)[:60])
            if name=='git': verbs.add(n.args[0].value if isinstance(n.args[0],ast.Constant) else ast.unparse(n))
    say(used<=ALLOWED,f'{f.name}: only known modules, none for the network',used-ALLOWED or ', '.join(sorted(used)))
    say(runs<=PROGRAMS,f'{f.name}: starts only git and uv',runs or 'nothing'); say(verbs<=GIT,f'{f.name}: no git command that sends or fetches',verbs or 'nothing')
    risky={c for c in calls if c in ('eval','exec','compile','__import__','os.system','os.popen','os.remove','os.unlink','shutil.rmtree') or c.endswith(('.unlink','.rmdir','.rmtree'))}; say(not risky,f'{f.name}: runs no made-up code and deletes nothing',risky or 'none')
js={f.name:f.read_text(encoding='utf-8') for f in H.glob('*.js')}
js['page scripts']=subprocess.run(['uv','run','-q','--script',str(H/'flow.py'),'tools'],capture_output=True,text=True,check=True).stdout
for name,s in js.items():
    found=re.findall(r'document\.cookie|localStorage|indexedDB|cookieStore|XMLHttpRequest|WebSocket|EventSource|sendBeacon|\beval\(|new Function|\bimport\(|\.src ?=[^=]|clipboard|type=.password',s); say(not found,f'{name}: no cookies, stores, sockets, clipboard or made-up code',found or 'none')
    to=re.findall(r'\bfetch\(([\w.]+)',s); say(set(to)<={'pic.src.replace','i.src.replace','v.currentSrc'},f'{name}: fetches only pictures and the open video on the page',to or 'nothing'); say(not re.search(r'https?://',s),f'{name}: names no address')
say({'learning.txt','ledger.jsonl','account.txt','run.json'}<=set((H/'.gitignore').read_text().split()),'the notes are kept out of git')
tracked=subprocess.run(['git','-C',str(H),'ls-files'],capture_output=True,text=True).stdout.split(); say(not {'learning.txt','ledger.jsonl','account.txt','run.json'}&set(tracked),'and learning is not switched on for anyone by default')
odd=[(f.name,hex(ord(c))) for f in H.rglob('*') if f.is_file() and '.git' not in f.relative_to(H).parts and f.suffix in ('.md','.py','.js','.json') for c in f.read_text(encoding='utf-8') if 0x200b<=ord(c)<=0x200f or 0x202a<=ord(c)<=0x202e or 0x2060<=ord(c)<=0x2064 or 0xe0000<=ord(c)<=0xe007f]; say(not odd,'no hidden characters in any text',odd or 'none')
print('PASS' if not bad else f'FAIL: {bad}'); sys.exit(bool(bad))
