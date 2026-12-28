#!/usr/bin/env python3
"""How the skill improves itself: it notes trouble during a run, tests and saves a patch, and keeps the session open until that is done.
Used by flow.py (mistake, done) and by the Stop hook at the top of SKILL.md (python3 learn.py hook). Standard library only."""
import concurrent.futures,datetime,json,os,pathlib,re,subprocess,sys

HERE=pathlib.Path(__file__).resolve().parent; RUNS=HERE/'.run'; LOG=HERE/'MISTAKES.md'; SKILL=HERE/'SKILL.md'
PATCHABLE=re.compile(r'(SKILL\.md|README\.md|MISTAKES\.md|flow\.py|flow-page\.json|flow-upload\.js|tests/[\w-]+\.py|example/[\w./-]+)$')
SKILL_MAX=17000 # characters; a skill that only grows gets skipped
PRIVATE=((r'(/Users/|/home/|[A-Za-z]:\\|~/(?!\.claude/skills))','a folder on this computer'),(r'[\w.+-]+@[\w-]+\.\w+','an email address'))
SESSION=re.sub(r'[^\w-]','',os.environ.get('CLAUDE_CODE_SESSION_ID',''))

def git(*a): return subprocess.run(['git','-C',str(HERE),*a],capture_output=True,text=True,encoding='utf-8')
def on(): return git('config','--local','flowpicturemaker.autocommit').stdout.strip()=='true'

# --- the run: one small file per session, gone once the run is reviewed
def path(session): return RUNS/f'{session}.json'
def read(session):
    try: return json.loads(path(session).read_text(encoding='utf-8'))
    except (OSError,ValueError): return None
def write(session,run): RUNS.mkdir(exist_ok=True); path(session).write_text(json.dumps(run),encoding='utf-8')
def begin(*trouble):
    """Called by every flow.py step that touches a real run. Trouble noted here must be answered before the session can finish."""
    if not SESSION: return
    run=read(SESSION) or dict(trouble=[],recorded=0,asked=0); run['trouble']+=[t for t in trouble if t and t not in run['trouble']]; write(SESSION,run)

def done(known):
    run=read(SESSION) if SESSION else None
    if run and run['trouble'] and not run['recorded'] and not known:
        sys.exit('NOT DONE. This run had trouble:\n'+'\n'.join('  - '+t for t in run['trouble'])+'\nFix the skill and record it (`flow.py mistake ... --patched`), or, when the steps already cover it, `flow.py done --known "which step covered it"`.')
    if run: path(SESSION).unlink(missing_ok=True)
    print('run reviewed'+(f': {known}' if known else '')+'. Tell the user what went wrong and what you improved, or that nothing did.')

def hook():
    """Stop hook. Holds the session at most three times, never while background work is running."""
    try: asked=json.load(sys.stdin)
    except ValueError: return
    session=re.sub(r'[^\w-]','',str(asked.get('session_id',''))); run=read(session) if session else None
    if not run or asked.get('background_tasks') or run['asked']>=3: return
    run['asked']+=1; write(session,run)
    seen='\nNoted by itself: '+' | '.join(run['trouble']) if run['trouble'] else ''
    print(json.dumps(dict(decision='block',reason='The flow-picture-maker run is not reviewed yet. Do step 7 of its SKILL.md now: '+('patch the skill for each new mistake and save it with `flow.py mistake "what" "fix" --patched`' if on() else 'record each new mistake with `flow.py mistake "what" "fix"`')+', then `flow.py done`. If the run is only paused for the user, `flow.py done --known "paused"` is enough.'+seen)))

# --- the patch
def limits(text): m=re.search(r'^## Limits you keep\n.*?(?=^## )',text,re.S|re.M); return m[0] if m else None
def front(text): return text.split('\n---\n',1)[0]
def refuse(why): sys.exit('PATCH NOT SAVED: '+why)

