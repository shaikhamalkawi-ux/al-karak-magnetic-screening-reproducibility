from pathlib import Path
from itertools import combinations,product
from fractions import Fraction
from math import ceil,prod
import json,random,importlib.util,csv,io,os,tempfile
from playwright.sync_api import sync_playwright
HERE=Path(__file__).resolve().parent
P=HERE.parents[1]
QA=Path(os.environ.get('SOILSCREEN_QA_DIR',tempfile.mkdtemp(prefix='soilscreen_studio_qa_')))
QA.mkdir(parents=True,exist_ok=True)
rng=random.Random(6022026)
trials=[]
for _ in range(50):
 n=rng.randint(3,9); groups=[rng.choice('ABC') for i in range(n)]
 rows=[dict(id=f'i{i}',group=groups[i],site_code=f's{i//2}',m=dict(coarse=rng.randint(0,4),fine=rng.randint(0,4)),t=dict(target_Zn=rng.randrange(2),target_Pb=rng.randrange(2))) for i in range(n)]
 d=dict(rows=rows,routes=['coarse','fine'],targets=['target_Zn','target_Pb'],hasGroup=True,hasSite=True)
 for design in ['all','groups']:
  trials.append(dict(d=d,cfg=dict(k=rng.randrange(1,n+1),goal=rng.choice([20,60,80,100]),seed=17,design=design)))

