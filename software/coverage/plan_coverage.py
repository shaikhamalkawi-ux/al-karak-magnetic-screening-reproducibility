"""Exact finite-frame coverage capacity. No hidden chemistry used.
Input JSON: groups=[{group,n,cap,measured}], observed_hits=[one count per declared metal], target_percent (1..100).
Each measured panel supplies all declared flags. Optional calibration_records counts disjoint, already acquired calibration panels; the caller must verify disjointness. D need not be input: its count is at least each metal count.
"""
import json,sys

def integer(v):return type(v) is int

def plan(d):
    if not isinstance(d,dict):raise ValueError('JSON object required')
    p=d.get('target_percent',80);groups=d.get('groups');h=d.get('observed_hits')
    if not integer(p) or not 1<=p<=100:raise ValueError('target_percent must be an integer 1..100')
    if not isinstance(groups,list) or not groups:raise ValueError('nonempty groups required')
    names=set();N=A=Q=0;slots=[]
    for g in groups:
        z=g['group'];n=g['n'];c=g['cap'];a=g['measured']
        if not isinstance(z,str) or not z or z in names:raise ValueError('unique nonempty group labels required')
        if not all(integer(v) for v in (n,c,a)) or not 0<=a<=min(c,n) or not 0<=c<=n:raise ValueError('require 0 <= measured <= cap <= n')
        names.add(z);N+=n;A+=a;q=c-a;Q+=q;slots.append(dict(group=z,unknown=n-a,available=q))
    if not N:raise ValueError('nonempty frame required')
    if not isinstance(h,list) or not h or not all(integer(v) and 0<=v<=A for v in h):raise ValueError('nonempty integer observed counts in 0..measured required')
    calibration=d.get('calibration_records',0)
    if not integer(calibration) or calibration<0:raise ValueError('calibration_records must be a nonnegative count of disjoint panels')
    u=N-A;m=min(h);best=None if u==0 and m==0 else max(0,(p*u-(100-p)*m+99)//100,int(m==0));worst=max(0,u-((100-p)*m)//p)
    passes=[v>0 and 100*v>=p*(v+u) for v in h];absent=[v==0 and u==0 for v in h]
    return dict(target_percent=p,declared_metal_count=len(h),calibration_records=calibration,all_in_acquired=calibration+A,all_in_at_best_case=None if best is None else calibration+A+best,all_in_at_worst_case_resolution=calibration+A+worst,all_in_at_executed_cap=calibration+A+Q,frame=N,measured=A,unmeasured=u,remaining_capacity=Q,minimum_observed_metal_count=m,lower_recovery_fractions=[f'{v}/{v+u}' if v+u else None for v in h],per_metal_certified=passes,per_metal_absence=absent,joint_positive_certificate=all(passes),best_case_additional_for_joint_positive=best,worst_case_additional_for_each_pass_or_absence=worst,positive_certificate_possible_under_cap=best is not None and best<=Q,worst_case_resolution_under_cap=worst<=Q,minimum_added_total_cap_slots_best_case=None if best is None else max(0,best-Q),minimum_added_total_cap_slots_worst_case=max(0,worst-Q),group_capacity=slots,scope='fixed binary flags; arbitrary unseen flags; counts of distinct panels, not monetary cost, safety or calibrated probability; best case is not a prediction; worst case allows certified absence. Ledger assumes disjoint calibration and evaluation panels and no repeated panel counts. Counts at best/worst cases need additional cap slots if indicated.')
if __name__=='__main__':
    try:print(json.dumps(plan(json.load(open(sys.argv[1]))),indent=2))
    except (ValueError,KeyError,TypeError,IndexError) as e:raise SystemExit(f'Invalid input: {e}')
