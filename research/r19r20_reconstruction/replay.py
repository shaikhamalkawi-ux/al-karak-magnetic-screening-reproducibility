#!/usr/bin/env python3
"""Reconstructed R19R20 headline-result replay. Not the lost original code.
Run: python replay.py [output directory]. No network required.
Source files retain their original bytes and published attribution.
"""
import csv, hashlib, io, json, math, sys, zipfile
from pathlib import Path
from fractions import Fraction
from collections import Counter
import openpyxl
import shapefile
BASE = Path(__file__).resolve().parent
OUT = Path(sys.argv[1]) if len(sys.argv)>1 else BASE/'results'
OUT.mkdir(parents=True, exist_ok=True)
METALS_Y = ('Cr','Co','Ni','Cu','Zn','Pb')
METALS_G = ('MN','CU','NI','ZN','PB')
SOURCE_HASHES = {
 'Mendeley_Yunfu_Magnetic_53_samples.xlsx': '14e848baa0bb1303b99579c7628290ff976a088e3caa0796ee1e9732a7ae8d2c',
 'IE_GSI_GEMAS_Geochemistry_Agricultural_Grazing_Land_Soil_EU_WGS84.zip': '5d12bc896f2899ed405d1f41bec7a6648febb5d5ffc5de9ab9da8db14786f9b4'
}
qa = {'source_sha256':{}, 'source_zip_crc':{}, 'checks':{}}
def check(name, cond):
    if not cond: raise AssertionError(name)
    qa['checks'][name] = True

def filehash(path): return hashlib.sha256(path.read_bytes()).hexdigest()
for name,h in SOURCE_HASHES.items():
    p=BASE/'source'/name
    check('hash '+name,filehash(p)==h)
    qa['source_sha256'][name]=h
    with zipfile.ZipFile(p) as z:
        check('CRC '+name,z.testzip() is None)
        qa['source_zip_crc'][name]={'entries':len(z.namelist()),'pass':True}

def halfup(n,pct): return (n*pct*2+100)//200

def selection(rows,score,k):
    ranked=sorted(rows,key=lambda i:(-score[i],i))
    if k==0: return set(),0
    if k==len(rows): return set(rows),0
    boundary=score[ranked[k-1]]
    ties=sum(score[i]==boundary for i in rows)
    if score[ranked[k-1]]==score[ranked[k]]:
        raise ValueError('Magnetic cutoff tie: explicit magnetic tie optimization required')
    return set(ranked[:k]),ties

def hit_bounds(rows,values,S,t):
    ranked=sorted(rows,key=lambda i:(-values[i],i))
    c=values[ranked[t-1]]
    H={i for i in rows if values[i]>c}; E={i for i in rows if values[i]==c}
    q=t-len(H)
    lo=len(H&S)+max(0,q-len(E-S)); hi=len(H&S)+min(q,len(E&S))
    # Separate direct rank-order construction, favour selected/unselected only at chemical ties.
    min_order=sorted(rows,key=lambda i:(-values[i], i in S, i))[:t]
    max_order=sorted(rows,key=lambda i:(-values[i], i not in S, i))[:t]
    assert lo==len(set(min_order)&S) and hi==len(set(max_order)&S)
    return lo,hi,c,len(E),q

def savecsv(name,rows):
    with (OUT/name).open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

def finite(x): return isinstance(x,(float,int)) and math.isfinite(x)

# Yunfu: three recorded workbook sheets, 20% group-local targets, ceilings of the stated budget fractions.
w=openpyxl.load_workbook(BASE/'source'/'Mendeley_Yunfu_Magnetic_53_samples.xlsx',read_only=True,data_only=True)
check('Yunfu sheet names',w.sheetnames==['North','East','South'])
y={}
for sheet in w:
    rows={}
    header=next(sheet.values)
    check('Yunfu header '+sheet.title,header[0]=='Specimen' and 'χlf' in header[1] and all(m in header[j] for m,j in zip(METALS_Y,range(11,17))))
    for r in list(sheet.values)[1:]:
        label=r[0]
        if not isinstance(label,str) or not label.startswith('YL'): continue
        assert label not in rows and all(finite(r[j]) for j in [1,*range(11,17)])
        rows[label]={'lf':float(r[1]),**{m:float(r[j]) for m,j in zip(METALS_Y,range(11,17))}}
    y[sheet.title]=rows
