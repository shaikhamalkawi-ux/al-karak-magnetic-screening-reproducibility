#!/usr/bin/env python3
"""Exact replay of the unrestricted complete-reference GEMAS joint 80% diagnostic.
Inputs: attributed public ledger or frozen original GSI ZIP; no prospective claims.
"""
import csv, io, json, hashlib, zipfile, argparse, struct, platform, time
from decimal import Decimal
from collections import Counter
from pathlib import Path
from fractions import Fraction
SOURCE_SHA='5d12bc896f2899ed405d1f41bec7a6648febb5d5ffc5de9ab9da8db14786f9b4'
LEDGER_SHA='620f6fb9194e8194391b24bcd377e27c68a08bdd3ed8d933d31529cea16c04cc'
COLS=['ID','COUNTRY','TYPE_','TYPE2','SUSCEPTIBI','SUSCEPTI_1','FE2O3','MN','CU','NI','ZN','PB']
METALS=['MN','CU','NI','ZN','PB']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def from_dbf(p):
    assert sha(p)==SOURCE_SHA, 'Unexpected source bytes'
    with zipfile.ZipFile(p) as z:
        assert z.testzip() is None
        b=z.read(next(n for n in z.namelist() if 'Agricultural_Soil_Ap_Samples_AR_XRF' in n and n.endswith('.dbf')))
    n,hlen,rlen=struct.unpack_from('<IHH',b,4)
    fields={};offset=1;i=32
    while b[i]!=13:
        k=b[i:i+11].split(b'\0')[0].decode('ascii');w=b[i+16];fields[k]=(offset,w,chr(b[i+11]));offset+=w;i+=32
    assert offset==rlen and n==2113
    rows=[]
    for i in range(n):
        rec=b[hlen+i*rlen:hlen+(i+1)*rlen]; assert rec[0:1]==b' '
        row={}
        for k in COLS:
            off,w,typ=fields[k];s=rec[off:off+w].decode('utf-8').strip()
            row[k]=str(float(s)) if typ in ('N','F') and s else s
        row['admission']='EXCLUDE_BLANK_ID' if not row['ID'] or Decimal(row['ID'])==0 else ('ZERO_PAIR_SENSITIVITY_ONLY' if Decimal(row['SUSCEPTIBI'])==Decimal(row['SUSCEPTI_1'])==0 else 'PRIMARY')
        rows.append(row)
    return rows

def write_csv(p,fields,rows):
    with p.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(rows)

def load(p):
    if p.suffix.lower()=='.zip':return from_dbf(p)
    assert sha(p)==LEDGER_SHA,'Unexpected public ledger bytes'
    return list(csv.DictReader(io.StringIO(p.read_text(encoding='utf-8'))))

