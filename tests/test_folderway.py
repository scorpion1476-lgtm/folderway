"""Tests for Folderway. Run: python tests/test_folderway.py"""
import sys; sys.stdout.reconfigure(encoding='utf-8')
import shutil,hashlib,json,os,re,subprocess,tempfile
from pathlib import Path
K=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent.parent/'folderway'; S=K/'scripts/setup.py'; n=[0,0]; GIT=shutil.which('git')
def go(f,*a): r=subprocess.run([sys.executable,str(f),*map(str,a)],capture_output=True,encoding='utf-8'); return r.returncode,r.stdout+r.stderr
def run(*a): return go(S,*a)
def ok(name,c,extra=''): n[0 if c else 1]+=1; print(('PASS ' if c else 'FAIL ')+name,'' if c else extra)
def snap(p): return {f.relative_to(p).as_posix():hashlib.sha256(f.read_bytes()).hexdigest() for f in p.rglob('*') if f.is_file() and '.git' not in f.relative_to(p).parts}
def rd(p): return p.read_text(encoding='utf-8')
def wr(p,s): p.parent.mkdir(parents=True,exist_ok=True); p.write_text(s,encoding='utf-8')
def fill(root):
    for f in root.rglob('*.md'):
        s=rd(f)
        if '[Fill in:' in s: wr(f,re.sub(r'\[Fill in:[^\]]*\]','filled',s))
