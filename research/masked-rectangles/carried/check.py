"""Finite checks for carrying mixed corrections. CPython 3.10+, standard library."""
from itertools import combinations, product
from collections import defaultdict
from math import comb
from functools import lru_cache
import json

def require(test, msg):
    if not test:
        raise ValueError(msg)

# A channel is a matrix unit (output, input) on the smaller/larger orbit
# or (2,2) on fixed points. A tuple represents a sum of units.
U, L, E, UL, LU = (0,0), (1,1), (2,2), (0,1), (1,0)
units = (U,L,E,UL,LU)
I, Q = (U,L,E), (UL,LU,E)
def mul(a,b):
    return (a[0],b[1]) if a[1] == b[0] else None

# The all-basis circuit uses three binary letter positions (one inner
# selector), two queried ternary pairs and one toy ternary reserve.
# A Python integer packs the coefficients of every independent input.
V=range(8)
M=range(2)
addr=list(product(range(3),repeat=5))
idx={v:i for i,v in enumerate(addr)}
n=len(addr)
coordinates=range(n)
def pair(z,j):
    a,b=z[1+j],z[3+j]
    return 2 if a==b else int(a>b)

@lru_cache(None)
def positions(j,unit):
    pairs=[]
    for x,z in enumerate(addr):
        a,b=unit
        if pair(z,j)!=b:
            continue
        y=list(z)
        if a!=b: y[1+j],y[3+j]=y[3+j],y[1+j]
        pairs.append((idx[tuple(y)],x))
    return pairs