def compute(rows,out):
    counts=Counter(r['admission'] for r in rows); assert counts=={'PRIMARY':2097,'ZERO_PAIR_SENSITIVITY_ONLY':11,'EXCLUDE_BLANK_ID':5},counts
    d=[r for r in rows if r['admission']=='PRIMARY']; N=len(d);ids=[r['ID'] for r in d];assert len(set(ids))==N
    s=[Fraction(r['SUSCEPTIBI']) for r in d];T=[];cuts={}
    for m in METALS:
        v=[Fraction(r[m]) for r in d]; o=sorted(range(N),key=lambda i:v[i],reverse=True)
        assert v[o[418]]>v[o[419]],'Ambiguous chemical cutoff';T.append(set(o[:419]));cuts[m]={'lowest_target':str(v[o[418]]),'highest_nontarget':str(v[o[419]])}
    U=set.union(*T);T.append(U);names=METALS+['D'];assert len(U)==946
    totals=[len(t) for t in T]; req=[(4*t+4)//5 for t in totals]; lower=max(req)
    # Remove low-multiplicity records first, preserving all constraints. This is only a witness search.
    W=set(U);h=totals.copy()
    for i in sorted(U,key=lambda i:(sum(i in t for t in T),Fraction(ids[i]))):
        if len(W)==lower:break
        b=[int(i in t) for t in T]
        if all(x-y>=q for x,y,q in zip(h,b,req)):
            W.remove(i);h=[x-y for x,y in zip(h,b)]
    assert len(W)==lower and h==[len(W&t) for t in T] and all(x>=q for x,q in zip(h,req)),(len(W),h)
    # Independent indicator sums for witness.
    assert h==[sum(int(i in t) for i in sorted(W)) for t in T]
    order=sorted(range(N),key=lambda i:(-s[i],Fraction(ids[i])))
    curves=[];prefix=set();pos=0
    while pos<N:
        end=pos+1
        while end<N and s[order[end]]==s[order[pos]]:end+=1
        E=set(order[pos:end]);a=[len(prefix&t) for t in T];b=[len(E&t) for t in T]
        for k in range(pos+1,end+1):
            take=k-pos;L=[x+max(0,take-len(E)+y) for x,y in zip(a,b)];H=[x+min(take,y) for x,y in zip(a,b)]
            curves.append({'k':k,'score':str(s[order[pos]]),'tie_size':len(E),'tie_take':take,**{f'{m}_lower':v for m,v in zip(names,L)},**{f'{m}_upper':v for m,v in zip(names,H)},'pass':int(all(x>=q for x,q in zip(L,req)))})
        prefix|=E;pos=end
    passes=[x['k'] for x in curves if x['pass']];k=passes[0];assert passes==list(range(k,N+1))
    # Different all-count algorithm: lower bounds from sorting within each score-tie group by each target flag.
    for j,t in enumerate(T):
        lo=sorted(range(N),key=lambda i:(-s[i],int(i in t),i));hi=sorted(range(N),key=lambda i:(-s[i],-int(i in t),i));l=u=0
        for a,b,r in zip(lo,hi,curves):
            l+=int(a in t);u+=int(b in t);assert (l,u)==(r[names[j]+'_lower'],r[names[j]+'_upper'])
    # Check existing source results before admitting new result.
    mean=[Fraction(419*t,N) for t in totals]
    parity=next(r['k'] for r in curves if all(r[m+'_lower']>=v for m,v in zip(names,mean)))
    assert parity==269 and [curves[300][m+'_lower'] for m in names]==[126,114,100,98,120,215]
    assert next(r['k'] for r in curves if r['D_lower']>=req[-1])==1386
    out.mkdir(parents=True,exist_ok=True)
    write_csv(out/'gemas_joint_witness.csv',['ID']+names,[{'ID':ids[i],**{m:int(i in t) for m,t in zip(names,T)}} for i in sorted(W,key=lambda i:Fraction(ids[i]))])
    write_csv(out/'gemas_joint_curves.csv',list(curves[0]),curves)
    write_csv(out/'gemas_joint_magnetic_list.csv',['ID','score']+names,[{'ID':ids[i],'score':d[i]['SUSCEPTIBI'],**{m:int(i in t) for m,t in zip(names,T)}} for i in order[:k]])
    summary={'N':N,'admission':dict(counts),'target_order':names,'totals':totals,'required':req,'chemical_cutoff_separation':cuts,'lower_bound':lower,'witness_size':len(W),'witness_hits':h,'magnetic_minimum':k,'previous_count':curves[k-2],'minimum_count':curves[k-1],'persistent_minimum':k,'gap':k-lower,'mean_parity_existing':parity,'hits_at_301':[curves[300][m+'_lower'] for m in names],'independent_curve_endpoint_checks':2*N*len(T),'witness_checks':len(T),'zero_chemical_boundary_ties':True}
    (out/'gemas_joint_summary.json').write_text(json.dumps(summary,indent=2)+'\n');return summary

def main():
    p=argparse.ArgumentParser();p.add_argument('input',type=Path);p.add_argument('output',type=Path);a=p.parse_args();t=time.perf_counter();rows=load(a.input);s=compute(rows,a.output)
    (a.output/'run_environment.json').write_text(json.dumps({'python':platform.python_version(),'platform':platform.platform(),'input_sha256':sha(a.input),'elapsed_seconds':time.perf_counter()-t},indent=2)+'\n');print(json.dumps(s,indent=2))
if __name__=='__main__':main()
