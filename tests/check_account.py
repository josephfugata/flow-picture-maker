"""Which Google account a run may use: the start question, enough credits or not, and moving only to an approved backup. In a throwaway copy.
Run: uv run --no-project --with playwright --with pillow python tests/check_account.py"""
import json,os,pathlib,shutil,subprocess,sys,tempfile
H=pathlib.Path(__file__).resolve().parent.parent; bad=0
def say(good,name,got=''): global bad; bad+=not good; print('ok  ' if good else 'BAD ',name,'->',' '.join(str(got).split())[:150])
with tempfile.TemporaryDirectory() as d:
    d=pathlib.Path(d)
    for f in ('flow.py','learn.py','flow-page.json'): shutil.copy(H/f,d)
    def acc(*a): r=subprocess.run(['uv','run','-q','--script',str(d/'flow.py'),'account',*map(str,a)],capture_output=True,text=True,env=os.environ|{'FLOW_LEDGER':os.devnull}); return r.returncode,r.stdout+r.stderr
    c,o=acc('a@example.com'); say(c==0 and 'FIRST ACCOUNT' in o and 'ASK THE USER' in o,'first time: ask',o)
    c,o=acc('b@example.com','--switch'); say(c and 'NOT APPROVED' in o,'no run yet: no switch',o)
    c,o=acc('b@example.com','--backup','--credits',5); say(c and 'main account first' in o,'a backup needs a main account',o)
    c,o=acc('a@example.com','--credits',31,'--need',54,'--resets','Jan 3'); say('NOT ENOUGH CREDITS: 31' in o and '23 short' in o and 'reset Jan 3' in o and 'offer to switch' in o,'too few for the whole job: says so at the start',o)
    c,o=acc('a@example.com','--use','--credits',31,'--need',54); say(c==0 and 'go on' in o and 'NOT ENOUGH' in o,'chosen anyway, still short',o)
    c,o=acc('b@example.com','--backup'); say(c and 'Read its credits first' in o,'a backup that was not opened is refused',o)
    c,o=acc('b@example.com','--backup','--credits',20); say('NOT ENOUGH CREDITS: 51' in o and '3 short' in o,'the two are added up',o)
    c,o=acc('B@example.com ','--backup','--credits',1000); say('BACKUP APPROVED' in o and 'ENOUGH CREDITS: 1031' in o and 'NOT' not in o,'enough with the backup, and the same one is not counted twice',o)
    c,o=acc('b@example.com','--switch','--credits',1000,'--need',9); say(c==0 and 'APPROVED for this run' in o,'credits ran out: moves to the backup',o)
    c,o=acc('b@example.com','--switch','--credits',4,'--need',9); say(c and 'only 4 credits' in o,'an empty backup is no way on',o)
    c,o=acc('bb@example.com','--switch'); say(c and 'NOT APPROVED' in o and 'if they are away' in o,'one letter off is another account',o)
    c,o=acc('a@example.com'); say('SAME ACCOUNT' in o and 'ASK THE USER' in o,'the next run asks again',o)
    say('@' not in (d/'run.json').read_text()+(d/'account.txt').read_text(),'no address is stored',(d/'run.json').read_text())
    run=json.loads((d/'run.json').read_text()); run['at']-=25*3600; (d/'run.json').write_text(json.dumps(run)); c,o=acc('b@example.com','--switch'); say(c and 'NOT APPROVED' in o,'an approval ends after a day',o)
    acc('b@example.com','--use','--credits',9); acc('a@example.com','--use','--credits',9); c,o=acc('b@example.com','--switch'); say(c and 'NOT APPROVED' in o,'a new run forgets the old backups',o)
print('PASS' if not bad else f'FAIL: {bad}'); sys.exit(bool(bad))
