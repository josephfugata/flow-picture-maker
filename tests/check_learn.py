"""The ledger and the later apply step, in a throwaway copy of the repo.
Run: uv run --no-project --with playwright --with pillow python tests/check_learn.py"""
import base64,io,json,os,pathlib,shutil,subprocess,sys,tempfile
from PIL import Image
H=pathlib.Path(__file__).resolve().parent.parent; bad=0
def say(good,name,got=''): global bad; bad+=not good; print('ok  ' if good else 'BAD ',name,'->',' '.join(str(got).split())[:130])
def room(): # a dark room: nearly black edges that fade into the picture
    im=Image.new('L',(1376,768)); im.putdata([min(200,max(0,min(x,1375-x,y,767-y)-60)) for y in range(768) for x in range(1376)]); b=io.BytesIO(); im.convert('RGB').save(b,'JPEG'); return 'data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode()
def pic(w,h,bar=0,colour='red'): im=Image.new('RGB',(w,h),'black'); im.paste(Image.new('RGB',(w,h-2*bar),colour),(0,bar)); b=io.BytesIO(); im.save(b,'JPEG'); return 'data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode()
with tempfile.TemporaryDirectory() as d:
    d=pathlib.Path(d)/'skill'; d.mkdir(); (d/'tests').mkdir(); film=d.parent/'film'; (film/'flow').mkdir(parents=True); env={k:v for k,v in os.environ.items() if k!='FLOW_LEDGER'}
    for f in ('flow.py','learn.py','flow-page.json','flow-check.js','flow-upload.js','MISTAKES.md','SKILL.md','README.md','.gitignore'): shutil.copy(H/f,d)
    (d/'tests/check_ok.py').write_text("import pathlib,sys\nsys.exit('BROKEN' in (pathlib.Path(__file__).parent.parent/'flow-page.json').read_text())\n")
    git=lambda *a:subprocess.run(['git','-C',str(d),*a],capture_output=True,text=True).stdout.strip(); count=lambda:int(git('rev-list','--count','HEAD'))
    def flow(*a): r=subprocess.run(['uv','run','-q','--script',str(d/'flow.py'),*map(str,a)],capture_output=True,text=True,env=env); return r.returncode,r.stdout+r.stderr
    S=d/'SKILL.md'; log=lambda:(d/'MISTAKES.md').read_text(); undo=lambda:(git('reset','-q'),git('checkout','-q','.'),git('clean','-fdq'))
    for a in (('init','-q'),('config','user.name','t'),('config','user.email','t@example.com'),('config','commit.gpgsign','false'),('add','-A'),('commit','-qm','start')): git(*a)
    c,o=flow('caught','x'); c,o=flow('learning'); say('never told' in o and not (d/'ledger.jsonl').exists(),'off until the user says yes: nothing is written',o)
    flow('learning','off'); flow('caught','x'); say(not (d/'ledger.jsonl').exists(),'off means off'); c,o=flow('learning','on'); say('on this computer only' in o,'switched on',o)
    # a run: everything lands in the ledger, nothing is committed or asked
    c,o=flow('ledger'); say(c==0 and 'empty' in o,'starts empty',o)
    c,o=flow('caught','a lost click','clicked again | in /Users/bob/film'); say(c==0 and o=='','a note is silent',o); flow('mistake','a lost click','second time') # the old name still works
    (film/'flow/orders.json').write_text(json.dumps(dict(size='16:9',orders=[dict(id='01-a',prompt='p'),dict(id='02-b',prompt='p')])))
    got=film/'got.txt'; end='\\nFLOWEND {} LEFT  BAD '
    got.write_text(f'FLOWPIC aaaaaaaa {pic(1376,768,12)}\\nFLOWPIC bbbbbbbb {pic(1376,768,0,"#050505")}'+end.format(2)+'\\nFLOWLOG the page was reloaded during the run, a reference did not attach after two tries"')
    c,o=flow('file',film,'01-a=aaaaaaaa','02-b=bbbbbbbb','--from',got); say(c==0 and 'LOOK 01-a: black bars at the edges (12 px top, 12 px bottom)' in o and 'LOOK 02-b' not in o,'black bars seen, a dark picture is not',o)
    got.write_text(f'FLOWPIC aaaaaaaa {room()}'+end.format(1)); c,o=flow('file',film,'01-a=aaaaaaaa','--from',got); say(c==0 and 'LOOK' not in o,'a dark room is not a bar',o)
    a,b_=pic(1376,768),pic(1376,768,0,'blue'); two=film/'two.txt'; got.write_text(f'FLOWPIC aaaaaaaa {a}'+end.format(1)+f' FLOWPIC bbbbbbbb {b_}'+end.format(1)); c,o=flow('file',film,'01-a=aaaaaaaa','02-b=bbbbbbbb','--from',got); say(c==0 and o.count(' filed ')==2,'two answers in one file',o)
    got.write_text(f'FLOWPIC aaaaaaaa {a}'+end.format(1)); two.write_text(f'FLOWPIC bbbbbbbb {b_}'+end.format(1)); c,o=flow('file',film,'01-a=aaaaaaaa','02-b=bbbbbbbb','--from',got,two); say(c==0 and o.count(' filed ')==2,'two files',o)
    got.write_text(f'FLOWPIC aaaaaaaa {a}\\nFLOWEND 1 LEFT cccccccc BAD \\nFLOWABSENT bbbbbbbb'); c,o=flow('file',film,'01-a=cccccccc','02-b=bbbbbbbb','--from',got); say(c==1 and 'answer was full' in o and 'not in this Flow project' in o and 'not found' not in flow('ledger')[1],'says why a picture is missing, without a ledger line',o)
    got.write_text('hello'); c,o=flow('file',film,'01-a=aaaaaaaa','--from',got); say(c==1 and 'not an answer' in o,'a wrong file is named as such',o)
    got.write_text('FLOWPIC aaaaaaaa data:image/jpeg;base64,abcd'); flow('file',film,'01-a=aaaaaaaa','--from',got); got.write_text(f'FLOWPIC aaaaaaaa {pic(800,1376)}'+end.format(1)); flow('file',film,'01-a=aaaaaaaa','--from',got); flow('plan',film,'--redo','01-a')
    c,o=flow('ledger'); want=('1. a lost click | 2x','black bars at its edges','cut short','wrong shape','made again','page was reloaded','did not attach after two tries')
    say(all(w in o for w in want),'the ledger gathers and counts them',o); say(count()==1 and git('status','--porcelain')=='','git sees nothing during runs',git('status','--porcelain'))
    (d/'ledger.jsonl').chmod(0o444); c,o=flow('caught','x'); say(c==0,'a locked ledger does not stop a run',o); (d/'ledger.jsonl').chmod(0o644)
    c,o=flow('caught','the lamp button did nothing','pressed it by handle','--why','the panel covered it','--tries',3); c,o=flow('ledger'); say(all(w in o for w in ('why: the panel covered it','solved by: pressed it by handle','failed tries: 3')),'cause, fix and tries',o)
    c,o=flow('known','lamp button'); say('the panel covered it -> pressed it by handle' in o,'known: from this ledger',o); c,o=flow('known','references did not attach'); say(o.count('solved by')<=3 and "Flow's own picker" in o.split('\n- ')[0],'known: the newest fix first, three at most',o)
    c,o=flow('known','zebra quantum'); say('nothing known' in o,'known: says so when there is nothing',o)
    got.write_text(f'FLOWPIC aaaaaaaa {a}\\nFLOWPIC bbbbbbbb {a}'+end.format(2)); c,o=flow('file',film,'01-a=aaaaaaaa','02-b=bbbbbbbb','--from',got); say('EXPLAIN' in o and 'caught "a picture had to be made again"' in o and 'MENTION' not in o,'the end of a run asks for causes',o)
    (d/'learning.txt').unlink(); c,o=flow('file',film,'01-a=aaaaaaaa','--from',got); say('MENTION LEARNING' in o and 'EXPLAIN' not in o,'never told: mentioned',o); c,o=flow('file',film,'01-a=aaaaaaaa','--from',got); say('MENTION' not in o and 'EXPLAIN' not in o,'mentioned only once, and still off',o); c,o=flow('apply','a','b'); say(c and 'learning is off' in o,'off: the skill does not change itself',o); flow('learning','on')
    for a,want in ((('Bob@example.com',),'FIRST'),(('bob@example.com ',),'SAME'),(('eve@example.com',),'DIFFERENT'),(('bob@example.com',),'SAME'),(('eve@example.com','--use'),'NOW THE USUAL'),(('eve@example.com',),'SAME')): c,o=flow('account',*a); say(o.startswith(want),'account '+' '.join(a),o)
    for a in (('bob@example.com',),('eve@example.com',)): c,o=flow('account',*a); say('ASK THE USER' in o,'account: asks even when it is the same as last time')
    say('@' not in (d/'account.txt').read_text(),'the address is not stored')
    # applying
    n=count(); c,o=flow('apply','a','b'); say(c and 'no file was changed' in o,'applying needs a change',o); text=S.read_text()
    def tried(name,change,want):
        change(); c,o=flow('apply','thing','b','--covers',1); say(c and want in o and count()==n and '| thing |' not in log() and '1. a lost click' in flow('ledger')[1],'refused: '+name,o); undo()
    tried('safety limit removed',lambda:S.write_text(text.replace('never buy credits','buy credits if needed')),'safety rules'); tried('name changed',lambda:S.write_text(text.replace('name: flow','name: other',1)),'the top of SKILL.md')
    tried('failing test',lambda:(d/'flow-page.json').write_text('{"BROKEN":1,'+(H/'flow-page.json').read_text().lstrip()[1:]),'a test fails'); tried('page check loosened',lambda:(d/'flow-check.js').write_text('x'),'may not be changed')
    tried('stray file',lambda:(d/'notes.txt').write_text('x'),'may not be changed'); tried('too long',lambda:S.write_text(text+'x'*17000),'Shorten'); tried('private folder',lambda:S.write_text(text+'\nsee /Users/bob/film'),'a folder on this computer')
    tried('private mail in a new file',lambda:((d/'example').mkdir(),(d/'example/a.md').write_text('bob@example.com')),'an email address')
    for x in ('see ~/film','at https://example.com/x'): c,o=flow('apply',x,'y'); say(c and 'the words hold' in o,'private words refused: '+x,o)
    S.write_text(text.replace('wait 1 second','wait 2 seconds',1)); c,o=flow('apply','a lost click','wait longer','--covers',1); say(c==0 and count()==n+1 and set(git('show','--name-only','--format=','HEAD').split())=={'MISTAKES.md','SKILL.md'} and '| a lost click | wait longer | Fixed |' in log(),'a good change: tested and committed with its row',o)
    c,o=flow('ledger'); say('a lost click' not in o and 'cut short' in o,'only the covered one is closed',o); flow('caught','a lost click'); c,o=flow('ledger'); say('a lost click | 1x' in o and 'CAME BACK' in o,'caught again: marked as back',o)
    S.write_text(S.read_text().replace('wait 2 seconds','wait 3 seconds',1)); k=[l.split('.')[0] for l in o.splitlines() if 'a lost click' in l][0]; c,o=flow('apply','a lost click','wait for the button','--covers',k); say(c==0 and log().count('| a lost click |')==1 and ', again ' in log(),'its row is updated, not doubled',o)
    m=count(); c,o=flow('ledger','--drop',1); say(c==0 and count()==m,'one can be closed without a change',o)
print('PASS' if not bad else f'FAIL: {bad}'); sys.exit(bool(bad))
