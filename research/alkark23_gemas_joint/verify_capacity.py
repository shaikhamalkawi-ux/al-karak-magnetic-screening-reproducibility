"""Independent enumeration of positive certificate and capacity bounds for small frames.
Each unseen panel has one of four binary vectors. Test completion semantics, not the formula implementation.
"""
from itertools import product
from fractions import Fraction
import json
from pathlib import Path

def ceil(x):return -((-x.numerator)//x.denominator)
def main():
  states=prefixes=capacity=0
  for A in range(4):
    for h1,h2 in product(range(A+1),repeat=2):
      h=min(h1,h2)
      for u in range(5):
        if A+u==0:continue
        completions=list(product(range(4),repeat=u))
        # For all complete sequences, compute actual hit totals and every possible prefix.
        for p in (Fraction(1,2),Fraction(2,3),Fraction(4,5),Fraction(1)):
          def outcome(seq,q):
            acquired=[h1+sum(x&1 for x in seq[:q]),h2+sum((x>>1)&1 for x in seq[:q])]
            unobs=u-q
            # Literal enumerate remaining possibilities; use full sequence space via suffix count grid.
            pos=all(a>0 and all(Fraction(a,a+z)>=p for z in range(unobs+1)) for a in acquired)
            resolved=all((a>0 and all(Fraction(a,a+z)>=p for z in range(unobs+1))) or (a==0 and unobs==0) for a in acquired)
            return pos,resolved
          b=None;w=None
          for q in range(u+1):
            a=[outcome(x,q) for x in completions];prefixes+=len(a)
            if b is None and any(x[0] for x in a):b=q
            if w is None and all(x[1] for x in a):w=q
            if q==0:assert a[0][0]==(h>0 and (1-p)*h>=p*u)
          B=None if h+u==0 else max(0,ceil(p*u-(1-p)*h),int(h==0));W=max(0,u-int((1-p)*h/p))
          assert (b,w)==(B,W)
          for Q in range(u+1):
            assert (b is not None and b<=Q)==(B is not None and B<=Q)
            assert (w<=Q)==(W<=Q);capacity+=2
          states+=1
  result={'states':states,'completion_prefix_evaluations':prefixes,'capacity_comparisons':capacity,'status':'PASS','scope':'two-metal fixed binary indicators, all unseen vectors, small synthetic frames; no historical replay'}
  print(json.dumps(result,indent=2));Path('capacity_QA.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':main()
