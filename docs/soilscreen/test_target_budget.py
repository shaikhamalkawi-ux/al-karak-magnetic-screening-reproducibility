from pathlib import Path
from itertools import combinations,product
from random import Random
import json
from playwright.sync_api import sync_playwright
P=Path(__file__).resolve().parent
rng=Random(20261129); tasks=[]; expected=[]
for _ in range(50):
 n=rng.randint(3,8)
 rr=[dict(id=str(i),group=rng.choice('ABC'),m=dict(coarse=rng.randint(0,3),fine=rng.randint(0,3)),t=dict(target_Zn=rng.randrange(2),target_Pb=rng.randrange(2))) for i in range(n)]
 for design in ['all','groups']:
  for goal in ['sites','inc','target_Zn']:
   def score(r):return int(any(r['t'].values())) if goal=='sites' else sum(r['t'].values()) if goal=='inc' else r['t'][goal]
   w=[score(r) for r in rr];total=sum(w);groups={}
   for r in rr:groups.setdefault(r['group'] if design=='groups' else 'all',[]).append(r)
   curves={r:[] for r in ['coarse','fine']}
   for k in range(n+1):
    q={g:k*len(a)//n for g,a in groups.items()}
    for g in sorted(groups,key=lambda g:(-(k*len(groups[g])%n),g))[:k-sum(q.values())]:q[g]+=1
    for r in curves:
     recovery=0
     for g,a in groups.items():
      combos=list(combinations(a,q[g]));best=max(sum(x['m'][r] for x in c) for c in combos);recovery+=min(sum(score(x) for x in c) for c in combos if sum(x['m'][r] for x in c)==best)
     curves[r].append(recovery)
   for pct in [1,25,50,80,100]:
    tasks.append(dict(d=dict(rows=rr,routes=['coarse','fine'],targets=['target_Zn','target_Pb']),design=design,goal=goal,pct=pct))
    if not total:expected.append(None);continue
    req=(pct*total+99)//100
    oracle=min(k for k in range(n+1) if any(sum(score(x) for x in c)>=req for c in combinations(rr,k)))
    routes={r:dict(first=next(k for k,v in enumerate(a) if v>=req),lastFail=max(k for k,v in enumerate(a) if v<req),stable=max(k for k,v in enumerate(a) if v<req)+1) for r,a in curves.items()}
    expected.append(dict(pct=pct,total=total,required=req,oracle=oracle,routes=routes))
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox']);page=b.new_page(accept_downloads=True,viewport={'width':1100,'height':1000});errors=[];network=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:network.append(r.url) if r.url.startswith(('http:','https:')) else None)
 page.set_content((P/'index.html').read_text());actual=page.evaluate('ts=>ts.map(t=>planTargetBudget(t.d,t.design,t.goal,t.pct))',tasks);assert actual==expected
 page.locator('#lang').click();page.locator('#calcBudget').click();demo=page.evaluate('budgetCache.plan');assert demo['required']==5 and demo['total']==6 and demo['oracle']==5
 with page.expect_download() as dl:page.locator('#exportBudget').click()
 assert dl.value.suggested_filename=='SoilScreen_target_budget.csv'
 page.screenshot(path=str(P/'preview_target_budget.png'),full_page=True)
 page.fill('#targetPct','101');page.locator('#calcBudget').click();assert page.locator('#budgetError').inner_text()
 page.evaluate('loadText("id,fine,target_Zn\\na,2,0\\nb,3,0")');assert page.locator('#budgetPlan').is_hidden()
 page.evaluate('loadText("id,fine\\na,2\\nb,3")');assert page.locator('#budgetPlan').is_hidden()
 page.evaluate('loadText(DEMO,true)');page.locator('#calcBudget').click();page.locator('#lang').click();assert page.locator('#exportBudget').is_visible();page.set_viewport_size({'width':390,'height':844});assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');assert not errors and not network;b.close()
report=dict(status='PASS',exhaustive_target_budget_cases=len(tasks),ui_checks=7,synthetic_example_80pct=demo,browser_errors=errors,external_requests=network)
(P/'QA_target_budget.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
