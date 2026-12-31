"""Exact dispatch test with fractional rates, including non-consecutive outages."""
from itertools import combinations
from fractions import Fraction as Q

def check(m,k,off,announced):
    per_car=Q(k*(m-1))
    cap=Q(k) if announced else Q(k)+Q((m-1)*(k-1),m)
    for group in range(m):
        first=True
        local=Q(1)
        slots=range(group*k,group*k+k)
        if announced:
            count=sum(i not in off for i in slots)
        for t in slots:
            if t in off:
                continue
            # Without announcement the dispatch uses only past and current status.
            rate=Q(1,count) if announced else Q(int(first))
            first=False
            long=min(per_car,Q(1),(cap-k*rate)/(k-1))
            if not (0<=rate<=1 and 0<=long<=1 and k*rate+(k-1)*long<=cap):
                raise ValueError((m,k,off,t,rate,long))
            local-=rate
            per_car-=long
        if local: raise ValueError((m,k,off,group,local))
    if per_car: raise ValueError((m,k,off,per_car))

if __name__=='__main__':
    total=0
    for m in range(2,7):
        for k in range(2,5):
            for failures in range(k):
                for off in combinations(range(m*k),failures):
                    for known in (True,False):
                        check(m,k,off,known)
                    total+=1
            lower=Q(k)+Q((m-1)*(k-1),m)
            if m*(lower-k)+(m-1)*(k-1)**2 != k*(k-1)*(m-1):
                raise ValueError((m,k))
    if total != 5250:
        raise ValueError(("unexpected scenario count", total))
    print("PASS:",total,"outage scenarios,",total*2,"schedules")
