from pathlib import Path
from itertools import combinations
from fractions import Fraction
import random, json
from playwright.sync_api import sync_playwright
P=Path(__file__).resolve().parent
rng=random.Random(28); trials=[]; refs=[]
for _ in range(30):
 n=rng.randint(3,8); rr=[dict(id=str(i),group=rng.choice('ABC'),m=dict(coarse=rng.randint(0,3),fine=rng.randint(0,3)),t=dict(target_Zn=rng.randrange(2),target_Pb=rng.randrange(2))) for i in range(n)]
 for design in ['all','groups']:
  for goal in ['sites','inc','target_Zn']:
   d=dict(rows=rr,routes=['coarse','fine'],targets=['target_Zn','target_Pb'],hasGroup=True)
   def y(r):return int(any(r['t'].values())) if goal=='sites' else sum(r['t'].values()) if goal=='inc' else r['t'][goal]
   gr={}
   for r in rr:gr.setdefault(r['group'] if design=='groups' else 'all',[]).append(r)
   cs=[]
   for k in range(n+1):
    q={g:k*len(a)//n for g,a in gr.items()}
    for g in sorted(gr,key=lambda g:(-(k*len(gr[g])%n),g))[:k-sum(q.values())]:q[g]+=1
    re=sum((Fraction(q[g]*sum(map(y,a)),len(a)) for g,a in gr.items()),Fraction(0));scores={'random':str(re)}
    for route in d['routes']:
     lo=hi=0
     for g,a in gr.items():
      ss=list(combinations(a,q[g]));best=max(sum(r['m'][route] for r in s) for s in ss);counts=[sum(map(y,s)) for s in ss if sum(r['m'][route] for r in s)==best];lo+=min(counts);hi+=max(counts)
     scores[route]=[lo,hi]
    cs.append(scores)
   hs=[]
   for k in range(n+1):
    h={}
    for r in d['routes']:
     for ref in ['random','coarse']:
      base=Fraction(cs[k]['random']) if ref=='random' else Fraction(cs[k]['coarse'][1]);ans=-1
      for l in range(k+1):
       if cs[k-l][r][0]<base:break
       ans=l
      h[r+'_'+ref]=ans
    hs.append(h)
   trials.append(dict(d=d,design=design,goal=goal));refs.append((cs,hs))
checks=0;errors=[];net=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':1100,'height':1000},accept_downloads=True)
 page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:net.append(r.url) if r.url.startswith(('https:','http:')) else None)
 page.set_content((P/'index.html').read_text());assert page.locator('#results').is_visible(),page.locator('#runerror').inner_text();checks+=1
 assert page.evaluate('data.rows.length')==12;checks+=1
 page.screenshot(path=str(P/'preview_ar.png'),full_page=True)
 page.locator('#lang').click();assert page.locator('html').get_attribute('dir')=='ltr';checks+=1
 page.screenshot(path=str(P/'preview_en.png'),full_page=True)
 actual=page.evaluate('''ts=>ts.map(t=>{let c=curves(t.d,t.design,t.goal),cs=[],hs=[];for(let k=0;k<=c.n;k++){let a=c.evaluate(k,1,true);let s={random:a.random.exp.map(String).join('/')};for(let r of t.d.routes){s[r]=[a[r].lo,a[r].hi];if(a[r].list.length!==k||new Set(a[r].list.map(x=>x.r.id)).size!==k)throw Error('bad list')}if(a.random.list.length!==k)throw Error('bad random');cs.push(s);let h={};for(let r of t.d.routes){h[r+'_random']=headroom(c,r,k,a.random.exp);h[r+'_coarse']=headroom(c,r,k,frac(a.coarse.hi,1))}hs.push(h)}return{cs,hs}})''',trials)
 for (cs,hs),a in zip(refs,actual):
  for e,v in zip(cs,a['cs']):assert Fraction(e['random'])==Fraction(v['random']) and e['coarse']==v['coarse'] and e['fine']==v['fine'];checks+=5
  for e,v in zip(hs,a['hs']):assert e==v;checks+=4
 # Test no reference labels, missing, duplicate, download, and language
 page.evaluate('loadText("id,group,fine\\nA,g,1\\nB,g,2\\nC,g,3")');assert page.locator('#results').is_visible() and page.locator('#exportEval').is_hidden();checks+=2
 page.select_option('#route','fine');page.fill('#k','2');page.locator('#run').click();assert page.evaluate('last.out.fine.list.map(x=>x.r.id)')==['C','B'];checks+=1
 with page.expect_download() as dl:page.locator('#export').click()
 assert dl.value.suggested_filename=='SoilScreen_selected_fine.csv';checks+=1
 for x in ['id,fine\na,\nb,3','id,fine\na,2\na,3','id,fine,target_Zn\na,1,2','id,fine\na,Infinity','id,fine\na,0x2']:
  assert page.evaluate('(s)=>{try{ingest(s);return false}catch(e){return true}}',x);checks+=1
 page.evaluate('loadText(DEMO,true)');page.select_option('#goal','inc');page.locator('#run').click();assert page.locator('#results').is_visible();checks+=1
 with page.expect_download() as dl:page.locator('#exportEval').click()
 assert dl.value.suggested_filename=='SoilScreen_evaluation.csv';checks+=1
 page.fill('#k','0');page.locator('#run').click();assert page.locator('#results').is_hidden();checks+=1
 page.set_viewport_size({'width':390,'height':844});page.locator('#demo').click();page.locator('#lang').click();page.screenshot(path=str(P/'preview_mobile.png'),full_page=True);assert page.evaluate('document.documentElement.scrollWidth <= innerWidth');checks+=1
 assert not errors,errors;assert not net,net;checks+=2;b.close()
report=dict(status='PASS',checks=checks,brute_force_scenarios=len(trials),browser_errors=errors,external_requests=net)
(P/'QA.json').write_text(json.dumps(report,indent=2));print(report)
