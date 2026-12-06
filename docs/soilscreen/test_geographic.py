from pathlib import Path
from fractions import Fraction as F
from itertools import combinations,product
from playwright.sync_api import sync_playwright
import random,json
P=Path(__file__).resolve().parent;rng=random.Random(2707);cases=[];expected=[]
for _ in range(40):
 n=rng.randint(3,9);rr=[dict(id=str(i),group=rng.choice('AB'),site_code=rng.choice('PQR'),m={'fine':rng.randint(1,4)},t={'target_Zn':rng.randrange(2),'target_Pb':rng.randrange(2)}) for i in range(n)];d=dict(rows=rr,hasSite=True,hasGroup=True,routes=['fine'],targets=['target_Zn','target_Pb'])
 for mode in ['all','groups']:
  groups={};
  for r in rr:groups.setdefault(r['group'] if mode=='groups' else 'all',[]).append(r)
  for k in range(n+1):
   q={g:k*len(a)//n for g,a in groups.items()}
   for g in sorted(groups,key=lambda g:(-(k*len(groups[g])%n),g))[:k-sum(q.values())]:q[g]+=1
   ss=[sum(map(list,x),[]) for x in product(*(list(combinations(a,q[g])) for g,a in groups.items()))]
   for goal in ['none','sites','inc','target_Zn']:
    def yes(r):return goal=='none' or (r['t']['target_Zn'] if goal=='target_Zn' else any(r['t'].values()))
    e=F(sum(len({r['site_code'] for r in s if yes(r)}) for s in ss),len(ss));cases.append(dict(d=d,mode=mode,k=k,goal=goal));expected.append(e)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':1000,'height':850},accept_downloads=True);errs=[];page.on('pageerror',lambda e:errs.append(str(e)));page.set_content((P/'index.html').read_text());act=page.evaluate('xs=>xs.map(x=>geoExpected(x.d,x.mode,x.k,x.goal).map(String).join("/"))',cases);assert [F(x) for x in act]==expected
 assert page.locator('#assessment').inner_text().find('رموز المواقع')>=0
 assert page.evaluate('geoCount(last.out.fine.list,last.goal).all')<=page.evaluate('last.k')
 with page.expect_download() as dl:page.locator('#exportEval').click()
 assert 'displayed_unique_site_codes' in Path(dl.value.path()).read_text()
 page.evaluate('loadText("id,site_code,fine\\na,p,1\\nb,p,2\\nc,q,3")');assert page.locator('#results').is_visible();assert page.locator('#exportEval').is_hidden();assert page.evaluate('last.goal')=='none';assert not errs,errs;b.close()
(P/'QA_geographic.json').write_text(json.dumps(dict(status='PASS',exact_bruteforce_expectations=len(cases),ui_checks=5),indent=2));print(len(cases),'exact geographic expectations PASS')