@lru_cache(None)
def layout(j,v):
    # Invertible toy permutations, intentionally depending on the label.
    # This fixture checks the identities and does not claim the B2 charge.
    out=[]
    for z in addr:
        y=list(z)
        y[1+j]=(y[1+j]+(v%3)*y[0])%3
        y[3+j]=(y[3+j]+(v//3)*y[0])%3
        y[0]=(y[0]+(1+v%2)*y[1+j]+(v//2)*y[3+j])%3
        out.append(idx[tuple(y)])
    require(sorted(out)==list(coordinates),'layout not bijective')
    return out

def move(x,j,v,back=False):
    p=layout(j,v)
    if back: return [x[i] for i in p]
    y=[0]*n
    for i,k in enumerate(p): y[k]=x[i]
    return y

def act(x,j,op):
    if op==I: return x
    y=[0]*n
    for a in op:
        for k,i in positions(j,a): y[k]^=x[i]
    return y

def plus(x,y):
    for i,a in enumerate(y): x[i]^=a

def acc(d,k,y):
    if k in d: plus(d[k],y)
    else: d[k]=y.copy()

def add(x,y):
    z={k:v.copy() for k,v in x.items()}
    for k,v in y.items(): acc(z,k,v)
    return z

def mismatch(x,y):
    null=[0]*n
    return sum((i^j).bit_count() for k in set(x)|set(y)
               for i,j in zip(x.get(k,null),y.get(k,null)))

# P = sum over the three choices of the one fixed bit. Group is (pos,bit).
fibres={(pos,b):tuple(v for v in V if ((v>>pos)&1)==b)
        for pos in range(3) for b in (0,1)}
def encode(data):
    out={}
    for (v,r),x in data.items():
        for j,a in product(M,units):
            y=move(act(x,j,(a,)),j,v)
            for s,vs in fibres.items():
                if v in vs: acc(out,(s,j,a,r),y)
    return out

def decode(h):
    out={}
    for (s,j,a,r),x in h.items():
        for v in fibres[s]: acc(out,(v,r),act(move(x,j,v,True),j,(a,)))
    return out

def bridge(h):
    # Contract G H one intermediate label at a time. Never allocate a
    # label-indexed intermediate array. Uses intersection of the two fibres.
    out={}
    for (s,k,a,r),x in h.items():
        for v in fibres[s]:
            tmp=act(move(x,k,v,True),k,(a,))
            for j,b in product(M,units):
                q=move(act(tmp,j,(b,)),j,v)
                for t,vs in fibres.items():
                    if v in vs: acc(out,(t,j,b,r),q)
    return out

# A term is (input row, output row, local op 0, local op 1).
# Q is distinguished as a single routed term. Other terms are comparisons.
def ordinary(data,gate):
    out={}
    for i,r,*ops in gate:
        for (v,t),x in data.items():
            if t==i: acc(out,(v,r),act(act(x,0,ops[0]),1,ops[1]))
    return out

def bulk(data,gate):
    fixed=[term for term in gate if Q not in term[2:]]
    out=ordinary(data,fixed)
    for i,r,*ops in gate:
        if Q not in ops: continue
        j=ops.index(Q)
        require(ops[1-j]==I,'only single swaps are routed')
        for (v,t),x in data.items():
            if t!=i: continue
            y=move(x,j,v)
            for w in V:
                if (w^v).bit_count()==2:
                    acc(out,(w,r),act(move(y,j,w,True),j,Q))
    return out

def left_lift(bank,gate):
    out={}
    for i,r,*ops in gate:
        for (s,j,a,t),x in bank.items():
            if t!=i: continue
            z=act(x,1-j,ops[1-j])
            for u in ops[j]:
                b=mul(u,a)
                if b is None: continue
                acc(out,(s,j,b,r),z)
    return out

def right_lift(bank,gate):
    out={}
    for (s,j,b,t),x in bank.items():
        for i,r,*ops in gate:
            if t!=i: continue
            y=act(x,1-j,ops[1-j])
            for a,u in product(units,ops[j]):
                if mul(a,u)==b: acc(out,(s,j,a,r),y)
    return out

def inject(bank,gate):
    out={}
    for i,r,*ops in gate:
        if Q not in ops: continue
        j=ops.index(Q)
        for (s,k,a,t),x in bank.items():
            if i==t and j==k and a in I:
                for b in Q: acc(out,(s,j,b,r),x)
    return out

def count(x):
    return sum(z.bit_count() for v in x.values() for z in v)

def stream_test():
    for v,w in product(V,repeat=2):
        require(sum(v in f and w in f for f in fibres.values())%2==
                int((v^w).bit_count() in (0,2)),'scalar incidence')
    data={(v,r):[1<<((2*v+r)*n+i) for i in coordinates] for v,r in product(V,M)}
    # Three noncommuting layers and a nested branch. The branch enters
    # through a two-to-one row map, uses a comparison lookup, then rejoins.
    a=[(0,0,I,I),(1,1,I,I),(1,0,Q,I),(1,0,(L,),I),(0,1,I,Q),
       (0,1,I,(U,))]
    b=[(0,1,Q,I),(1,0,I,I),(1,1,I,Q),(0,0,(U,),(L,)),(1,0,(E,),(E,))]
    shrink=[(0,0,I,I),(1,0,I,I)]
    c=[(0,0,Q,I),(0,0,I,Q),(0,0,(L,),I)]
    table=[(0,0,(i,),(j,)) for i,j in product(I,I) if i!=j or i==E]
    expand=[(0,0,I,I),(0,1,I,I)]
    noncomm=mismatch(ordinary(ordinary(data,a),b),ordinary(ordinary(data,b),a))
    require(noncomm>0,'commuting fixture')
    log=[]
    def step(state,gate):
        x,y,g,h,stale,bad_h=state
        xx=ordinary(x,gate)
        yy=bulk(y,gate)
        u=inject(g,gate)
        hh=add(left_lift(h,gate),u)
        feedback=bridge(u)
        gg=add(right_lift(g,gate),feedback)
        # Negative control tracks the bulk syndromes without feedback.
        wrong=right_lift(stale,gate)
        require(mismatch(feedback,encode(decode(u)))==0,'bridge')
        require(mismatch(gg,encode(yy))==0,'incorrect carried gather')
        require(mismatch(xx,add(yy,decode(hh)))==0,'incorrect carried scatter')
        log.append([count(feedback),mismatch(gg,wrong),mismatch(xx,yy)])
        return xx,yy,gg,hh,wrong,add(left_lift(bad_h,gate),inject(stale,gate))
    g0=encode(data)
    y=step((data,data,g0,{},g0,{}),a)
    child=step(step(step(step(y,shrink),c),table),expand)
    y=tuple(add(p,q) for p,q in zip(y,child))
    y=step(step(y,b),a)
    require(log[-1][1]>0 and log[-1][2]>0,'vacuous negative control')
    require(count(y[0])>0,'empty result')
    bad=mismatch(y[0],add(y[1],decode(y[5])))
    require(bad>0,'missing bridge not detected')
    return dict(basis_columns=2*8*n,gates=len(log),noncommuting_entries=noncomm,
                feedback_ones=[a for a,b,c in log],stale_syndrome_errors=log[-1][1],
                errors_without_feedback=bad,errors_without_final_decode=log[-1][2],decoded_errors=0)

def free_sets(d):
    h=2*d-1
    inn=list(combinations(range(h),d))
    for rows in combinations(range(h),d):
        for sets in product(inn,repeat=d):
            yield {i*h+k for i,J in zip(rows,sets) for k in J}

def simultaneous(S,T,d):
    # Alternating who receives the extra digit at a common word.
    h=2*d-1
    z=set()
    turn=0
    for i in range(h):
        word=set(range(i*h,i*h+h))
        a,b=sorted(S&word),sorted(T&word)
        if a and b:
            r=d//2-turn
            z.update(a[:r]); z.update(b[:d-1-r])
            turn^=1
        else: z.update((a or b)[:d-1])
        z.update(sorted(word-z)[:d-1-len(word&z)])
    return z

def geometry():
    d=2
    sets=list(free_sets(d))
    def k(v,w):
        return sum((((v^w)>>(3*i))&7).bit_count()==2 for i in range(3))
    def good(v,w):
        dist=[(((v^w)>>(3*i))&7).bit_count() for i in range(3)]
        return all(i in (0,2) for i in dist) and dist.count(2) in (0,2)
    def bits(S):
        return sum(1<<i for i in S)
    masks=[bits(a) for a in sets]
    for x in range(512):
        require(sum(x&s==x for s in masks)%2==good(x,0),'P expansion')
    A={0,3,6};B={1,4,7}
    for S in sets:
        require(max(len(S&A),len(S&B))>=1,'endpoints')
    checks=0
    for S,T in product(sets,repeat=2):
        z=simultaneous(S,T,d)
        require(min(len(z&S),len(z&T))>=1,'balanced split')
        values=[x for x in range(512) if x&bits(z)==x]
        require(len(values)==8 and all(k(0,x)==0 for x in values),'same side')
        for W in (S,T):
            # Number of projected data streams summed over the whole partition.
            pairs={(v&~bits(z),v&~bits(W)) for v in range(512)}
            require(len(pairs)==512//2**len(z&W),'incidence')
        checks+=1
    # Larger distances. Only intersection patterns per word matter.
    large=0
    for d in (4,8,16,32):
        h=2*d-1
        S={i*h+j for i in range(d) for j in range(d)}
        for c in range(1,d+1):
            for offset in range(d):
                T={i*h+(j+offset)%h for i in range(d-c,2*d-c) for j in range(d)}
                z=simultaneous(S,T,d)
                require(min(len(z&S),len(z&T))>=d*(d-1)//2,'incidence at scale')
                cells=[0]*h
                for j in z: cells[j//h]+=1
                require(max(cells)<=d-1,'free slots')
                large+=1
    return dict(labels=512,monomials=len(sets),support_pairs=checks,
                larger_splits=large)

def dyadic():
    # Explicit basis check of the common-order lemma for d=q=2.
    # Work modulo 9. Lists store formal basis columns, in order.
    mod=9
    half=5
    h=3
    n0=8
    width=2+h*n0
    D=2*width
    def unit(i): return tuple(int(j==i) for j in range(D))
    def addv(x,y,c=1): return tuple((s+c*t)%mod for s,t in zip(x,y))
    def scale(a,x): return tuple(a*s%mod for s in x)
    def feature(i,v): return 2+8*i+((v>>(3*i))&7)
    def frame(v):
        e=unit(0)
        z=unit(1)
        for i in range(h): z=addv(z,unit(feature(i,v)))
        return scale(half,addv(e,z)),scale(half,addv(e,z,-1))
    @lru_cache(None)
    def pair(x,y):
        t=sum(x[i]*y[i+width]+x[i+width]*y[i] for i in range(width))
        t+=2*(x[0]*y[0]+x[1]*y[1])
        for i in range(h):
            for a,b in product(range(8),repeat=2):
                if (a^b).bit_count()==2: t-=2*x[2+8*i+a]*y[2+8*i+b]
        return t%mod
    def project(c,x,y):
        return addv(addv(c,x,-pair(c,x)),y,-pair(c,y))
    # For each of three choices of free position in each word, take the
    # zero-base cell. XOR translations permute the paired features.
    tested=0
    for free in product(range(3),repeat=3):
        pivots=[2+8*i+(1<<j) for i,j in enumerate(free)]
        stars=[addv(unit(p),unit(2+8*i),-1) for i,p in enumerate(pivots)]
        cset=[unit(i) for i in range(2,D) if i not in pivots]
        for signs in product(range(2),repeat=3):
            v=sum(b<<(3*i+j) for i,(b,j) in enumerate(zip(signs,free)))
            x,y=frame(v)
            delta=tuple(sum(b*st[j] for st,b in zip(stars,signs))%mod for j in range(D))
            x0,y0=frame(0)
            require(x==addv(x0,delta,half) and y==addv(y0,delta,-half),'reference')
            require(all(project(s,x,y)==s for s in stars),'star projection')
            require((pair(x,x),pair(x,y),pair(y,y))==(1,0,1),'orthonormal')
            for c in cset:
                # Every projected early column is c plus main and late stars.
                u,w=pair(c,x),pair(c,y)
                lift=addv(addv(addv(c,x0,-u),y0,-w),delta,half*(w-u))
                require(lift==project(c,x,y),'early column lift')
            tested+=1
    return dict(modulus=mod,ambient_dimension=D,frames=tested,
                early_columns_per_frame=len(cset))

def asymptotic():
    # Integer ceil-log and conservative exponents only. No timings implied.
    rows=[]
    for d in (4,8,16,32,64,128):
        u=d**3
        t=8*d
        h=2*d-1
        b=d*(d-1)//2
        logK=(comb(h,d)**(d+1)-1).bit_length()
        logD=(2*(2+h*(1<<(t*h)))-1).bit_length()
        # Upper exponents of raw bank size, one bridge and one endpoint's
        # compressed conversions, before the constant of the layout lemma.
        bank=3+u+logK-t*d*d
        bridge=6+2*u+2*logK+logD-t*b
        end=3+u+logK+logD-t*b
        require(bank<0,'bank')
        if d>=32: require(bridge < 0 and end < 0,'profile')
        rows.append(dict(d=d,log_m=u,bank=bank,bridge=bridge,endpoint_tail=end))
    return rows

def cut_test():
    def indices(mask):
        return (i for i in range(mask.bit_length()) if mask & (1<<i))
    # A two-row fixture for random address restriction. Every gate before
    # and after the displacement may mix both labels at the same address.
    s=5
    xy=list(product(range(s),repeat=2))
    good=[z for z in xy if z[0]<z[1]]
    key={z:i for i,z in enumerate(good)}
    changes=[(a,b) for a,b in product((1,2,3),repeat=2) if a!=b]
    def rank(values):
        basis={}
        for x in values:
            while x:
                i=x.bit_length()
                if i not in basis:
                    basis[i]=x
                    break
                x^=basis[i]
        return len(basis)
    def mix(A,X):
        return [((X[0] if p&1 else 0)^(X[1] if p&2 else 0)) for p in A]
    total=0
    best=0
    for mode in range(6):
        streams={z:[1<<(2*i),1<<(2*i+1)] for i,z in enumerate(good)}
        y=defaultdict(lambda:[0,0])
        edges=[]
        for i,(a,b) in enumerate(good):
            rows=mix(changes[(mode+i)%6],streams[a,b])
            for slot,delta in enumerate([2,3]):
                t=((a+delta)%s,(b-delta)%s)
                y[t][slot]^=rows[slot]
                if t[::-1] in key: edges.append((i,key[t[::-1]]))
        residual=[]
        for i,z in enumerate(good):
            res=mix(changes[(2*i+mode+1)%6],y[z[::-1]])
            residual.extend(x^v for x,v in zip(res,streams[z]))
        full=rank(residual)
        same=sum(i==j for i,j in edges)
        for mask in range(1<<len(good)):
            cols=sum(3<<(2*i) for i in indices(mask))
            minor=rank([residual[i]&cols for i in indices(cols)])
            contacts=sum(((mask>>i)&(mask>>j)&1) for i,j in edges)
            lower=cols.bit_count()-contacts
            require(full>=minor>=lower,'address minor')
            total+=1
            best=max(best,lower)
        # The mean uses Bernoulli probabilities 1/2 and 1/4.
        require(4*full>=4*len(good)-len(edges)-same,'mean bound')
    require(0<same<len(edges) and best>0,'degenerate edges')
    return dict(orientation_size=len(good),trials=total,equal_address_edges=same,
                surviving_edges=len(edges),largest_rank_witness=best)

def predictor():
    # In F4 = F2[w]/(w^2+w+1), 1,w,w^2 are represented by 1,2,3.
    periods=[]
    for i in range(1,12):
        T=1<<i
        weights=[comb(T-1,j)%2 for j in range(T)]
        require(all(weights),'binomial parity')
        for delta in range(T):
            total=0
            for j in range(T):
                total^=(1,2,3)[((delta+j)%T)%3]
            require(total!=0,'predictor top coefficient')
        periods.append(T)
    # The singular polynomial outer product has a nonsingular XY coefficient.
    def outer(x,y): return (x*y,y*y,x*x,x*y)
    z=[outer(x,y) for x,y in product(range(2),repeat=2)]
    require(all(a*d==b*c for a,b,c,d in z),'outer product rank')
    require([sum(col)%2 for col in zip(*z)]==[1,0,0,1],'square-free coefficient')
    return dict(periods=periods,offsets=sum(periods),outer_product_control=True)

if __name__=='__main__':
    print(json.dumps(dict(circuit=stream_test(),geometry=geometry(),
                          dyadic=dyadic(),bounds=asymptotic(),cut=cut_test(),
                          predictor=predictor()),indent=2,sort_keys=True))
