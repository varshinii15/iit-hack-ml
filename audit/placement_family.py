"""Solves the organisers' seating, scheduling, direction and family puzzles from the question text alone."""
import json,re,itertools,sys,multiprocessing as mp
from collections import Counter,defaultdict
K={w:i+1 for i,w in enumerate("one two three four five six seven eight nine".split())}
K.update({w:i+1 for i,w in enumerate("first second third fourth fifth sixth seventh eighth ninth".split())}); K["immediately"]=1; K["no"]=0
DAYS="Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split()
class U(Exception):pass
def num(s): return int(s) if s.isdigit() else K[s]
def seating(q):
    head,body=q.split("\n",1); circ="circular" in head or "round table" in head
    m=re.search(r"\w+ (?:students|colleagues|friends), (.*?), (?:sit|are sitting)",head) or U
    if m is U: raise U("head")
    names=re.split(r", | and ",m[1]); n=len(names)
    cl=re.findall(r"^\d+\. (.*)$",body,re.M); Q=body.strip().split("\n")[-1]
    N="([A-Z][a-z]+)"; F=[]
    def off(p,a,b): # a is how many seats to the left of b
        d=p[b]-p[a]; return d%n if circ else d   # position grows to the right in a row; circle: positions anticlockwise => right
    # circle: facing centre, right neighbour = anticlockwise; positions increase to the right
    def adj(p,a,b): d=abs(p[a]-p[b]); return d==1 or (circ and d==n-1)
    for c in cl:
        for pat,fn in [
         (rf"{N} (?:sits|is seated) (?!somewhere)(\w+) to the (left|right) of {N}\.",lambda g:(lambda p:off(p,g[0],g[3])==(K[g[1]] if g[2]=="left" else (-K[g[1]]%n if circ else -K[g[1]])))),
         (rf"{N} (?:sits|is seated) (?!somewhere)(\w+) to {N}'s (left|right)\.",lambda g:(lambda p:off(p,g[0],g[2])==(K[g[1]] if g[3]=="left" else (-K[g[1]]%n if circ else -K[g[1]])))),
         (rf"{N} and {N} are the two immediate neighbours of {N}\.",lambda g:(lambda p:adj(p,g[0],g[2]) and adj(p,g[1],g[2]))),
         (rf"{N} sits between {N} and {N}, next to both of them\.",lambda g:(lambda p:adj(p,g[0],g[1]) and adj(p,g[0],g[2]))),
         (rf"{N} is an immediate neighbour of {N}\.",lambda g:(lambda p:adj(p,*g))),
         (rf"{N} and {N} sit next to each other\.",lambda g:(lambda p:adj(p,*g))),
         (rf"{N} and {N} are not neighbours\.",lambda g:(lambda p:not adj(p,*g))),
         (rf"{N} does not sit next to {N}\.",lambda g:(lambda p:not adj(p,*g))),
         (rf"(?:There are exactly|Exactly) (\w+) people (?:sit )?between {N} and {N}\.",lambda g:(lambda p:(abs(p[g[1]]-p[g[2]])==K[g[0]]+1))),
         (rf"(?:There is exactly|Exactly) (\w+) person (?:sits )?between {N} and {N}\.",lambda g:(lambda p:(abs(p[g[1]]-p[g[2]])==K[g[0]]+1))),
         (rf"{N} sits at one of the two ends of the row\.",lambda g:(lambda p:p[g] in(0,n-1))),
         (rf"{N} occupies an end seat\.",lambda g:(lambda p:p[g] in(0,n-1))),
         (rf"{N} does not sit at either end of the row\.",lambda g:(lambda p:p[g] not in(0,n-1))),
         (rf"{N} is not seated at an end\.",lambda g:(lambda p:p[g] not in(0,n-1))),
         (rf"{N} (?:occupies the (\w+) seat|sits (\w+)) from the (left|right) end\.",lambda g:(lambda p:p[g[0]]==(K[g[1] or g[2]]-1 if g[3]=="left" else n-K[g[1] or g[2]]))),
         (rf"{N} (?:occupies the seat at the|sits at the extreme) (left|right) end of the row\.",lambda g:(lambda p:p[g[0]]==(0 if g[1]=="left" else n-1))),
         (rf"{N} sits directly opposite {N}\.",lambda g:(lambda p:abs(p[g[0]]-p[g[1]])*2==n)),
         (rf"{N} and {N} sit facing each other across the table\.",lambda g:(lambda p:abs(p[g[0]]-p[g[1]])*2==n)),
         (rf"{N} (?:sits|is seated) somewhere to the (left|right) of {N}\.",lambda g:(lambda p:(p[g[0]]<p[g[2]])==(g[1]=="left"))),
         (rf"{N} (?:sits|is seated) somewhere to {N}'s (left|right)\.",lambda g:(lambda p:(p[g[0]]<p[g[1]])==(g[2]=="left"))),
        ]:
            m=re.fullmatch(pat,c)
            if m:
                g=m.groups(); 
                if circ and "between" in pat and "people" in pat: raise U("circ between")
                F.append((fn(g if len(g)>1 else g[0]),set(x for x in names if re.search(rf"\b{x}\b",c)))); break
        else: raise U("clue "+c)
    def ans(p):
        inv={v:k for k,v in p.items()}
        def at(i): return inv.get(i%n if circ else i)
        m=re.search(rf"Who sits (\w+) to the (left|right) of {N}\?",Q)
        if m: return at(p[m[3]]+(K[m[1]] if m[2]=="right" else -K[m[1]]))
        m=re.search(r"Who sits (\w+) from the (left|right) end\?",Q)
        if m: return at(K[m[1]]-1 if m[2]=="left" else n-K[m[1]])
        m=re.search(r"Who sits at the extreme (left|right) end",Q)
        if m: return at(0 if m[1]=="left" else n-1)
        m=re.search(rf"(?:directly opposite|Who faces) {N}",Q)
        if m: return at(p[m[1]]+n//2)
        m=re.search(rf"Counting from {N} towards {N}'s (left|right), how many people sit between {N} and {N}\?",Q)
        if m: d=(p[m[5]]-p[m[1]])%n; return str((d if m[3]=="right" else n-d)-1)
        m=re.search(rf"How many people sit between {N} and {N}\?",Q)
        if m and not circ: return str(abs(p[m[1]]-p[m[2]])-1)
        raise U("Q "+Q)
    S=set()
    def rec(p,free,left):
        if len(S)>1: return
        if not left: S.add(ans(p)); return
        a=max(left,key=lambda x:sum(x in s and len(s-set(p))==1 for _,s in F)); 
        for i in sorted(free):
            p[a]=i
            if all(f(p) for f,s in F if a in s and s<=set(p)): rec(p,free-{i},left-{a})
            del p[a]
    if circ: rec({names[0]:0},set(range(1,n)),set(names[1:]))
    else: rec({},set(range(n)),set(names))
    return S
def scheduling(q):
    ls=q.split("\n"); head=ls[0]; cl=[re.sub(r"^\d+\. ","",x) for x in ls if re.match(r"\d+\. ",x)]; Q=ls[-1]
    m=re.search(r"from (\w+) to (\w+)",head); i,j=DAYS.index(m[1]),DAYS.index(m[2]); D=DAYS[i:j+1]; n=len(D)
    groups=[re.split(r", | and ",g) for g in re.findall(r"((?:[A-Z][a-z]+(?:, | and )){2,}[A-Z][a-z]+)",head)]
    first=re.sub(r"^This week ","",head)
    G=[]
    for g in groups:
        g=[x for x in g if x not in("This",)]
        if len(g)==n and not set(g)&set(DAYS): G.append(g)
    if len(G)<2:
        raise U("groups %s"%groups)
    kind={x:k for k,g in enumerate(G) for x in g}
    if len(kind)!=n*len(G): raise U("dup items")
    F=[]
    for c in cl:
        it=[w for w in re.findall(r"[A-Z][a-z]+",c) if w in kind]; dy=[w for w in re.findall(r"[A-Z][a-z]+",c) if w in D]
        unk=[w for w in re.findall(r"[A-Z][a-z]+",c) if w not in kind and w not in DAYS and w not in("The","There","Exactly","On","In","No")]
        if unk: raise U("unk "+c)
        neg=bool(re.search(r"\bnot\b",c))
        if len(it)==1 and len(dy)==1: f=lambda p,a=it[0],d=D.index(dy[0]),g=neg:(p[a]==d)!=g
        elif len(it)==2 and not dy:
            a,b=it
            if "immediately after" in c: f=lambda p,a=a,b=b:p[a]==p[b]+1
            elif "immediately before" in c: f=lambda p,a=a,b=b:p[a]==p[b]-1
            elif re.search(r"exactly (\w+) days? between",c): k=num(re.search(r"exactly (\w+) days? between",c)[1]); f=lambda p,a=a,b=b,k=k:abs(p[a]-p[b])==k+1
            elif "consecutive days" in c and not neg: f=lambda p,a=a,b=b:abs(p[a]-p[b])==1
            elif re.search("later day than|some time after|later than",c) and not neg: f=lambda p,a=a,b=b:p[a]>p[b]
            elif re.search("earlier day than|some time before|earlier than",c) and not neg: f=lambda p,a=a,b=b:p[a]<p[b]
            elif re.search(r"before|after|earlier|later|consecutive|between|same day",c): raise U("rel "+c)
            else: f=lambda p,a=a,b=b,g=neg:(p[a]==p[b])!=g
        else: raise U("clue "+c)
        F.append((f,set(it)))
    qt=re.split(r" Answer with",Q)[0]
    qi=[w for w in re.findall(r"[A-Z][a-z]+",qt) if w in kind]; qd=[w for w in re.findall(r"[A-Z][a-z]+",qt) if w in D]
    def ans(p):
        d=p[qi[0]] if qi else D.index(qd[0])
        if re.search(r"^(On which|Which|What) day",qt): return D[d]
        t=0 if re.match("Who",qt) else None
        if t is None:
            w=re.search(r"(city|role|subject|class|topic)|[Ww]here|about",qt)
            if not w: raise U("Q "+Q)
            cand=[k for k,g in enumerate(G) if k]
            if len(cand)>1:
                cities="Mumbai Delhi Chennai Kolkata Pune Jaipur Hyderabad Bengaluru Lucknow Kochi Bhopal Indore Nagpur Surat Patna Mysuru Ahmedabad Chandigarh Goa Agra Varanasi".split()
                ci=[k for k in cand if len(set(G[k])&set(cities))>=2]
                if len(ci)!=1: raise U("which cat %s"%G)
                t=ci[0] if re.search("city|[Ww]here|centre",qt) else [k for k in cand if k!=ci[0]][0]
            else:t=cand[0]
        return next(x for x in G[t] if p[x]==d)
    S=set(); items=[x for g in G for x in g]
    def rec(p,left):
        if len(S)>1:return
        if not left: S.add(ans(p)); return
        best=None
        for a in left:
            fs=[f for f,s in F if a in s and s<=set(p)|{a}]
            used={p[x] for x in G[kind[a]] if x in p}; op=[]
            for d in range(n):
                if d in used: continue
                p[a]=d
                if all(f(p) for f in fs): op.append(d)
                del p[a]
            if best is None or len(op)<len(best[1]): best=(a,op)
            if len(op)<2: break
        a,op=best
        for d in op: p[a]=d; rec(p,left-{a}); del p[a]
    rec({},frozenset(items)); return S
C8="North North-East East South-East South South-West West North-West".split()
V={0:(0,1),1:(1,1),2:(1,0),3:(1,-1),4:(0,-1),5:(-1,-1),6:(-1,0),7:(-1,1)}
def direction(q):
    pos={};f=None;cur=None;x=y=0
    for s in re.split(r"(?<=\.)\s+",q):
        m=re.match(r"(?:Then )?(\w+)",s)
        a=re.search(r"walks (\d+) km towards the ([\w-]+)\.",s)
        if a and re.match(r"\w+ (starts from home and )?walks",s): cur=s.split()[0]; x=y=0; f=C8.index(a[2]); x+=V[f][0]*int(a[1]); y+=V[f][1]*int(a[1])
        elif (b:=re.match(r"Then \w+ turns (left|right|around) and walks (\d+) km\.",s)): f=(f+{"left":-2,"right":2,"around":4}[b[1]])%8; x+=V[f][0]*int(b[2]); y+=V[f][1]*int(b[2])
        elif (b:=re.match(r"(\w+) is standing and facing ([\w-]+)\.",s)): cur=b[1]; f=C8.index(b[2])
        elif (b:=re.match(r"(?:Then )?\w+ turns (\d+) degrees (clockwise|anticlockwise)\.",s)) or (b:=re.match(r"(?:Then )?\w+ turns (\d+) degrees (clockwise|anticlockwise)",s)): f=(f+(1 if b[2]=="clockwise" else -1)*int(b[1])//45)%8; assert int(b[1])%45==0
        elif (b:=re.match(r"(?:Then )?\w+ turns (left|right|around)\.",s)): f=(f+{"left":-2,"right":2,"around":4}[b[1]])%8
        elif re.search(r"both start from the|\?|^Answer|^North, |^South|, South-West\)",s): pass
        else: raise U("dir "+s)
        if cur: pos[cur]=(x,y)
    if "is" in q and re.search(r"Which direction is \w+ facing now",q): return {C8[f]}
    m=re.search(r"in which direction is (\w+) from (\w+)\?",q)
    if m: dx,dy=[pos[m[1]][i]-pos[m[2]][i] for i in(0,1)]
    elif re.search("direction is",q) or "straight-line" in q:
        m=re.search(r"between (\w+) and (\w+) at the end",q)
        dx,dy=[pos[m[1]][i]-pos[m[2]][i] for i in(0,1)] if m else (x,y)
    else: raise U("Q")
    if "straight-line" in q:
        r=round((dx*dx+dy*dy)**.5); return {str(r)} if r*r==dx*dx+dy*dy else {"?"}
    return {"-".join(z for z in(("North" if dy>0 else "South" if dy<0 else ""),("East" if dx>0 else "West" if dx<0 else "")) if z)}
# ---- blood: people as graph, parents couples, merged by the stated assumptions
def blood(q,force=()):
    par={}
    def find(a):
        while par.setdefault(a,a)!=a:a=par[a]
        return a
    gen={};fa={};mo={};sp={};sib=[]
    cnt=itertools.count()
    new=lambda:f"_{next(cnt)}"
    def setg(a,g):
        a=find(a)
        if gen.get(a,g)!=g: raise U("gender conflict")
        gen[a]=g
    def union(a,b):
        a,b=find(a),find(b)
        if a==b:return
        par[b]=a
        for d in(gen,fa,mo,sp):
            if b in d:
                v=d.pop(b)
                if a in d and d is not gen: union(d[a],v)
                elif a in d and d[a]!=v: raise U("gender conflict")
                else:d[a]=v
    def father(a):
        a=find(a)
        if a not in fa: fa[a]=new(); setg(fa[a],"m"); mk2(a)
        return find(fa[a])
    def mother(a):
        a=find(a)
        if a not in mo: mo[a]=new(); setg(mo[a],"f"); mk2(a)
        return find(mo[a])
    def mk2(a):
        if a in fa and a in mo: union(spouse(fa[a]),mo[a])
        elif a in fa: mother(a)
        else: father(a)
    def spouse(a):
        a=find(a)
        if a not in sp: b=new(); sp[a]=b; sp[b]=a; g=gen.get(a); g and setg(b,"f" if g=="m" else "m")
        return find(sp[a])
    def wed(a): union(spouse(father(a)),mother(a))
    def couple(a,b): union(spouse(a),b)
    def child(c,p):
        g=gen.get(find(p))
        if g=="m": union(father(c),p)
        elif g=="f": union(mother(c),p)
        else: raise U("parent gender")
        wed(c)
    def rel(a,r,b,B=True): # a is the r of b
        G={"father":"m","son":"m","brother":"m","husband":"m","mother":"f","daughter":"f","sister":"f","wife":"f"}[r]; setg(a,G)
        if r in("father","mother"): child(b,a)
        elif r in("son","daughter"): child(a,b)
        elif r in("brother","sister"): union(father(a),father(b)); union(mother(a),mother(b)); wed(a); distinct.append((a,b))
        else: couple(a,b); setg(b,"f" if G=="m" else "m")
    distinct=[]
    q=q.replace("\u2019","'")
    X="X_"
    for p,g in force: setg(p,g)
    st=q.split("Assume every")[0]; RR="(father|mother|son|daughter|brother|sister|husband|wife)"
    ph=re.search(r"(?:to|Introducing) a (?:photograph of a )?(man|woman).*?, (\w+) (?:said|told|remarked).*?(his|her) .*?\"(.*?)\"",st)
    facts=[]
    if ph:
        setg(X,"m" if ph[1]=="man" else "f"); setg(ph[2],"m" if ph[3]=="his" else "f")
        def ev(e):
            e=e.strip()
            m=re.fullmatch(rf"the {RR} of (.*)",e)
            if m: b=ev(m[2]); return mk(m[1],b)
            if e=="my": return ph[2]
            m=re.fullmatch(rf"(.*?)(?:'s)? {RR}",e)
            if m: return mk(m[2],ev(m[1]))
            raise U("expr "+e)
        def mk(r,b):
            if r=="father":return father(b)
            if r=="mother":return mother(b)
            if r in("husband","wife"):
                setg(b,"f" if r=="husband" else "m"); return spouse(b)
            if r in("son","daughter"):
                c=new()
                if gen.get(find(b)) is None: raise U("g")
                rel(c,r,b); return c
            c=new(); rel(c,r,b); return c
        s=re.sub(r"^(He|She|This man|This woman|That man|That woman) is ","",ph[4].rstrip("."))
        m=re.fullmatch(rf"the {RR} of (.*)",s)
        if m: b=ev(m[2]); rel(X,m[1],b)
        else:
            m=re.fullmatch(rf"(.*?)(?:'s)? {RR}",s); b=ph[2] if m[1]=="my" else ev(m[1]); rel(X,m[2],b)
    else:
        for s in re.split(r"(?<=\.)\s+",st):
            s=s.strip().rstrip(".")
            m=re.fullmatch(rf"([A-Z]\w+) is ([A-Z]\w+)'s {RR}",s); 
            if m: facts.append((m[1],m[3],m[2])); continue
            m=re.fullmatch(rf"([A-Z]\w+) is the {RR} of ([A-Z]\w+)",s)
            if m: facts.append((m[1],m[2],m[3])); continue
            m=re.fullmatch(r"([A-Z]\w+) is (male|female)",s)
            if m: setg(m[1],m[2][0]); continue
            if re.search(r"family|following|statements|^$",s) and not re.search(RR,s): continue
            raise U("fact "+s)
        for a,r,b in facts: setg(a,"m" if r in("father","son","brother","husband") else "f")
        for a,r,b in facts:
            if r in("husband","wife"): setg(b,"f" if r=="husband" else "m")
        # two different parents / parent by elimination
        todo=[f for f in facts]
        late=[]
        for f in todo:
            try: rel(*f)
            except U: late.append(f)
        for _ in range(4):
            l2=[]
            for f in late:
                try: rel(*f)
                except U: l2.append(f)
            late=l2
        if late:
            p=late[0][2]
            if len(force)>6: raise U("parent gender")
            out=set()
            for g in "mf":
                try: out|=blood(q,force+((p,g),))
                except U as e:
                    if "conflict" not in str(e): raise
            return out
    m=re.search(r"Complete the sentence \"(.*?)\"",q)[1]
    m1=re.fullmatch(r"(.+?) is (.+?)'s ____\.",m); m2=re.fullmatch(r"(.+?) is the ____ of (.+?)\.",m)
    a,b=(m1 or m2).groups(); a,b=[X if re.search("man|woman",z) and " " in z else z for z in(a,b)]
    a0,b0=a,b
    F=lambda t:find(t) if t else None
    f_=lambda t:F(fa.get(F(t))) if t else None
    m_=lambda t:F(mo.get(F(t))) if t else None
    s_=lambda t:F(sp.get(F(t))) if t else None
    P_=lambda t:{z for z in(f_(t),m_(t)) if z}
    def sibs(u,v): return u and v and F(u)!=F(v) and bool(P_(u)&P_(v))
    nm=set(re.findall(r"\b[A-Z][a-z]+\b"," ".join(x for f in facts for x in f)))|({a,b} if ph else set())
    if len({find(z) for z in nm})!=len(nm): raise U("conflict: two people merged")
    A,Bb=F(a),F(b); g=gen.get(A)
    pick=lambda m,f:{m if g=="m" else f if g=="f" else "?"}
    if A==Bb: return {"same"}
    if A in P_(Bb): return pick("father","mother")
    if Bb in P_(A): return pick("son","daughter")
    if s_(A)==Bb: return pick("husband","wife")
    if sibs(A,Bb): return pick("brother","sister")
    if any(A in P_(p) for p in P_(Bb)): return pick("grandfather","grandmother")
    if any(Bb in P_(p) for p in P_(A)): return pick("grandson","granddaughter")
    if any(sibs(A,p) for p in P_(Bb)): return pick("uncle","aunt")
    if any(sibs(Bb,p) for p in P_(A)): return pick("nephew","niece")
    if any(sibs(x,y) for x in P_(A) for y in P_(Bb)): return {"cousin"}
    if s_(Bb) and A in P_(s_(Bb)): return pick("father-in-law","mother-in-law")
    if s_(A) and Bb in P_(s_(A)): return pick("son-in-law","daughter-in-law")
    if sibs(s_(A),Bb) or sibs(A,s_(Bb)): return pick("brother-in-law","sister-in-law")
    if any(sibs(s_(A),p) for p in P_(Bb)): return pick("uncle","aunt")
    if any(sibs(s_(Bb),p) for p in P_(A)): return pick("nephew","niece")
    return {"none"}
FN=dict(seating=seating,scheduling=scheduling,direction=direction,blood=blood)
