"""Learning, off until the user switches it on: mistakes caught during picture runs pile up in ledger.jsonl on this computer.
Later, when the user asks, APPLY.md turns them into a tested patch of this copy. Nothing here uses the network. Used by flow.py; standard library only."""
import concurrent.futures,datetime,json,os,pathlib,re,subprocess,sys

HERE=pathlib.Path(__file__).resolve().parent; LEDGER=pathlib.Path(os.environ.get('FLOW_LEDGER') or HERE/'ledger.jsonl'); LOG=HERE/'MISTAKES.md'; SKILL=HERE/'SKILL.md'
PATCHABLE=re.compile(r'(SKILL\.md|ANIMATE\.md|README\.md|MISTAKES\.md|flow\.py|flow-page\.json|flow-upload\.js|tests/(?!check_safe)[\w-]+\.py|example/[\w./-]+)$')
SWITCH=HERE/'learning.txt' # "on" or "off"; missing means the user was never told about it, and counts as off
SKILL_MAX=17000 # characters; a skill that only grows gets skipped
PRIVATE=((r'(/Users/|/home/|[A-Za-z]:\\|~/(?!\.claude/skills))','a folder on this computer'),(r'[\w.+-]+@[\w-]+\.\w+','an email address'))
clean=lambda x:' '.join(str(x).split())

def state(): return SWITCH.read_text(encoding='utf-8').strip() if SWITCH.exists() else ''
def on(): return state()=='on'
def switch(to):
    if to: SWITCH.write_text(to+'\n',encoding='utf-8')
    print('learning is '+(state() or 'off (the user was never told)')+(f': trouble is noted in {LEDGER}, on this computer only' if on() else ': nothing is noted'))

def add(**line):
    """One line added to the end of the ledger, when learning is on. It must never stop a run, so a ledger that cannot be written is skipped."""
    if not on(): return
    try:
        with open(LEDGER,'a',encoding='utf-8') as f: f.write(json.dumps(line,ensure_ascii=False)+'\n')
    except OSError: pass

def caught(what,detail='',**more):
    """detail stays on this computer (sizes, order names). more: fix, why, tries."""
    add(when=datetime.datetime.now().astimezone().isoformat(timespec='minutes'),what=clean(what),detail=clean(detail),**{k:clean(v) if isinstance(v,str) else v for k,v in more.items() if v})

def lines():
    for line in LEDGER.read_text(encoding='utf-8').splitlines() if LEDGER.exists() else []:
        try: e=json.loads(line)
        except ValueError: continue
        if isinstance(e,dict): yield e

def waiting():
    """What is not applied yet: {what: [entries]}, most frequent first. An applied mistake that is caught again counts as back."""
    found={}; applied=set()
    for e in lines():
        if 'applied' in e:
            for w in e['applied']: found.pop(w,None); applied.add(w)
        elif e.get('what'): found.setdefault(e['what'],[]).append({**e,'back':e['what'] in applied})
    return dict(sorted(found.items(),key=lambda x:-len(x[1])))

def show():
    found=waiting()
    if not on(): print('learning is off, so nothing new is noted. The user can switch it on: flow.py learning on')
    if not found: print('the ledger is empty: nothing to apply'); return
    for n,(what,all_) in enumerate(found.items(),1):
        print(f"{n}. {what} | {len(all_)}x, last {all_[-1]['when'][:10]}"+(' | CAME BACK after a fix' if all_[-1]['back'] else ''))
        for key,name in (('why','why: '),('fix','solved by: '),('detail','')):
            for d in list(dict.fromkeys(e[key] for e in all_ if e.get(key)))[-3:]: print('     '+name+str(d))
        if tries:=max(e.get('tries',0) for e in all_): print(f'     failed tries: {tries}')
    print(f'\n{len(found)} waiting. To turn them into improvements, follow APPLY.md.')

def unexplained(hours=12):
    """What the tool noted by itself in this run and nobody explained yet."""
    if not on(): return []
    since=(datetime.datetime.now().astimezone()-datetime.timedelta(hours=hours)).isoformat()
    return [w for w,all_ in waiting().items() if all_[-1]['when']>since and not any(e.get('fix') for e in all_)]

def known(words):
    """Fixes that already worked, best match first and the newest of equals, so a failed step is not solved twice."""
    want={w[:5] for w in re.findall(r'[a-z]{3,}',words.lower())}-{'the','was','not','and','did','pictu'}; rows=[]
    for row in LOG.read_text(encoding='utf-8').splitlines():
        c=row.strip('| ').split(' | ')
        if len(c)==4 and c[0][:2]=='20': rows.append((c[1],c[2]))
    rows+=[(w,(e.get('why','')+' -> ' if e.get('why') else '')+e['fix']) for w,all_ in waiting().items() for e in all_[-1:] if e.get('fix')]
    score=lambda r:len(want&{w[:5] for w in re.findall(r'[a-z]{3,}',' '.join(r).lower())}); best=[r for r in sorted(rows[::-1],key=score,reverse=True) if score(r)>=min(2,len(want) or 1)][:3]
    for w,f in best: print(f'- {w}\n    solved by: {f}')
    if not best: print('nothing known. Look at the page before trying again, and note what solves it.')

