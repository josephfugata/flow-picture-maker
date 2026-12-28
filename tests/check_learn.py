"""Self-improvement in a throwaway copy of the repo: what is noted, what may be patched, and when the session is held.
Run: uv run --no-project --with playwright --with pillow python tests/check_learn.py"""
import json,os,pathlib,shutil,subprocess,sys,tempfile
H=pathlib.Path(__file__).resolve().parent.parent; bad=0
def say(good,name,got=''): global bad; bad+=not good; print('ok  ' if good else 'BAD ',name,'->',' '.join(str(got).split())[:130])
with tempfile.TemporaryDirectory() as d:
    d=pathlib.Path(d)/'skill'; d.mkdir(); (d/'tests').mkdir(); env={**os.environ,'CLAUDE_CODE_SESSION_ID':'s1'}
    for f in ('flow.py','learn.py','flow-page.json','flow-check.js','flow-upload.js','MISTAKES.md','SKILL.md','README.md','.gitignore'): shutil.copy(H/f,d)
    (d/'tests/check_ok.py').write_text("import pathlib,sys\nsys.exit('BROKEN' in (pathlib.Path(__file__).parent.parent/'flow-page.json').read_text())\n")
    git=lambda *a:subprocess.run(['git','-C',str(d),*a],capture_output=True,text=True).stdout.strip(); count=lambda:int(git('rev-list','--count','HEAD'))
    def flow(*a): r=subprocess.run(['uv','run','-q','--script',str(d/'flow.py'),*a],capture_output=True,text=True,env=env); return r.returncode,r.stdout+r.stderr
    def hook(session='s1',**k): return subprocess.run([sys.executable,str(d/'learn.py'),'hook'],input=json.dumps(dict(session_id=session,**k)),capture_output=True,text=True).stdout
    S=d/'SKILL.md'; log=lambda:(d/'MISTAKES.md').read_text(); undo=lambda:(git('reset','-q'),git('checkout','-q','.'),git('clean','-fdq'))
    for a in (('init','-q'),('config','user.name','t'),('config','user.email','t@example.com'),('config','commit.gpgsign','false'),('add','-A'),('commit','-qm','start')): git(*a)
    # auto-commit off: record only
    c,o=flow('mistake','first thing','fixed so'); say(c==0 and 'auto-commit is off' in o and count()==1 and '| first thing | fixed so | Open |' in log(),'off by default: recorded, not committed',o)
    c,o=flow('mistake','x','y','--patched'); say(c and 'self-patching is off' in o,'off by default: no patching',o); undo(); git('config','--local','flowpicturemaker.autocommit','true')
    # the hook and the run
    say(hook()=='','no run: the session may finish'); flow('tools'); got=hook(); say(json.loads(got)['decision']=='block' and '--patched' in got,'a run not reviewed: held',got)
    say(hook('other')=='','another session is not held'); say(hook(background_tasks=[{'id':1}])=='','not held while background work runs'); hook(); hook(); say(hook()=='','held three times at most')
    c,o=flow('done'); say(c==0 and hook()=='','a clean run is closed',o)
    (d/'film/flow').mkdir(parents=True); (d/'film/flow/orders.json').write_text(json.dumps(dict(orders=[dict(id='01-a',prompt='p')]))); flow('plan',str(d/'film'),'--redo','01-a'); (d/'got.txt').write_text('cut'); flow('file',str(d/'film'),'01-a=aaaaaaaa','--from',str(d/'got.txt'))
    (d/'got.txt').write_text('\\nFLOWEND 0 LEFT  BAD \\nFLOWLOG the page was reloaded during the run, attached 0 pictures instead of 1"'); flow('file',str(d/'film'),'01-a=aaaaaaaa','--from',str(d/'got.txt'))
    c,o=flow('done'); say(c and all(x in o for x in ('made again: 01-a','cut short','page was reloaded','attached 0 pictures instead of 1','not found when filing')),'trouble noted by itself must be answered',o); say('page was reloaded' in hook(),'the hook names it')
    c,o=flow('done','--known','step 4'); say(c==0 and hook()=='','or explained',o); shutil.rmtree(d/'film'); (d/'got.txt').unlink()
    # patches
    n=count(); c,o=flow('mistake','a','b','--patched'); say(c and 'no file was changed' in o,'a patch needs a change',o)
    def tried(name,change,want):
        change(); c,o=flow('mistake','thing '+name,'b','--patched'); say(c and want in o and count()==n and 'thing '+name not in log(),'refused: '+name,o); undo()
    text=S.read_text()
    tried('safety limit removed',lambda:S.write_text(text.replace('never buy credits','buy credits if needed')),'safety rules'); tried('hook removed',lambda:S.write_text(text.replace('Stop:','Never:')),'the top of SKILL.md')
    tried('failing test',lambda:(d/'flow-page.json').write_text('{"BROKEN":1,'+(H/'flow-page.json').read_text().lstrip()[1:]),'a test fails')
    tried('page check loosened',lambda:(d/'flow-check.js').write_text('x'),'may not be changed'); tried('stray file',lambda:(d/'notes.txt').write_text('x'),'may not be changed'); tried('too long',lambda:S.write_text(text+'x'*17000),'Shorten')
    tried('private folder',lambda:S.write_text(text+'\nsee /Users/bob/film'),'a folder on this computer'); tried('private mail in a new file',lambda:((d/'example').mkdir(),(d/'example/a.md').write_text('bob@example.com')),'an email address')
    flow('tools'); S.write_text(text.replace('wait 1 second','wait 2 seconds',1)); c,o=flow('mistake','slow menu','wait longer','--patched')
    say(c==0 and count()==n+1 and set(git('show','--name-only','--format=','HEAD').split())=={'MISTAKES.md','SKILL.md'} and '| slow menu | wait longer | Fixed |' in log(),'a good patch: tested, committed with its row',o)
    c,o=flow('done'); say(c==0 and hook()=='','then the run closes',o)
    c,o=flow('mistake','slow menu','not solved yet'); say(c==0 and 'CAME BACK' in o and log().count('| slow menu |')==1 and ', again ' in log() and '| not solved yet | Open |' in log(),'a mistake that comes back reopens its row',o)
    before=log()
    for x in ('see /Users/bob/film','see ~/film','mail bob@example.com','at https://example.com/x'): c,o=flow('mistake',x,'y'); say(c and 'NOT SAVED' in o and log()==before,'private detail refused: '+x,o)
print('PASS' if not bad else f'FAIL: {bad}'); sys.exit(bool(bad))