with tempfile.TemporaryDirectory() as t:
    t=Path(t).resolve(); a=t/'My Project é & co'
    c,o=run(a,'--dry-run','--stages','a,b'); ok('dry run makes nothing',c==0 and not a.exists(),o)
    c,o=run(a,'--name','My Project','--about','Plans ferry crews.'); s=snap(a); ok('core only: no kind folders',c==0 and len(s)==21 and not any((a/x).exists() for x in ('stages','areas','records','knowledge','teams','docs')),str(len(s)))
    ok('name and purpose filled',rd(a/'AGENTS.md').startswith('# My Project\n\nPlans ferry crews.')); c,o=run(a,'--name','Other'); ok('second run changes nothing',c==0 and snap(a)==s,o)
    c,o=go(a/'tools/check.py'); ok('check names open places',c==1 and 'AGENTS.md: 2 to fill in' in o,o); fill(a); c,o=go(a/'tools/check.py'); ok('core passes when filled',c==0 and 'All good' in o,o)
    f=t/'full'; c,o=run(f,'--name','Full','--about','x','--kind','records, knowledge,organisation,code,brand','--stages','Collect data, Draft,review','--areas','Writing room,Production'); ok('all kinds together',c==0,o)
    ok('nothing left as {{ }}',not any('{{' in rd(p) for p in f.rglob('*') if p.is_file() and p.suffix in ('.md','.json'))); ok('steps numbered',[x.name for x in sorted((f/'stages').iterdir())]==['01-collect-data','02-draft','03-review'])
    ok('a step reads the one before','`../01-collect-data/output/`' in rd(f/'stages/02-draft/CONTEXT.md')); ok('every kind is in the routing',all(x in rd(f/'CONTEXT.md') for x in ('`stages/`','areas/writing-room/','areas/production/','records/_index.md','knowledge/_index.md','teams/_index.md','docs/map/effects.md','`brand/`')))
    ok('entry files are short',max(len(rd(p).splitlines()) for p in [*f.rglob('C*.md'),f/'AGENTS.md'])<=80); fill(f); c,o=go(f/'tools/check.py'); ok('all kinds pass when filled',c==0,o)
    C=f/'tools/check.py'; c,o=go(C,'--status'); ok('status: open steps',o.count(' open')==3 and 'Records: none yet' in o,o)
    wr(f/'stages/01-collect-data/output/list.md','x'); c,o=go(C,'--status'); ok('status: has a result','has a result: list.md' in o,o); wr(f/'stages/01-collect-data/output/check.md','pass\n'); c,o=go(C,'--status'); ok('status: checked','checked: list.md' in o,o)
    wr(f/'stages/01-collect-data/output/check.md','fail: total is wrong\n'); c,o=go(C,'--status'); ok('status: stopped with reason','stopped, fail: total is wrong' in o,o)
    shutil.copytree(f/'templates/record',f/'records/acme-ltd'); c,o=go(C,'--index'); i=rd(f/'records/_index.md'); ok('list of records built','[Name of the record](acme-ltd/CONTEXT.md) |  | new |' in i,i); c,o=go(C); ok('a copied record passes',c==0,o)
    wr(f/'records/acme-ltd/CONTEXT.md',rd(f/'records/acme-ltd/CONTEXT.md').replace('status: new','status: maybe')); c,o=go(C); ok('unknown status found',c==1 and "status is 'maybe'" in o,o); wr(f/'records/acme-ltd/CONTEXT.md','---\nstatus: active\n---\n# Acme\n')
    for tpl,to in (('concept','knowledge/concepts/one.md'),('source','knowledge/sources/talk.md'),('claim','knowledge/claims/c.md'),('team','teams/sales/team.md'),('process','teams/sales/processes/offer.md'),('data','teams/sales/data/prices.md'),('thing','docs/map/things/order.md'),('action','docs/map/actions/pay.md')): wr(f/to,rd(f/f'templates/{tpl}.md'))
    go(C,'--index'); ok('all lists built','concepts/one.md' in rd(f/'knowledge/_index.md') and 'sources/talk.md' in rd(f/'knowledge/_index.md') and 'sales/processes/offer.md' in rd(f/'teams/_index.md') and 'things/order.md' in rd(f/'docs/map/_index.md')); c,o=go(C); ok('every template is valid',c==0,o)
    k=f/'knowledge/concepts/one.md'; wr(k,rd(k)+'\n[gone](two.md) [web](https://x.y) [here](#a)\n'); c,o=go(C); ok('dead link found, others not',c==1 and 'points to two.md' in o and '1 to do' in o,o); wr(k,'# ok\n')
    d=f/'stages/02-draft/CONTEXT.md'; q=rd(d); wr(d,q.replace('shared/rules.md','shared/gone.md')); c,o=go(C); ok('missing input found','gone.md, which is not there' in o,o); wr(d,q.replace('## Checked by','## Other')); c,o=go(C); ok('step without a check found','no part called Checked by' in o,o); wr(d,q)
    wr(f/'shared/rules.md','word '*8000); c,o=go(C); ok('step that loads too much found','loads about 10,' in o,o); wr(f/'shared/rules.md','ok'); (f/'stages/02-draft').rename(f/'stages/04-draft'); c,o=go(C); ok('gap in the numbers found','not numbered' in o,o); (f/'stages/04-draft').rename(f/'stages/02-draft')
    wr(f/'prompts/001-a.md','# 1'); wr(f/'prompts/002-b.md','# 2'); wr(f/'reports/001-a.md','# 1'); c,o=go(C,'--status'); ok('task without a report named','Tasks: 2, with a report: 1. Without: 002-b.md' in o,o)
    ok('every AI starts from one map',rd(a/'CLAUDE.md').strip()=='@AGENTS.md' and rd(a/'GEMINI.md').strip()=='@./AGENTS.md'); z=rd(f/'CLAUDE.md'); wr(f/'CLAUDE.md','own rules'); c,o=go(C); ok('Claude cut off from the map: found','never sees the map' in o,o); wr(f/'CLAUDE.md',z)
    wr(f/'records/acme-ltd/CONTEXT.md','---\nstatus: active\nabout: <b>x</b>\n---\n# Acme\n'); c,o=go(C,'--page'); h=rd(f/'overview.html'); ok('page for people without an AI',c==0 and 'stopped, fail: total is wrong' in h and 'acme-ltd' in h and '&lt;b&gt;x' in h and '<b>x' not in h and 'http' not in h,o); c,o=go(C,'--page'); ok('page can be built again',c==0,o); wr(f/'overview.html','mine'); c,o=go(C,'--page'); ok('own page is left alone',c==1 and rd(f/'overview.html')=='mine',o)
    M=S.parent/'move.py'; m=t/'Live project'; wr(m/'Old notes/plan a.txt','plan'); wr(m/'Old notes/sub/b.txt','b'); wr(m/'pic.png','x'); wr(m/'README.md','see Old notes/plan a.txt'); wr(m/'package.json','{}'); wr(m/'node_modules/z.js','pic.png'); L=t/'list.csv'
    snap=lambda d:{p.relative_to(d).as_posix():p.read_bytes() for p in d.rglob('*') if p.is_file()}
    wr(L,'old,new,why\nOld notes,archive/old-notes,old\n.\\pic.png,brand\\pictures\\pic.png,picture\n'); z=snap(m); c,o=go(M,m,L); ok('move: preview changes nothing',c==0 and snap(m)==z and 'README.md: Old notes (path)' in o and 'Nothing was changed' in o,o)
    c,o=go(M,m,L,'--apply'); b=[x for x in t.iterdir() if x.name.startswith('Live project-backup-')]; ok('move: done and compared',c==0 and rd(m/'archive/old-notes/sub/b.txt')=='b' and (m/'brand/pictures/pic.png').exists() and not (m/'pic.png').exists() and '3 files compared' in o,o); ok('move: backup is complete',len(b)==1 and snap(b[0])=={k:v for k,v in z.items() if 'node_modules' not in k},b)
    r=list((m/'decisions').glob('moves-*.csv')); c,o=go(M,m,r[0],'--undo'); now=snap(m); now.pop('decisions/'+r[0].name); ok('move: undo puts all back',c==0 and now==z,o)
    for q,l,w in (('outside','pic.png,../pic.png,','inside the project'),('taken','pic.png,README.md,','already at the new place'),('fixed file','package.json,x/package.json,','expect this'),('not there','no.txt,a.txt,','does not exist'),('into itself','Old notes,Old notes/x,','into itself'),('same target','pic.png,a/x,\nREADME.md,A/X,','same place'),('inside a listed folder','Old notes,o,\nOld notes/sub,s,','twice')):
        y=snap(m); wr(L,'old,new,why\n'+l+'\n'); c,o=go(M,m,L,'--apply'); ok('move refused: '+q,c==1 and w in o and snap(m)==y,o)
    wr(L,'old;new;why\npic.png;Pic.PNG;Excel list\n'); c,o=go(M,m,L,'--apply'); ok('move: Excel list, only capitals change','Pic.PNG' in [x.name for x in m.iterdir()],o)
    e=t/'old'; wr(e/'CLAUDE.md','mine'); wr(e/'.claude/settings.json','{"model":"x"}'); wr(e/'src/a.py','1'); wr(e/'.gitignore','.env\nreference'); wr(e/'.env','PW=1'); wr(e/'records/_index.md','my own list'); wr(e/'records/2024/x.txt','x'); wr(e/'teams/README.md','my teams'); wr(e/'teams/_index.md','own'); b=snap(e)
    if GIT:
        for x in (['init','-q'],['add','-f','.env','src']): subprocess.run(['git',*x],cwd=e)
    c,o=run(e,'--kind','records,organisation'); z=snap(e); ok('existing files untouched, own lists too',c==0 and all(z[k]==v for k,v in b.items() if k!='.gitignore'),o); ok('says what to add to an old CLAUDE.md','In CLAUDE.md: @AGENTS.md' in o,o)
    g=rd(e/'.gitignore').splitlines(); ok('ignore list extended, no repeats',g[:2]==['.env','reference'] and 'reference/' not in g and len(g)==len(set(g)),str(g))
    if GIT:
        c,o=go(e/'tools/check.py'); ok('password file in git found, not shown','in git: .env' in o and 'PW=1' not in o,o); r=subprocess.run(['git','check-ignore','reference/README.md','x.key','.env.local'],cwd=e,capture_output=True,encoding='utf-8').stdout.split(); ok('git really ignores them',len(r)==3,str(r)); ok('.env.example stays allowed',subprocess.run(['git','check-ignore','-q','.env.example'],cwd=e).returncode==1)
    p=t/'priv'; c,o=run(p,'--private','--kind','records','--stages','a,b'); g=rd(p/'.gitignore').splitlines(); ok('private: structure ignored',{'AGENTS.md','CLAUDE.md','CONTEXT.md','shared/','stages/','records/'}<=set(g),str(g)); ok('private: no co-author line',json.loads(rd(p/'.claude/settings.json'))['attribution']=={'commit':'','pr':''})
    for what,x in (('same step twice',['--stages','a,A']),('unknown kind',['--kind','magic']),('steps without names',['--kind','steps'])): h=t/'no'; c,o=run(h,*x); ok(f'{what}: refused, nothing made',c!=0 and not h.exists() and 'Traceback' not in o,o)
    c,o=run(Path.home()); ok('home folder refused',c!=0 and 'home' in o,o); c,o=run(Path.home().anchor); ok('whole disk refused',c!=0); c,o=run(t/'no/such'); ok('missing parent refused',c!=0)
    q=t/'odd'; q.mkdir(); wr(q/'prompts','a file'); out=t/'out'; out.mkdir()
    try: os.symlink(out,q/'reference')
    except (OSError,NotImplementedError): print('NOTE no links on this system')
    c,o=run(q); ok('file in the way: skipped, told',c==1 and rd(q/'prompts')=='a file' and 'not a folder' in o,o); ok('link out of the project not followed',not list(out.iterdir()),o)
    w=t/'win'; w.mkdir(); (w/'.gitignore').write_bytes(b'.env\r\nbuild/\r\n'); c,o=run(w,'--name','Zürich é 東京','--stages','Übersicht,東京'); g=(w/'.gitignore').read_bytes(); ok('Windows line ends kept',g.startswith(b'.env\r\nbuild/\r\n') and g.count(b'.env\r')==1,o); ok('names in any language',rd(w/'AGENTS.md').startswith('# Zürich é 東京\n') and (w/'stages/02-東京').is_dir()); ok('new files have plain line ends',b'\r' not in (w/'CLAUDE.md').read_bytes())
    fill(w); m=w/'shared/voice.md'; m.write_bytes(rd(m).replace('\n','\r\n').encode('utf-16')); m=w/'stages/02-東京/CONTEXT.md'; m.write_bytes(rd(m).replace('\n','\r\n').encode('utf-8-sig')); c,o=go(w/'tools/check.py'); ok('files saved the Windows way pass',c==0,o)
    u=t/'u16'; u.mkdir(); (u/'.gitignore').write_bytes('.env\n'.encode('utf-16')); c,o=run(u); ok('UTF-16 ignore file: told, not damaged',c==1 and 'UTF-16' in o and (u/'.gitignore').read_bytes()=='.env\n'.encode('utf-16'),o)
    longest=max(len(x) for x in snap(f)); ok('paths stay short',longest<90,str(longest)); bad=re.compile(r'[<>:"|?*]|[. ]$|^(con|prn|aux|nul)(\.|$)',re.I); ok('no name that Windows refuses',not [x for x in f.rglob('*') if bad.search(x.name)])
files=[x for x in K.rglob('*') if x.is_file() and x.suffix!='.pyc']; ok('no long dashes',not any(re.search('[\u2013\u2014]',rd(x)) for x in files)); local=re.compile(r'/Users/|C:\\+Users|password\s*=\s*\S',re.I); hit=[x for x in files if local.search(rd(x))]; ok('no local paths or passwords',not hit,str(hit)); ok('both licences are in',all((K/f).exists() for f in ('LICENSE.txt','LICENSE-ICM.txt')))
ok('links in the skill lead somewhere',all((K/x).exists() for x in re.findall(r'\]\((references/[^)]+)\)',rd(K/'SKILL.md'))))
print(n[0],'passed',n[1],'failed'); sys.exit(n[1])