w.close()
check('Yunfu group sizes',[len(rows) for rows in y.values()]==[14,14,25])
check('Yunfu 53 unique',len(set().union(*[set(rows) for rows in y.values()]))==53)
ydetail=[]; ysummary=[]
for pct in (20,40,60,80,100):
    total_k=0; total_t=0; lo_sum=0; hi_sum=0; mean=Fraction(0)
    bymetal={m:[0,0] for m in METALS_Y}
    for group,data in y.items():
        n=len(data); k=(n*pct+99)//100; t=halfup(n,20)
        S,mag_ties=selection(data,{i:r['lf'] for i,r in data.items()},k)
        total_k+=k
        for m in METALS_Y:
            lo,hi,c,ct,q=hit_bounds(data,{i:r[m] for i,r in data.items()},S,t)
            ydetail.append(dict(group=group,n=n,budget_pct=pct,k=k,metal=m,t=t,lo=lo,hi=hi,chemical_boundary_size=ct,chemical_boundary_slots=q,magnetic_boundary_size=mag_ties,random_expected=str(Fraction(k*t,n))))
            bymetal[m][0]+=lo; bymetal[m][1]+=hi
            total_t+=t; lo_sum+=lo; hi_sum+=hi; mean+=Fraction(k*t,n)
    ysummary.append(dict(budget_pct=pct,k=total_k,targets=total_t,lo=lo_sum,hi=hi_sum,random_expected_exact=str(mean),random_expected=float(mean),magnetic_recovery_pct=100*lo_sum/total_t,random_recovery_pct=100*float(mean)/total_t,**{m+'_lo':v[0] for m,v in bymetal.items()},**{m+'_hi':v[1] for m,v in bymetal.items()}))
check('Yunfu historical curve',[(r['k'],r['lo'],r['hi'],r['targets']) for r in ysummary]==[(11,30,30,66),(22,44,44,66),(33,59,59,66),(44,60,60,66),(53,66,66,66)])
check('Yunfu historical random at 33',ysummary[2]['random_expected_exact']=='288/7')
check('Yunfu metal-level at 33',[ysummary[2][m+'_lo'] for m in METALS_Y]==[8,10,10,10,11,10])
savecsv('yunfu_group_metal.csv',ydetail); savecsv('yunfu_summary.csv',ysummary)

# GEMAS: exact source ID join of Ap rows; identical recorded shared metadata; exclude ambiguous double zeros.
with zipfile.ZipFile(BASE/'source'/'IE_GSI_GEMAS_Geochemistry_Agricultural_Grazing_Land_Soil_EU_WGS84.zip') as z:
    check('GEMAS archive entries',len(z.namelist())==24)
    def read_layer(token):
        n=next(n for n in z.namelist() if 'Ap_Samples_'+token in n and n.endswith('.dbf'))
        r=shapefile.Reader(dbf=io.BytesIO(z.read(n)),encoding='latin1')
        data=[a.as_dict() for a in r.records()]; r.close()
        rows=[a for a in data if a['ID'] and a['TYPE_']=='Ap']
        check(token+' unique Ap IDs',len(rows)==len({a['ID'] for a in rows}))
        return {a['ID']:a for a in rows},len(data)
    a,n_a=read_layer('AR_XRF'); b,n_b=read_layer('MMI')
