#!/usr/bin/env python3
"""Finite exact checks for the masked rectangle note. Python 3.10+ standard library."""
from itertools import product,combinations
from functools import lru_cache
from fractions import Fraction as F
from math import comb,prod
import json

def check(x, message):
    if not x:
        raise ValueError(message)

def parity(n):
    return n.bit_count() & 1

@lru_cache(None)
def cover(t,p):
    """Greedy covering of (nonzero t-bit differences)^p by linear cuts.
    Each bit represents a tuple of differences, in lexicographic order.
    """
    if not p:
        return ((),)
    q=1<<t
    base=range(1,q)
    candidates=[((),1)]
    width=1
    for _ in range(p):
        repeat={h:sum(1<<(width*(x-1)) for x in base if parity(h&x)) for h in base}
        candidates=[((h,)+key,repeat[h]*mask) for h in base for key,mask in candidates]
        width*=q-1
    missing=(1<<width)-1
    out=[]
    while missing:
        key,M=max(candidates,key=lambda row:(row[1]&missing).bit_count())
        check((M&missing).bit_count()*(q-1)**p >= missing.bit_count()*(q//2)**p,"greedy average")
        missing &= ~M
        out.append(key)
    check(len(out)<=2**p*(1+p*t),"cover size")
    # Check coverage anew without using bit positions or masks.
    for delta in product(base,repeat=p):
        check(any(all(parity(x&h) for x,h in zip(delta,key)) for key in out),"missing difference")
    return tuple(out)

def owner(a,b,H):
    return next(i for i,h in enumerate(H)
                if all(parity((x^y)&z) for x,y,z in zip(a,b,h)))


def indices(x):
    while x:
        b=x&-x
        yield b.bit_length()-1
        x ^= b

def xor_rows(X,x):
    out=0
    for j in indices(x):
        out^=X[j]
    return out

def project(X,cols):
    return [sum(((r>>c)&1)<<j for j,c in enumerate(cols)) for r in X]

def dot(A,B):
    return [xor_rows(B,row) for row in A]

def skeleton(P):
    n=len(P)
    basis={}
    for i,v in enumerate(P):
        while v:
            c=v.bit_length()-1
            if c in basis:
                v^=basis[c][1]
            else:
                basis[c]=(i,v)
                break
    J=sorted(basis)
    I=[basis[c][0] for c in J]
    r=len(I)
    A=project([P[i] for i in I],J)
    X=[1<<i for i in range(r)]
    for j in range(r):
        p=next(i for i in range(j,r) if A[i]>>j&1)
        for L in A,X:
            L[j],L[p]=L[p],L[j]
        for i in range(r):
            if i!=j and (A[i]>>j)&1:
                X[i]^=X[j]
                A[i]^=A[j]
    check(A==[1<<i for i in range(r)],"bad inverse")
    check(dot(project(P,J),dot(X,[P[i] for i in I]))==P,"skeleton")
    return I,J,X

def distance(u,v):
    return sum(x!=y for x,y in zip(u,v))

def cuts(q,p):
    H=cover(q.bit_length()-1,p)
    letters=range(q)
    for i,h in enumerate(H):
        for orientation in product((0,1),repeat=p):
            S=[tuple(x for x in letters if parity(x&r)==b) for r,b in zip(h,orientation)]
            T=[tuple(x for x in letters if parity(x&r)!=b) for r,b in zip(h,orientation)]
            yield i,H,S,T

def spatial():
    # One complete inner graph. Common anchor, distance 2; outer distance 1.
    q=4
    U=list(product(range(q),repeat=3))
    n=len(U)
    idx={u:i for i,u in enumerate(U)}
    P=[sum(1<<j for j,v in enumerate(U) if distance(u,v) in (0,2)) for u in U]
    I,J,C=skeleton(P)
    # Each column bit is an arbitrary independent source; all bases tested at once.
    unit=[1<<i for i in range(n)]
    neg=[0]*n
    counts=[[0]*n for _ in U]
    wrong=[0]*n
    G=[unit[i] for i in I]
    path=[]
    for a,b in combinations(range(3),2):
        c=3-a-b
        def label(x,y,z):
            l=[None]*3
            l[a],l[b],l[c]=x,y,z
            return idx[tuple(l)]
        for x,z,w in product(range(q),repeat=3):
            if x==w: continue
            for o,H,S,T in cuts(q,1):
                L=[label(x,i,z) for i in S[0]]
                R=[label(w,i,z) for i in T[0]]
                check(all(distance(U[i],U[j])!=2 for B in [L,R] for i,j in combinations(B,2)),"incompatible source or destination")
                M={}
                for j in R:
                    wrong[j]^=sum(1<<i for i in L)
                    M[j]=0
                    for i in L:
                        check(distance(U[i],U[j])==2,"cross edge")
                        if owner((U[i][b],),(U[j][b],),H)==o:
                            M[j]|=1<<i
                            counts[j][i]+=1
                    neg[j]^=M[j]
                    if j in I: G[I.index(j)]^=M[j]
                path.append((L,M))
    check(counts==[[int(distance(u,v)==2) for v in U] for u in U],"edge multiplicity")
    check(neg==[a^b for a,b in zip(P,unit)],"negative correction")
    check(G==[P[i] for i in I],"masked row-basis gather")
    Fmid=dot(C,G)
    out=neg[:]
    for j,a in zip(J,Fmid): out[j]^=a
    for L,M in path:
        for i in L:
            if i not in J: continue
            for j,row in M.items():
                if row>>i&1: out[j]^=Fmid[J.index(i)]
    check(out==unit,"masked basis scatter and identity")
    check(wrong!=neg,"unmasked negative control")
    # For two distinct queries, conjugate by label-dependent permutations on a
    # toy eight-address set and mix two independent row channels over F2.
    # This checks the logical address equality, not a tape implementation.
    def perm(i,j,u):
        return (u*(2*(i%4)+1)+i+3*j)%8
    def swap(j,u):
        b=((u>>j)^(u>>2))&1
        return u^(b<<j)^(b<<2)
    def apply(r):
        acc=[0]*(n*16)
        for j,(b0,b1) in enumerate([(3,2),(2,1)]):
            for w,mask in enumerate(r):
                for x in range(8):
                    z=perm(w,j,swap(j,x))
                    for v in indices(mask):
                        u=next(k for k in range(8) if perm(v,j,k)==z)
                        for h,b in enumerate([b0,b1]):
                            acc[16*w+2*x+h]^=b<<(16*v+2*u)
        return acc
    got=[a^b for a,b in zip(apply(P),apply(neg))]
    expected=[0]*len(got)
    for w,x,h in product(range(n),range(8),range(2)):
        for j,B in enumerate([(3,2),(2,1)]):
            expected[16*w+2*x+h]^= B[h]<<(16*w+2*swap(j,x))
    check(got==expected,"address/call mismatch")
    return dict(labels=n,rank=len(I),edges=sum(map(sum,counts)),rectangles=len(path),
                logical_operator_columns=len(got),unmasked_wrong_entries=sum((a^b).bit_count() for a,b in zip(wrong,neg)))

def joint():
    # d=4 inner supports: two fixed cross anchors, two jointly hashed positions.
    # Check all unequal ordered pairs on both hashed positions for q=8.
    q=8
    counts={}
    for o,H,S,T in cuts(q,2):
        for a,b in product(product(*S),product(*T)):
            counts[a,b]=counts.get((a,b),0)+int(owner(a,b,H)==o)
    check(len(counts)==(q*(q-1))**2 and set(counts.values())=={1},"joint coverage")
    check(all(x!=u and y!=v for (x,y),(u,v) in counts),"nonedge")
    return dict(ordered_pairs=len(counts),hashes=len(H),independent_prefixes=9)

def walsh():
    # Reconstruct the signed Walsh routing identity in the rational label ring.
    q,L=4,4
    U=list(product(range(q),repeat=L))
    n=len(U)
    idx={u:i for i,u in enumerate(U)}
    a=L//2
    poly=lambda d:prod(F(2*h-d,2*h) for h in range(1,a+1))
    coeff=[]
    for j in range(a+1):
        coeff.append(poly(L-j)-sum(comb(j,i)*c for i,c in enumerate(coeff)))
    A=[[F(0) for _ in U] for _ in U]
    charged=0
    for j,c in enumerate(coeff):
        for S in combinations(range(L),j):
            families={}
            for i,u in enumerate(U):
                families.setdefault(tuple(u[k] for k in S),[]).append(i)
            for family in families.values():
                charged+=1
                for i,jj in product(family,repeat=2): A[i][jj]+=c
    check(all(A[i][j]==poly(distance(u,v)) for i,u in enumerate(U) for j,v in enumerate(U)),"charged polynomial")
    free=0
    total=0
    hidden=0
    for d in range(1,L+1,2):
        for support in combinations(range(L),d):
            rest=[i for i in range(L) if i not in support]
            for fixed in product(range(q),repeat=L-d):
                def label(a):
                    l=[None]*L
                    for k,x in zip(support,a): l[k]=x
                    for k,x in zip(rest,fixed): l[k]=x
                    return idx[tuple(l)]
                for o,H,S,T in cuts(q,d):
                    free+=1
                    for x,y in product(product(*S),product(*T)):
                        i,j=label(x),label(y)
                        check((1+distance(U[i],U[j]))%2==0,"binary Gram cross")
                        if owner(x,y,H)==o:
                            A[i][j]-=poly(d)
                            total+=1
                        else: hidden+=1
    check(all(x==int(i==j) for i,row in enumerate(A) for j,x in enumerate(row)),"rational Walsh matrix")
    check(hidden>0,"overlap test inactive")
    return dict(labels=n,entries=n*n,charged_rectangles=charged,free_groups=free,
                owned_edges=total,suppressed_duplicates=hidden,coefficients=list(map(str,coeff)))

def gram():
    # Full inner distance-two / outer distance-two graph at q=4 around one fixed
    # source. Recompute geometric spans, sizes and exact degree via projection.
    q=4
    inner=list(product(range(q),repeat=3))
    neighbors=[i for i,v in enumerate(inner) if distance(inner[0],v)==2]
    columns=set()
    for a,b in combinations(range(3),2):
        for x,y in product(neighbors,repeat=2):
            v=[0]*3
            v[a]=x;v[b]=y
            columns.add(tuple(v))
    check(len(columns)==3*27**2,"outer neighbors")
    P={w[0] for w in columns if w[0]}
    check(len(P)==27,"feature projection")
    return dict(outer_neighbors=len(columns),independent_projected_differences=len(P))

def split_kernel():
    # L=1,q=4 gives Gram I, distinguished direction e_v.
    # Work with integer numerators over the common denominator 2^4.
    # Represent x,y,s,t as four-bit words. Each free group has two
    # coordinate directions at each endpoint. The two parts of the
    # exponent correspond to the two partial transforms.
    cover_groups=[]
    for o,H,S,T in cuts(4,1):
        first=sum(1<<w for w in T[0])
        second=15^first
        edges=[(v,w) for v in S[0] for w in T[0] if owner((v,),(w,),H)==o]
        check(all(not (first>>v&1) and not (second>>w&1) for v,w in edges),"kernel endpoint")
        cover_groups.append((first,second,edges))
    seen=0
    for x,y,s,t in product(range(16),repeat=4):
        direct=1-2*parity((x^s)&(t^y))
        # Each ordered block has its own common coordinates; the routing
        # coefficient is tested entrywise in that block.
        blocks=[direct]*16
        for first,second,edges in cover_groups:
            left=(1-2*parity(x&y))*(1-2*parity(x&t&first))*(1-2*parity(y&s&first))
            right=(1-2*parity(s&t))*(1-2*parity(x&t&second))*(1-2*parity(y&s&second))
            for v,w in edges:
                blocks[4*v+w]-=left*right
        check(blocks==[direct if i%5==0 else 0 for i in range(16)],"split normalized kernel")
        seen+=16
    return dict(kernel_block_entries=seen,common_denominator=16,free_groups=len(cover_groups))

def spectrum():
    # Verify the top multilinear coefficient for the period-T predictor
    # restricted to a Boolean subcube, in F4 = F2[w]/(w^2+w+1).
    periods=[]
    for h in range(1,12):
        T=1<<h
        for shift in range(3):
            total=0
            for j in range(T):
                if comb(T-1,j)%2:
                    total^=(1,2,3)[(j+shift)%3]
            check(total!=0,"collapsed predictor degree")
        periods.append(T)
    return dict(periods=periods,phases_per_period=3)

def shell():
    # Check the uniform extension at varying dyadic d by testing
    # each possible positive intersection size. Only the support-polynomial test.
    out=[]
    for a in (2,4,8,16,32):
        b=sum(comb(2*a-1,j) for j in range(a//2))
        c=comb(2*a-1,a)
        check(c**8>=b**8*2**a,"sphere inequality")
        for r in range(1,a+1):
            z=sum(comb(r,j) for j in range(a//2))%2
            check(z==int(r in (a//2,a)),"intersection polynomial")
        out.append(a)
    return out

def rational_rank(A):
    A=[list(map(F,row)) for row in A]
    if not A:
        return 0
    r=0
    for k in range(len(A[0])):
        p=next((i for i in range(r,len(A)) if A[i][k]),None)
        if p is None: continue
        A[p],A[r]=A[r],A[p]
        for i in range(r+1,len(A)):
            if A[i][k]:
                c=A[i][k]/A[r][k]
                for j in range(k,len(A[0])):
                    A[i][j]-=c*A[r][j]
        r+=1
    return r

def persistent():
    # The scalar multiple -4/b is immaterial for rational ranks.
    records=[]
    for s,a in [(3,2),(7,2),(3,4)]:
        U=list(product(range(s),repeat=a))
        n=len(U)
        T=[[int(all(x!=y for x,y in zip(u,v))) for v in U] for u in U]
        error=[[z-int(i==j)*(-1)**a for j,z in enumerate(row)] for i,row in enumerate(T)]
        defect=n-(s-1)**a
        err_rank=rational_rank(error)
        check(err_rank<=defect,"tensor defect rank")
        subsets=range(1<<n) if n==9 else [0,(1<<n)-1, sum(1<<i for i in range(n) if i%3!=0),
                                             sum(1<<i for i in range(n) if i%7!=0)]
        for mask in subsets:
            S=list(indices(mask))
            r=rational_rank([[T[i][j] for j in S] for i in S])
            check(r>=len(S)-defect,"restricted rank")
        records.append(dict(q=s+1,a=a,order=n,defect_bound=defect,
                            defect_rank=err_rank,principal_sections=len(subsets)))
    return records


def run():
    profiles=[]
    for t,p in [(2,2),(3,2),(4,2),(4,3),(5,2),(6,2),(8,1)]:
        profiles.append(dict(t=t,p=p,greedy=len(cover(t,p)),prefix=t**p))
    return dict(greedy=profiles,joint=joint(),spatial=spatial(),walsh=walsh(),projection=gram(),
                split=split_kernel(),spectrum=spectrum(),sphere_sizes=shell(),persistent=persistent())

if __name__=="__main__":
    print(json.dumps(run(),indent=2,sort_keys=True))
