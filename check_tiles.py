"""Exact rational certificate for the 3840 x 2160 example. Python 3.10+."""
from fractions import Fraction as Q
from itertools import combinations, combinations_with_replacement

def require(test):
    if not test:
        raise ArithmeticError("failed certificate")

def check_layout(rows, alignment, side_limit=None):
    # Each row has a core height and its list of core widths.
    source = 0
    rectangles = []
    y = 0
    for height, widths in rows:
        x = 0
        for width in widths:
            iw, ih = width + 96, height + 96
            require(width > 0 and height > 0)
            require(iw * ih <= 1024**2)
            if side_limit is not None:
                require(max(iw, ih) <= side_limit)
            require(all(v % alignment == 0 for v in [x, y, iw, ih]))
            require(0 <= x < x + iw <= 3840 and 0 <= y < y + ih <= 2160)
            l = 0 if x == 0 else x + 48
            r = 3840 if x + iw == 3840 else x + iw - 48
            t = 0 if y == 0 else y + 48
            b = 2160 if y + ih == 2160 else y + ih - 48
            rectangles.append((l, t, r, b))
            source += iw * ih
            x += width
        require(x == 3744)
        y += height
    require(y == 2064)
    require(sum((r-l)*(b-t) for l,t,r,b in rectangles)==3840*2160)
    for (l,t,r,b),(ll,tt,rr,bb) in combinations(rectangles, 2):
        require(max(l,ll)>=min(r,rr) or max(t,tt)>=min(b,bb))
    return len(rectangles),source

def bounds():
    W, H, p, B = 468, 258, 12, 16384
    target = W * H
    require(8*116**2 < target <= 9*116**2)
    need = target - 8*116**2
    def f(x):
        return B // (x + p) - p
    feasible = [i for i in range(1,W+1) if i*f(i)>=need]
    require((need, min(feasible),max(feasible))==(13096,69,190))
    # Each column has two or more incident tiles. Heights are integral.
    L = min(Q(1,f(i))+Q(1,f(j)) for i in feasible for j in feasible if i+j>=H)
    require(L==Q(1,115)+Q(1,95))
    # Jensen bound for 3 tiles. 4 tiles cannot fit in a partition, but
    # covers can have arbitrary multiplicity. 4/190 also suffices for them.
    M = Q(3*(86+p), B-p*(86+p))
    require(4*69>H and Q(4,190)>M>L)
    require((W-69)*L+69*M>9)
    # A tile of a specified width is incident to exactly that many units
    # of columns in the inner rectangle, regardless of overlap.
    allowed = []
    for x in feasible:
        by_width = Q(1,x) + Q(1, f(H-f(x)))
        if (W-x)*L+x*min(by_width,M) <= 9:
            allowed.append(x)
    require(allowed==[91,93,94,95,97,100,103,104,105,108,112,115,118,121])
    low = min(f(x) for x in allowed)
    require(low==111 and 3*max(allowed)<W)
    def top(n):
        vals = ((sum(x*f(x) for x in row)-low*(sum(row)-W),row)
                for row in combinations_with_replacement(allowed,n) if sum(row)>=W)
        return max(vals)
    upper4,upper5=top(4),top(5)
    require(upper4[0]==53733 and upper5[0]==66938)
    require(upper4[0]+upper5[0]<target)
    print("Column bounds L, M:",L,M)
    print("Surviving widths:",allowed)
    print("4/5 boundary coverage limits:",upper4,upper5)
    print("Missing core cells:",target-upper4[0]-upper5[0])

if __name__=="__main__":
    q=check_layout([(688,[752,752,752,744,744])]*3,8,side_limit=1024)
    require(len(range(0,3744,928))*len(range(0,2064,928))==15)
    a=check_layout([(920,[936]*4),(1144,[748,749,749,749,749])],1)
    b=check_layout([(1032,[752,752,752,744,744])]*2,8)
    require(q==(15,9934848) and a==(9,9431808) and b==(10,9529344))
    print("Grid, integer, aligned (count, input pixels):",q,a,b)
    bounds()
    print("PASS")