# --- applying, only when the user asks
def git(*a): return subprocess.run(['git','-C',str(HERE),*a],capture_output=True,text=True,encoding='utf-8')
def limits(text): m=re.search(r'^## Limits you keep\n.*?(?=^## )',text,re.S|re.M); return m[0] if m else None
def front(text): return text.split('\n---\n',1)[0]
def refuse(why): sys.exit('NOT APPLIED: '+why)

def check_patch():
    if git('rev-parse','HEAD').returncode: refuse('this copy was not made with git clone, so a change cannot be checked or undone.')
    changed=[l[3:].strip('"') for l in git('status','--porcelain','-uall').stdout.splitlines()]
    if not [c for c in changed if c!='MISTAKES.md']: refuse('no file was changed. Correct the step or the tool first.')
    if other:=[c for c in changed if not PATCHABLE.match(c)]: refuse(f"{', '.join(other)} may not be changed this way. Undo it, or ask the user and commit it by hand.")
    now=SKILL.read_text(encoding='utf-8'); was=git('show','HEAD:SKILL.md').stdout
    if limits(now) is None or limits(now)!=limits(was): refuse('"Limits you keep" was changed. Those are the user\'s safety rules: put them back.')
    if front(now)!=front(was): refuse('the top of SKILL.md (name and description) was changed: put it back.')
    if len(now)>SKILL_MAX: refuse(f'SKILL.md is {len(now)} characters, over {SKILL_MAX}. Shorten or merge an older step first.')
    git('add','-AN'); added='\n'.join(l[1:] for l in git('diff','HEAD','--','.',':!tests/check_learn.py').stdout.splitlines() if l.startswith('+') and not l.startswith('+++'))
    for pattern,name in PRIVATE:
        if re.search(pattern,added): refuse(f'the change holds {name}, and this repo is public.')
    def one(t):
        try: r=subprocess.run(['uv','run','--no-project','--with','playwright','--with','pillow','python',str(t)],capture_output=True,text=True,timeout=300); return t.name,r.returncode==0,(r.stdout+r.stderr)[-600:]
        except (OSError,subprocess.TimeoutExpired) as e: return t.name,False,str(e)
    with concurrent.futures.ThreadPoolExecutor(3) as pool: results=list(pool.map(one,sorted((HERE/'tests').glob('check_*.py'))))
    if bad:=[f'{n}:\n{o}' for n,good,o in results if not good]: refuse('a test fails. Repair the patch, or undo it after two failed tries.\n'+'\n'.join(bad))
    print(f'tests pass ({len(results)})')

def need(): on() or sys.exit('learning is off. The user can switch it on: flow.py learning on')

def apply(what,fix,covers):
    """Checks the change already made to the skill, writes its row in MISTAKES.md, closes the ledger entries it covers, and commits."""
    need(); what,fix=(clean(x).replace('|','/') for x in (what,fix)); found=list(waiting())
    if not what or not fix: sys.exit('say what went wrong and what solves it')
    for pattern,name in (*PRIVATE,(r'https?://','a link')):
        if re.search(pattern,what+' '+fix): refuse(f'the words hold {name}. MISTAKES.md is public: leave out names, clients, projects, folders and links.')
    if [n for n in covers if not 1<=n<=len(found)]: refuse(f'the ledger has {len(found)} waiting. Run `flow.py ledger` for the numbers.')
    check_patch(); text=LOG.read_text(encoding='utf-8'); today=f'{datetime.date.today():%Y-%m-%d}'; rows=text.rstrip().split('\n')
    for n,row in enumerate(rows):
        cells=row.split(' | ')
        if len(cells)==4 and cells[1]==what: rows[n]=f'{cells[0]}, again {today} | {what} | {fix} | Fixed |'; break
    else: rows.append(f'| {today} | {what} | {fix} | Fixed |')
    LOG.write_text('\n'.join(rows)+'\n',encoding='utf-8'); git('add','-A'); r=git('commit','-q','-m','Improved: '+what[:60])
    if r.returncode: sys.exit('NOT COMMITTED: '+(r.stderr or r.stdout).strip())
    close([found[n-1] for n in covers]); print('applied and committed, not pushed')

def close(names):
    if names:
        with open(LEDGER,'a',encoding='utf-8') as f: f.write(json.dumps(dict(applied=names),ensure_ascii=False)+'\n')

def drop(numbers):
    need(); found=list(waiting())
    if [n for n in numbers if not 1<=n<=len(found)]: sys.exit(f'the ledger has {len(found)} waiting')
    close([found[n-1] for n in numbers]); print('closed without a change:',', '.join(found[n-1] for n in numbers))