check('GEMAS source Ap counts',(len(a),len(b))==(2108,1985))
keys=('COUNTRY','C_ID','TYPE_','TYPE2','XCOO','YCOO','XLAEA','YLAEA','ALT','SOILTYPE','SOILCLASS','PH_CACL2')
common=sorted(a.keys()&b.keys())
matched=[i for i in common if all(a[i][j]==b[i][j] for j in keys)]
ambiguous=[i for i in matched if a[i]['SUSCEPTIBI']==a[i]['SUSCEPTI_1']==0]
ids=[i for i in matched if i not in set(ambiguous)]
check('GEMAS 1985 Ap matched IDs',len(common)==1985)
check('GEMAS one metadata mismatch',len(matched)==1984)
check('GEMAS ten matched simultaneous zeros',len(ambiguous)==10)
check('GEMAS final 1974',len(ids)==1974)
check('GEMAS 2097 original primary',sum(not(a[i]['SUSCEPTIBI']==a[i]['SUSCEPTI_1']==0) for i in a)==2097)
check('GEMAS positive complete chemicals',all(finite(src[i][field]) and src[i][field]>0 for src,fields in ((a,METALS_G),(a,tuple(m+'_XRF' for m in METALS_G)),(b,METALS_G)) for i in ids for field in fields))
check('GEMAS finite magnetic score',all(finite(a[i]['SUSCEPTIBI']) for i in ids))
n=len(ids); k=halfup(n,40); t=halfup(n,20)
S,mag_ties=selection(ids,{i:a[i]['SUSCEPTIBI'] for i in ids},k)
check('GEMAS assay and target counts',(n,k,t,mag_ties)==(1974,790,395,1))
summary=[]; detail=[]
for method,src,fields in [('AR',a,METALS_G),('XRF',a,tuple(m+'_XRF' for m in METALS_G)),('MMI',b,METALS_G)]:
    L=U=0
    for m,field in zip(METALS_G,fields):
        lo,hi,cutoff,ties,q=hit_bounds(ids,{i:src[i][field] for i in ids},S,t)
        detail.append(dict(method=method,metal=m,n=n,k=k,targets=t,lower=lo,upper=hi,chemical_cutoff=cutoff,chemical_tie_count=ties,chemical_tie_slots=q,random_expected_exact=str(Fraction(k*t,n))))
        L+=lo; U+=hi
    summary.append(dict(method=method,n=n,k=k,targets=5*t,lower=L,upper=U,lower_recovery_pct=100*L/(5*t),upper_recovery_pct=100*U/(5*t),random_recovery_pct=100*k/n,random_expected_exact=str(Fraction(k*5*t,n))))
check('GEMAS historical result counts',[(x['method'],x['lower'],x['upper']) for x in summary]==[('AR',1166,1166),('XRF',1165,1223),('MMI',944,948)])
check('GEMAS historical displayed results',[(round(x['lower_recovery_pct'],2),round(x['upper_recovery_pct'],2)) for x in summary]==[(59.04,59.04),(58.99,61.92),(47.80,48.00)])
check('GEMAS random displayed result',round(100*k/n,2)==40.02)
savecsv('gemas_method_metal.csv',detail); savecsv('gemas_summary.csv',summary)
qa['gemas_lineage']={'AR_XRF_dbf_records':n_a,'MMI_dbf_records':n_b,'AR_XRF_valid_Ap':len(a),'MMI_valid_Ap':len(b),'common_Ap_ids':len(common),'metadata_matched':len(matched),'double_zero_excluded':len(ambiguous),'final_n':n,'excluded_from_R19R18_primary':2097-n,'join_fields':keys,'magnetic_boundary_tie_count':mag_ties}
qa['tie_bound_direct_rank_checks']=len(ydetail)+len(detail)
qa['scope']='Reconstruction of historical headline outcomes, not original R19R20 package, not prospective or independent new data.'
(OUT/'qa.json').write_text(json.dumps(qa,indent=2,sort_keys=True)+'\n',encoding='utf-8')
print('PASS:',len(qa['checks']),'named checks;',qa['tie_bound_direct_rank_checks'],'direct rank-bound checks')
print('Yunfu:',[(x['k'],x['lo'],x['hi']) for x in ysummary]); print('GEMAS:',[(x['method'],x['lower'],x['upper']) for x in summary])
