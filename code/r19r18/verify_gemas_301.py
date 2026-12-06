from zipfile import ZipFile
from pathlib import Path
from fractions import Fraction
from functools import lru_cache
from math import comb
import csv,io,itertools,json
import sys, hashlib
# Public data-loader adaptation of the exact R19R18 calculation. All arithmetic below is unchanged.
root=Path(__file__).resolve().parents[2]
p=Path(sys.argv[1]) if len(sys.argv)>1 else root/'data/gemas/GEMAS_Ap_source_rows.csv'
assert hashlib.sha256(p.read_bytes()).hexdigest()=='620f6fb9194e8194391b24bcd377e27c68a08bdd3ed8d933d31529cea16c04cc'
d=[r for r in csv.DictReader(io.StringIO(p.read_text(encoding='utf-8'))) if r['admission']=='PRIMARY']
N=len(d);b=419;names=['MN','CU','NI','ZN','PB'];assert N==2097
T=[set(sorted(range(N),key=lambda i:Fraction(d[i][m]),reverse=True)[:419]) for m in names]
for m,t in zip(names,T):assert min(Fraction(d[i][m]) for i in t)>max(Fraction(d[i][m]) for i in set(range(N))-t)
T.append(set.union(*T));names+=['D'];assert len(T[-1])==946
score=[Fraction(r['SUSCEPTIBI']) for r in d];order=sorted(range(N),key=lambda i:score[i],reverse=True)
@lru_cache(maxsize=None)
def C(n,k):return comb(n,k) if 0<=k<=n else 0
D=C(N,b)
def pair(n,b,a,c,v,lx,ly):
 # Disjoint 2x2 category counts: both, A only, B only, neither.
 ans=0
 for x in range(max(lx,b-(n-a),0),min(a,b)+1):
  s=b-x;mn=max(0,s-(n-a-(c-v)));mx=min(c-v,s)
  suffix=[0]*(mx+2)
  for w in range(mx,mn-1,-1):suffix[w]=suffix[w+1]+C(c-v,w)*C(n-a-c+v,s-w)
  for z in range(max(0,x-(a-v)),min(v,x)+1):
   w=max(mn,ly-z)
   if w<=mx:ans+=C(v,z)*C(a-v,x-z)*suffix[w]
 return ans
checks=0
for n in range(2,8):
 A=set(range(n//2));B=set(range(0,n,2));a,c,v=len(A),len(B),len(A&B)
 for s in range(n+1):
  ss=[set(z) for z in itertools.combinations(range(n),s)]
  for l in range(s+2):
   for r in range(s+2):
    assert pair(n,s,a,c,v,l,r)==sum(len(z&A)>=l and len(z&B)>=r for z in ss);checks+=1
res={'small_exhaustive_checks':checks,'denominator':str(D),'boundaries':{}}
for k in [300,301]:
 t=score[order[k-1]];f={i for i in range(N) if score[i]>t};e={i for i in range(N) if score[i]==t};r=k-len(f)
 L=[len(f&a)+max(0,r-len(e-a)) for a in T];U=[len(f&a)+min(r,len(e&a)) for a in T];assert L==U
 pm=[sum(C(len(a),x)*C(N-len(a),b-x) for x in range(l,min(len(a),b)+1)) for a,l in zip(T,L)]
 P={}
 for i,j in itertools.combinations(range(6),2):
  p=pair(N,b,len(T[i]),len(T[j]),len(T[i]&T[j]),L[i],L[j]);p2=pair(N,b,len(T[j]),len(T[i]),len(T[i]&T[j]),L[j],L[i]);assert p==p2;P[i,j]=p
 used={0};edges=[];w=0
 while len(used)<6:
  a,i,j=max((P[tuple(sorted((i,j)))],i,j) for i in used for j in set(range(6))-used);used.add(j);edges.append([names[i],names[j]]);w+=a
 lb,i,j=max((pm[i]+pm[j]-p,i,j) for (i,j),p in P.items());ub=sum(pm)-w
 assert (20*lb>D) if k==300 else (20*ub<D)
 res['boundaries'][str(k)]={'hits':L,'lower_pair':[names[i],names[j]],'lower_exact':str(Fraction(lb,D)),'upper_exact':str(Fraction(ub,D)),'lower':float(Fraction(lb,D)),'upper':float(Fraction(ub,D)),'marginal_max':float(Fraction(max(pm),D)),'marginal_sum':float(Fraction(sum(pm),D)),'tree':edges,'all_pair_transpose_checks':len(P)}
 print(k,L,float(Fraction(lb,D)),float(Fraction(ub,D)),names[i],names[j],edges,flush=True)
Path(sys.argv[2] if len(sys.argv)>2 else 'gemas_pair_exact.json').write_text(json.dumps(res,indent=2))
print('exhaustive checks',checks)