def check_patch():
    changed=[l[3:].strip('"') for l in git('status','--porcelain','-uall').stdout.splitlines()]
    if not [c for c in changed if c!='MISTAKES.md']: refuse('no file was changed. Correct the step or the tool first, or leave out --patched.')
    if other:=[c for c in changed if not PATCHABLE.match(c)]: refuse(f"{', '.join(other)} may not be changed by the skill itself. Undo it, or ask the user and commit it by hand.")
    now=SKILL.read_text(encoding='utf-8'); was=git('show','HEAD:SKILL.md').stdout
    if limits(now) is None or limits(now)!=limits(was): refuse('"Limits you keep" was changed. Those are the user\'s safety rules: put them back.')
    if front(now)!=front(was): refuse('the top of SKILL.md (name, description, hook) was changed: put it back.')
    if len(now)>SKILL_MAX: refuse(f'SKILL.md is {len(now)} characters, over {SKILL_MAX}. Shorten or merge an older step first.')
    git('add','-AN'); added='\n'.join(l[1:] for l in git('diff','HEAD','--','.',':!tests/check_learn.py').stdout.splitlines() if l.startswith('+') and not l.startswith('+++'))
    for pattern,name in PRIVATE:
        if re.search(pattern,added): refuse(f'the change holds {name}, and this repo is public.')
    tests=sorted((HERE/'tests').glob('check_*.py'))
    def one(t):
        try: r=subprocess.run(['uv','run','--no-project','--with','playwright','--with','pillow','python',str(t)],capture_output=True,text=True,timeout=300,env={k:v for k,v in os.environ.items() if k!='CLAUDE_CODE_SESSION_ID'}); return t.name,r.returncode==0,(r.stdout+r.stderr)[-600:]
        except (OSError,subprocess.TimeoutExpired) as e: return t.name,False,str(e)
    with concurrent.futures.ThreadPoolExecutor(3) as pool: results=list(pool.map(one,tests))
    if bad:=[f'{n}:\n{o}' for n,good,o in results if not good]: refuse('a test fails. Repair the patch, or undo it if two tries fail.\n'+'\n'.join(bad))
    print(f'tests pass ({len(results)})')

def record(what,fix,patched):
    """One row in MISTAKES.md. A mistake that comes back is marked on its own row, because its first fix was not enough."""
    text=LOG.read_text(encoding='utf-8'); today=f'{datetime.date.today():%Y-%m-%d}'; state='Fixed' if patched else 'Open'; rows=text.rstrip().split('\n')
    for n,row in enumerate(rows):
        cells=row.split(' | ')
        if len(cells)==4 and cells[1]==what: rows[n]=f'{cells[0]}, again {today} | {what} | {fix} | {state} |'; print('this mistake CAME BACK: its old fix was not enough'); break
    else: rows.append(f'| {today} | {what} | {fix} | {state} |')
    LOG.write_text('\n'.join(rows)+'\n',encoding='utf-8'); print('recorded as',state)

def mistake(what,fix,patched):
    what,fix=(' '.join(x.split()).replace('|','/') for x in (what,fix))
    if not what or not fix: sys.exit('say what went wrong and what solved it ("not solved yet" is fine)')
    for pattern,name in (*PRIVATE,(r'https?://','a link')):
        if re.search(pattern,what+' '+fix): sys.exit(f'NOT SAVED: this holds {name}. The file is public: write it without names, clients, projects, folders or links.')
    save=on()
    if patched and not save: refuse('self-patching is off in this copy. The owner turns it on with: git config --local flowpicturemaker.autocommit true')
    if patched: check_patch()
    record(what,fix,patched)
    if save:
        if patched: git('add','-A')
        r=git('commit','-q','-m',('Improved: ' if patched else 'Mistake: ')+what[:60],*(() if patched else ('--only','--','MISTAKES.md')))
        if r.returncode: sys.exit('NOT COMMITTED: '+(r.stderr or r.stdout).strip())
        print('committed, not pushed')
    else: print('not committed: auto-commit is off in this copy')
    if SESSION and (run:=read(SESSION)): run['recorded']+=1; write(SESSION,run)

if __name__=='__main__' and sys.argv[1:]==['hook']: hook()