def expected(t):
 d=t['d'];cfg=t['cfg'];N=len(d['rows']);k=cfg['k'];goal=cfg['goal'];gs={}
 for r in d['rows']:gs.setdefault(r['group'] if cfg['design']=='groups' else 'all',[]).append(r)
 ss={}
 for j in range(N+1):
  q={g:j*len(a)//N for g,a in gs.items()}
  for g in sorted(gs,key=lambda g:(-(j*len(gs[g])%N),g))[:j-sum(q.values())]:q[g]+=1
  ss[j]=[tuple(x for v in xs for x in v) for xs in product(*(list(combinations(gs[g],q[g])) for g in gs))]
 result={}; series={}
 for g in ['sites','inc',*d['targets']]:
  def y(r):return int(any(r['t'].values())) if g=='sites' else sum(r['t'].values()) if g=='inc' else r['t'][g]
  total=sum(map(y,d['rows']));required=ceil(goal*total/100) if total else None;constant=len(set(map(y,d['rows'])))==1
  rs=[sum(map(y,s)) for s in ss[k]];mu=Fraction(sum(rs),len(rs));series[g]={}
  for route in d['routes']:
   vals=[]
   for j,sels in ss.items():
    best=max(sum(r['m'][route] for r in z) for z in sels);hits=[sum(map(y,z)) for z in sels if sum(r['m'][route] for r in z)==best];vals.append((min(hits),max(hits)))
   series[g][route]=vals
   lo,hi=vals[k];h=None
   if total and not constant:
    h=-1
    for l in range(k+1):
     if vals[k-l][0]<mu:break
     h=l
   pas=[j for j,v in enumerate(vals) if total and v[0]>=required];fail=[j for j,v in enumerate(vals) if not total or v[0]<required]
   result[g,route]=dict(lo=lo,hi=hi,target_total=total,required=required,headroom_random=h,first_count=min(pas) if pas else None,persistent_count=(max(fail)+1 if fail else 0) if not fail or max(fail)<N else None,mean_parity=lo>=mu if total else None,goal_met=lo>=required if total else None,random_mean_exact=mu,tail_lower_exact=Fraction(sum(z>=hi for z in rs),len(rs)) if total else None,tail_upper_exact=Fraction(sum(z>=lo for z in rs),len(rs)) if total else None)
  if total and not constant:
   base=series[g]['coarse'][k][1];h=-1
   for l in range(k+1):
    if series[g]['fine'][k-l][0]<base:break
    h=l
   result[g,'fine']['headroom_coarse']=h
 return result,series

spec=importlib.util.spec_from_file_location('coverage_ref',P/'software/coverage/plan_coverage.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
cts=[]
for _ in range(300):
 gs=[]
 for j in range(rng.randint(1,5)):
  n=rng.randint(1,30);cap=rng.randint(0,n);a=rng.randint(0,cap);gs.append(dict(group=str(j),n=n,cap=cap,measured=a))
 a=sum(x['measured'] for x in gs);cts.append(dict(groups=gs,observed_hits=[rng.randint(0,a) for _ in range(rng.randint(1,8))],target_percent=rng.randint(1,100),calibration_records=rng.randint(0,30)))
checks={'planner_scalar':0,'planner_curve':0,'joint':0,'coverage':0,'repair_browser_parity':0,'ui':0,'exports':0,'privacy':0};errors=[];network=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_EXECUTABLE','/usr/bin/chromium'),args=['--no-sandbox']);page=b.new_page(viewport={'width':1440,'height':1000},accept_downloads=True);page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:network.append(r.url) if r.url.startswith(('http:','https:')) else None)
 page.set_content((P/'docs/index.html').read_text());assert page.locator('#p_results').is_visible();assert page.evaluate('P.configuration.input_type')=='synthetic_example';checks['ui']+=2
 results=page.evaluate('ts=>ts.map(t=>analyzePlanner(t.d,t.cfg))',trials)
 for t,a in zip(trials,results):
  ref,cur=expected(t);N=len(t['d']['rows']);k=t['cfg']['k']
  for v in a['results']:
   if v['route']=='random':continue
   e=ref[v['objective'],v['route']]
   for key,value in e.items():
    observed=v[key]
    if isinstance(value,Fraction):observed=Fraction(observed)
    assert observed==value,(key,observed,value,t);checks['planner_scalar']+=1
  for g,rs in cur.items():
   for route,vals in rs.items():
    for j,(lo,hi) in enumerate(vals):assert a['series'][g][j]['routes'][route]==dict(lo=lo,hi=hi);checks['planner_curve']+=2
  for r in a['joint']:
   route=r['route'];es=[e for (g,rr),e in ref.items() if rr==route];valid=all(e['target_total']>0 for e in es);assert r['joint_status']==('PASS' if all(e['goal_met'] for e in es) else 'FAIL') if valid else r['joint_status']=='NE';checks['joint']+=1
   if valid:
    vals=[all(cur[g][route][j][0]>=ref[g,route]['required'] for g in cur) for j in range(N+1)];assert r['first_count']==next(j for j,x in enumerate(vals) if x);assert r['persistent_count']==max((j for j,x in enumerate(vals) if not x),default=-1)+1;assert r['all_mean_parity']==all(e['mean_parity'] for e in es);checks['joint']+=3
  for route,ls in a['lists'].items():assert len(ls)==k and len({r['id'] for r in ls})==k;checks['planner_scalar']+=1
 cactual=page.evaluate('ts=>ts.map(t=>coverage.plan(t))',cts)
 for t,a in zip(cts,cactual):
  e=m.plan(t)
  for k,v in a.items():assert e[k]==v,(k,v,e[k]);checks['coverage']+=1
 # Same immutable engine on 90 random input/mode combinations (reference script loaded in isolated page).
 repair_trials=[]
 for j in range(30):
  n=rng.randint(3,9);r=[['id','group','score','target_Zn','target_Pb']]+[[f'i{i}',rng.choice('AB'),str(rng.randint(0,4)),str(rng.randrange(2)),str(rng.randrange(2))] for i in range(n)]
  if not any(z[3]=='1' for z in r[1:]) or not any(z[4]=='1' for z in r[1:]):continue
  s='\n'.join(','.join(x) for x in r)
  for mode in ['ideal','policy','swap']:repair_trials.append([s,dict(cap=2,goal=80,budget=min(n,3),mode=mode)])
 actual=page.evaluate('ts=>ts.map(([s,c])=>{try{return repair.solve(repair.parseCSV(s),c)}catch(e){return {error:e.message}}})',repair_trials)
 refpage=b.new_page();refpage.set_content('<script>'+(P/'docs/repair/repair.js').read_text()+'</script>');ref=refpage.evaluate('ts=>ts.map(([s,c])=>{try{return solve(parseCSV(s),c)}catch(e){return {error:e.message}}})',repair_trials);assert actual==ref;checks['repair_browser_parity']+=len(actual);refpage.close()
 # UI and exports; restore demo for each test.
 for btn,fn in [('p_json','SoilScreen_planner_report.json'),('p_csvout','SoilScreen_all_objectives.csv'),('p_curveout','SoilScreen_recovery_curves.csv'),('p_listout','SoilScreen_selected_lists.csv')]:
  with page.expect_download() as dl:page.locator('#'+btn).click()
  assert dl.value.suggested_filename==fn;raw=Path(dl.value.path()).read_text();assert raw
  if fn.endswith('.json'):assert json.loads(raw)['configuration']['k']==4
  else:assert len(list(csv.reader(io.StringIO(raw))))>1
  checks['exports']+=2
 page.locator('#p_k').fill('5');assert page.locator('#p_exports').is_hidden();page.locator('#p_run').click();assert page.evaluate('P.joint.find(x=>x.route==="fine").joint_status')=='PASS';checks['ui']+=2
 page.locator('#p_k').fill('0');page.locator('#p_run').click();assert page.locator('#p_error').inner_text() and page.locator('#p_exports').is_hidden();checks['ui']+=2
 # User CSV, zero target, XSS strings and escaped exports.
 for csvs in ['id,fine\na,1\nb,2','id,fine,target_Zn\na,1,0\nb,2,0','id,fine,target_Zn\n"=2+2",1,1\n"<img src=x onerror=alert(1)>",2,0']:
  page.evaluate('(s)=>{$("p_csv").value=s;$("p_k").value=1;runP()}',csvs);assert not page.locator('#p_error').inner_text();assert page.evaluate('!!P');checks['ui']+=2
  if 'target_Zn' not in csvs:assert page.locator('#p_matrix').is_hidden();checks['ui']+=1
  elif ',0\nb,2,0' in csvs:assert page.evaluate('P.joint[0].joint_status')=='NE';assert page.evaluate('P.results.every(r=>r.lower_recovery===null)');checks['ui']+=2
  else:
   assert page.locator('#p_lists img').count()==0
   with page.expect_download() as dl:page.locator('#p_listout').click()
   assert not any(v.startswith('=') for row in csv.reader(io.StringIO(Path(dl.value.path()).read_text())) for v in row);checks['exports']+=1;checks['privacy']+=1
 for bad in ['id,fine\na,\nb,2','id,fine\na,1\na,2','id,fine,target_Zn\na,1,2','id,fine\na,Infinity']:
  page.evaluate('(s)=>{$("p_csv").value=s;$("p_k").value=1;runP()}',bad);assert page.locator('#p_error').inner_text() and page.locator('#p_exports').is_hidden();checks['ui']+=2
 # large valid input with curve and probability domain withheld, no stale exports
 page.evaluate('''()=>{let rows=['id,fine,target_Zn'];for(let i=0;i<2000;i++)rows.push('S'+i+','+i+','+(i%2));$('p_csv').value=rows.join('\\n');$('p_k').value=400;runP()}''');assert page.evaluate('P.configuration.full_scan')==False;assert page.locator('#p_curveout').is_disabled();assert page.evaluate('P.results.filter(r=>r.route==="fine").every(r=>r.tail_lower===null)');checks['ui']+=3
 page.locator('#p_demo').click();page.locator('#p_matrix details summary').click();page.screenshot(path=str(QA/'desktop_final.png'),full_page=True);page.locator('#p_matrix details summary').click()
 for t,btn,fn in [('repair','r_json','SoilScreen_repair_report.json'),('coverage','c_json','SoilScreen_evidence_report.json')]:
  page.locator(f'[data-tab="{t}"]').click();assert page.locator('#'+t).is_visible();checks['ui']+=1
  with page.expect_download() as dl:page.locator('#'+btn).click()
  assert dl.value.suggested_filename==fn;assert json.loads(Path(dl.value.path()).read_text())['tool']==t;checks['exports']+=2
  page.screenshot(path=str(QA/(t+'.png')),full_page=True)
 page.locator('[data-tab="repair"]').click();page.select_option('#r_mode','policy');page.locator('#r_run').click();assert page.evaluate('R.result.status')=='EXACT_REFERENCE';checks['ui']+=1
 page.locator('[data-tab="coverage"]').click();page.locator('#c_hits').fill('999');page.locator('#c_run').click();assert page.locator('#c_error').inner_text() and page.locator('#c_exports').is_hidden();checks['ui']+=2;page.locator('#c_demo').click()
 page.set_viewport_size({'width':390,'height':844});
 for tab in ['planner','repair','coverage']:
  page.locator(f'[data-tab="{tab}"]').click();assert page.evaluate('document.documentElement.scrollWidth <= innerWidth');checks['ui']+=1
  page.screenshot(path=str(QA/('mobile_'+tab+'.png')),full_page=True)
 assert not errors,errors;assert not network,network;checks['privacy']+=2;b.close()
report=dict(status='PASS',checks=checks,total_checks=sum(checks.values()),planner_scenarios=len(trials),coverage_scenarios=len(cts),repair_mode_scenarios=len(repair_trials),browser_errors=errors,external_requests=network,scope='Synthetic implementation and browser parity tests, not scientific field validation')
(QA/'QA_STUDIO.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
