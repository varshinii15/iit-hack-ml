"""Solves arithmetic, calendar, coding and series puzzles. Series and codes: tests whether the stored answer fits a simple rule."""
import re,sys,json,itertools as it,datetime as dt
from fractions import Fraction as Fr
from collections import Counter
from new_types import U,T,t,fmt,N,one
from placement_family import scheduling
D="Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split();M="January February March April May June July August September October November December".split()
def nums(q): return [Fr(x.replace(",","")) for x in re.findall(r"\d[\d,]*(?:\.\d+)?",q)]
dp=rf"(\d+) ({'|'.join(M)}) (\d{{4}})"; dd=lambda g:dt.date(int(g[2]),M.index(g[1])+1,int(g[0]))
def dur(s):
    h=re.search(r"(\d+) hours?",s);m=re.search(r"(\d+) minutes?",s);return (int(h[1])*60 if h else 0)+(int(m[1]) if m else 0)
def pm(s):
    m=re.match(r"(\d+):(\d+) (am|pm)",s);return int(m[1])%12*60+int(m[2])+(720 if m[3]=="pm" else 0)
def calendar(q):
    ds=[dd(g) for g in re.findall(dp,q)]
    wk=re.search("("+"|".join(D)+")",q)
    if len(ds)==2:
        a,b=ds; assert D[a.weekday()]==wk[1],"given weekday is wrong"; return D[b.weekday()]
    if len(ds)==1 and not wk: return D[ds[0].weekday()]
    if "clock" in q and re.search("smaller|larger",q):
        h,m=re.search(r"(\d+):(\d+)",q).groups(); x=abs(30*Fr(int(h)%12)-Fr(11,2)*int(m)); x=min(x,360-x); return 360-x if "larger" in q else x
    m=re.search(r"correct time at (\d\d:\d\d)\. It (gains|loses) (\d+) minutes? every hour.*correct time is (\d\d:\d\d)",q)
    if m:
        e=T(m[4])-T(m[1]); x=Fr(e*int(m[3]),60)*(1 if m[2]=="gains" else -1); v=T(m[4])+x; assert v.denominator==1; return t(int(v))
    m=re.search(r"correct time at (\d\d:\d\d)\. It (gains|loses) (\d+) minutes? every hour.*the clock shows (\d\d:\d\d)",q)
    if m:
        v=Fr(T(m[4])-T(m[1]))*60/(60+int(m[3])*(1 if m[2]=="gains" else -1)); assert v.denominator==1; return t(T(m[1])+int(v))
    m=re.search(r"leaves at (\d+:\d+ [ap]m) and the journey takes (.*?)\.",q)
    if m:return t(pm(m[1])+dur(m[2]))
    m=re.search(r"lands at (\d+:\d+ [ap]m) after a journey of (.*?)\.",q)
    if m:return t(pm(m[1])-dur(m[2]))
    m=re.search(r"starts at (\d+:\d+) and lasts (.*?)\.",q)
    if m:return t(T(m[1])+dur(m[2]))
    m=re.search(r"leaves \w+ at (\d+:\d+)\. The first leg of the trip takes (.*?), then there is a halt of (.*?), and the second leg takes (.*?)\.",q)
    if m:return t(T(m[1])+sum(map(dur,m.groups()[1:])))
    m=re.search(r"(?:reuse a|for the year) (\d{4})",q)
    if m:
        y=int(m[1]);sig=lambda y:(dt.date(y,1,1).weekday(),dt.date(y,12,31).timetuple().tm_yday); return next(z for z in range(y+1,y+60) if sig(z)==sig(y))
    m=re.search(r"In a (\d+)-day (?:month|February).*?, the (\d+)\w\w falls on an? (\w+)\. (.*)",q)
    if m:
        n,d,w,Q=int(m[1]),int(m[2]),D.index(m[3]),m[4]; W=lambda x:D[(w+x-d)%7]
        k=re.search(r"does the (\w+) (\w+) of the month",Q)
        if k: L=[x for x in range(1,n+1) if W(x)==k[2]]; return L[-1] if k[1]=="last" else L[int(k[1][0])-1]
        k=re.search(r"How many (\w+)s are there",Q); return sum(W(x)==k[1] for x in range(1,n+1))
    m=re.search(r"exam is on the (\d+)\w\w of a month, and the (\d+)\w\w of that month is an? (\w+)",q)
    if m:return D[(D.index(m[3])+int(m[1])-int(m[2]))%7]
    m=re.search(r"the (\d+)\w\w (?:falls on|of a month is) an? (\w+)[.,].*?the (\d+)\w\w",q)
    if m:return D[(D.index(m[2])+int(m[3])-int(m[1]))%7]
    m=re.search(r"(?:Between |between |clock at |at )(\d+)(?::00| o'clock)",q)
    if m and "hands" in q:
        h=int(m[1])%12; g=0 if re.search("coincide|overlap",q) else 180 if "opposite" in q else 90 if "right angle" in q else int(re.search(r"(\d+) degrees",q)[1])
        S=sorted({x for k in range(-2,3) for s in(1,-1) for x in[(30*h+s*g+360*k)*Fr(2,11)] if 0<=x<60})
        if re.search("second time",q):return S[1]
        return S[0] if re.search("first time",q) or len(S)==1 else one(S)
    raise U(q)
ov=lambda s:(lambda a,b=0:Fr(int(a)*6+int(b)))(*s.split("."))/6
def arith(q):
    x=nums(q);b=q.replace(",","")
    m=re.search(r"scored at ([\d.]+) runs per over for all (\d+) overs.*scored at ([\d.]+) runs per over for the first ([\d.]+) overs",b)
    if m:return (Fr(m[1])*int(m[2])+1-Fr(m[3])*ov(m[4]))/(int(m[2])-ov(m[4]))
    m=re.search(r"In a (\d+)-over match the .*? scored (\d+) runs in their \d+ overs\. The .*? have scored (\d+) runs in ([\d.]+) overs",b)
    if m:return (int(m[2])+1-int(m[3]))/(int(m[1])-ov(m[4]))
    m=re.search(r"target of (\d+) runs in a (\d+)-over match .*? scored (\d+) runs in ([\d.]+) overs",b)
    if m:return (int(m[1])-int(m[3]))/(int(m[2])-ov(m[4]))
    if "net run rate" in b:
        z=re.findall(r"scored (\d+) in ([\d.]+) overs(?: \(all out\))? conceded (\d+) in ([\d.]+) overs",b); assert z
        if "all out" in b: raise U(q)
        return sum(int(a) for a,_,_,_ in z)/sum(ov(o) for _,o,_,_ in z)-sum(int(c) for *_,c,_ in z)/sum(ov(o) for *_,o in z)
    m=re.search(r"scored at ([\d.]+) runs per over in the first ([\d.]+) overs of their innings\. In the next ([\d.]+) overs they added (\d+)",b)
    if m:return (Fr(m[1])*ov(m[2])+int(m[4]))/(ov(m[2])+ov(m[3]))
    m=re.search(r"(?:reached|scored|made) (\d+) runs (?:after|in|off) ([\d.]+) overs",b)
    if m and "run rate" in b:return int(m[1])/ov(m[2])
    m=re.search(r"scored (\d+) runs off (\d+) balls",b)
    if m:return Fr(100*int(m[1]),int(m[2]))
    m=re.search(r"batting average of (\d+) after (\d+) innings.*?exactly (\d+)",b)
    if m:a,n,c=map(int,m.groups());return c*(n+1)-a*n
    m=re.search(r"In the (\d+)\w\w innings of the season \w+ scored (\d+) runs which raised the batting average by (\d+) runs?.*What (is|was) the batting average after (?:the )?(\d+)",b)
    if m:
        n,s,r=map(int,m.groups()[:3]);old=s-r*n; return old+r if int(m[5])==n else old
    m=re.search(r"out in every one of (\d+) innings with scores ([\d ]+)\.",b)
    if m:z=list(map(int,m[2].split()));assert len(z)==int(m[1]);return Fr(sum(z),len(z))
    m=re.search(r"batted in (\d+) innings remained not out in (\d+) of them and scored (\d+)",b)
    if m:return Fr(int(m[3]),int(m[1])-int(m[2]))
    # expenses
    if "to be split equally among" in b and "paid" in b:
        ppl=re.search(r"(?:Friends )?((?:[A-Z]\w+,? (?:and )?)+)(?:went|shared)",q)[1]; ppl=[p for p in re.findall(r"[A-Z]\w+",ppl) if p!="Friends"]; bal=dict.fromkeys(ppl,Fr(0))
        for p,a,w in re.findall(r"(\w+) paid ₹(\d+) for .*? to be split equally among ([^.]*)\.",b):
            g=ppl if "all of them" in w else [z for z in re.findall(r"[A-Z]\w+",w)]; bal[p]+=int(a)
            for z in g: bal[z]-=Fr(int(a),len(g))
        Q=q.split("After all bills")[-1]
        m=re.search(r"what is (\w+)'s net",Q)
        if m:return bal[m[1]]
        if re.search(r"who (?:should|will|is owed|gets|has|is to).*",Q,re.I) :
            if re.search("receive|owed|get back",Q) and re.search("most|largest|highest",Q): return max(bal,key=bal.get)
            if re.search("owes?|pay",Q) and re.search("most|largest|highest",Q): return min(bal,key=bal.get)
        raise U("EXP "+Q[:200])
    # ages: brute force
    if "ages" in b or "years old" in b or "times as old" in b:
        Q=re.split(r"\(All ages.*?\)",q)[-1]
        nm=[z for z in dict.fromkeys(re.findall(r"\b[A-Z][a-z]+\b",q)) if z not in("The","All","In","How","What","Answer","Give","Years")][:2]
        A,B=(nm+[""])[:2]; W={"twice":2,"three":3,"four":4,"five":5,"six":6,"seven":7,"eight":8}
        m=re.search(rf"^{A} is (\d+) years old and {A}'s father is (\d+)\. In how many years will the father be (\w+)(?: times)? as old",q)
        if m:a,f=int(m[1]),int(m[2]);k=W[m[3]];return one(y for y in range(0,100) if f+y==k*(a+y))
        C=[]
        for s in re.split(r"(?<=\.)\s+",re.split(r"\(All ages",q)[0]):
            y=0
            if m:=re.search(r"(\d+) years? ago",s):y=-int(m[1])
            elif m:=re.search(r"[Ii]n (\d+) years?|(\d+) years? (?:from now|later|hence)",s):y=int(m[1] or m[2])
            if m:=re.search(rf"ratio of (?:the present ages of )?(\w+?)(?:'s age)? (?:and|to) (\w+?)(?:'s age)? (?:is|was|will be) (\d+) : (\d+)",s):C.append(lambda p,m=m.groups(),y=y:(p[m[0]]+y)*int(m[3])==(p[m[1]]+y)*int(m[2]))
            elif m:=re.search(r"sum of the (?:present )?ages of \w+ and \w+ (?:is|was|will be) (\d+)",s):C.append(lambda p,k=int(m[1]),y=y:p[A]+p[B]+2*y==k)
            elif m:=re.search(r"(\w+) is (\d+) years (older|younger) than (\w+)",s):C.append(lambda p,m=m.groups():p[m[0]]-p[m[3]]==int(m[1])*(1 if m[2]=="older" else -1))
            elif m:=re.search(r"(\w+) (?:is|was|will be) (\w+)(?: times)? as old as (\w+)",s):C.append(lambda p,m=m.groups(),y=y:p[m[0]]+y==(W[m[1]] if m[1] in W else int(m[1]))*(p[m[2]]+y))
            elif s.strip():raise U(s)
        S=[dict(zip((A,B),z)) for z in it.product(range(1,150),repeat=2) if all(f(dict(zip((A,B),z))) for f in C)]
        m=re.search(r"What is (\w+)'s present age",Q);y=0
        if not m:
            if m:=re.search(r"How old will (\w+) be (\d+) years?",Q):y=int(m[2])
            elif m:=re.search(r"How old was (\w+) (\d+) years?",Q):y=-int(m[2])
            else:raise U("AGE "+Q)
        return one(s[m[1]]+y for s in S)
    if "days" in b and re.search("alone|together",b):
        m=re.search(r"in (\d+) days and \w+ in (\d+) days\. They start together but (\w+) leaves after (\d+) days",b)
        if m:
            a,c,k=int(m[1]),int(m[2]),int(m[4]); assert b.startswith(m[3]); return k+(1-Fr(k,a)-Fr(k,c))*c
        m=re.search(r"together can .*? in (\d+) days\. \w+ alone can do it in (\d+) days",b)
        if m:return 1/(Fr(1,int(m[1]))-Fr(1,int(m[2])))
        if "Working together" in b:return 1/sum(1/z for z in nums(b.split("Working")[0]))
        raise U(q)
    p=lambda k:Fr(k)/100
    m=re.search(r"₹(\d+) is lent for (\d+) years at ([\d.]+)% per annum\. How much more|difference between the compound.*?on ₹(\d+) for (\d+) years at ([\d.]+)%",b)
    if m:P,n,r=[z for z in m.groups() if z];P,n=int(P),int(n);return P*((1+p(r))**n-1)-P*n*p(r)
    if "compound interest" in b:
        P=Fr(re.search(r"₹(\d+)",b)[1]);n=int(re.search(r"(\d+) years",b)[1]);r=re.search(r"([\d.]+)%",b)[1];A=P*(1+p(r))**n;return A if "amount" in b.split("annually")[-1] else A-P
    if "simple interest" in b:
        if m:=re.search(r"At ([\d.]+)% per annum simple interest a loan earns ₹([\d.]+) interest in (\d+) years",b):return Fr(m[2])/(p(m[1])*int(m[3]))
        if m:=re.search(r"sum of ₹(\d+) .*? grows to ₹([\d.]+) in (\d+) years",b):return (Fr(m[2])-int(m[1]))*100/(int(m[1])*int(m[3]))
        if m:=re.search(r"₹(\d+) .*?at ([\d.]+)% per annum simple interest for (\d+) years\.(.*)",b):i=int(m[1])*p(m[2])*int(m[3]);return i+int(m[1]) if "amount" in m[4] else i
        raise U(q)
    if m:=re.search(r"marked at ₹(\d+) is sold with successive discounts of (.*?)\. What is the selling",b):
        v=Fr(m[1])
        for z in re.findall(r"([\d.]+)%",m[2]):v*=1-p(z)
        return v
    if m:=re.search(r"for ₹\d+ marks it ([\d.]+)% above cost and then gives a ([\d.]+)% discount on the marked price\. What is the (profit|loss) perc",b):return ((1+p(m[1]))*(1-p(m[2]))-1)*(100 if m[3]=='profit' else -100)
    if m:=re.search(r"marked at ₹(\d+)\. The shop gives a ([\d.]+)% discount on the marked price\. If the shopkeeper bought it for ₹(\d+) what is the profit perc",b):return (int(m[1])*(1-p(m[2]))/int(m[3])-1)*100
    if m:=re.search(r"marks .*? ([\d.]+)% above its cost price and then allows a discount of ([\d.]+)% on the marked price\. He makes a (profit|loss) of ₹([\d.]+)\. What is the cost",b):return Fr(m[4])/((1+p(m[1]))*(1-p(m[2]))-1)*(1 if m[3]=="profit" else -1)
    if m:=re.search(r"bought .*? for ₹(\d+) and sold it at a (profit|loss) of ([\d.]+)%\. At what price",b):return int(m[1])*(1+p(m[3])*(1 if m[2]=="profit" else -1))
    if m:=re.search(r"has (\d+) students with an average of (\d+) marks and section B has (\d+) students with an average of (\d+)",b):a,c,d,e=map(int,m.groups());return Fr(a*c+d*e,a+d)
    if m:=re.search(r"₹(\d+) is shared among (\w+) (\w+) and (\w+) in the ratio (\d+):(\d+):(\d+)\. How many rupees more does (\w+) get than (\w+)",b):
        w=dict(zip(m.groups()[1:4],map(int,m.groups()[4:7])));return Fr(int(m[1]),sum(w.values()))*(w[m[8]]-w[m[9]])
    raise U(q)
A0=lambda c:ord(c)-65
def codes():
    for rev in(0,1):
        for atb in(0,1):
            for s in range(26):
                for step in range(-3,4): yield ("lin",rev,atb,s,step)
            for s1 in range(-6,7):
                for s2 in range(-6,7):
                    yield("alt",rev,atb,s1,s2)
            for s1 in range(-6,7):
                for s2 in range(-6,7): yield("vc",rev,atb,s1,s2)
def sh(c,i,L):
    k=c[0]
    return c[3]+c[4]*i if k=="lin" else (c[3],c[4])[i%2] if k=="alt" else (c[3] if L in"AEIOU" else c[4])
def enc(c,w,order):
    if order==0 and c[1]:w=w[::-1]
    o="".join(chr((((25-A0(L)) if c[2] else A0(L))+sh(c,i,L))%26+65) for i,L in enumerate(w))
    return o[::-1] if order and c[1] else o
def coding(q,ans):
    m=re.search(r"\(1\)",q)
    if m:
        ph=[(a.split(),b.split()) for a,b in re.findall(r"'([^']*)' is written as '([^']*)'",q)]; ws=sorted({w for a,_ in ph for w in a});cs=sorted({c for _,b in ph for c in b})
        Q=re.split(r"different order from the words\.",q)[1]; k=re.search(r"'(\w+)'",Q)[1]
        sig=lambda z,j:tuple(z in p[j] for p in ph)
        if k in ws and k not in cs or (k in ws and "code for" in Q): return {c for c in cs if sig(c,1)==sig(k,0)}
        return {w for w in ws if sig(w,0)==sig(k,1)}
    ex=re.findall(r"\b([A-Z]{2,}) is (?:written|coded) as ([A-Z]{2,})\b",q); ex+=re.findall(r"and ([A-Z]{2,}) (?:is written )?as ([A-Z]{2,})\b",q)
    ex=list(dict.fromkeys(ex))
    if ex:
        # collect the target
        rest=q
        for a,b in ex: rest=rest.replace(f"{a} is written as {b}","")
        tg=[w for w in re.findall(r"\b[A-Z]{2,}\b",rest)]
        if len(tg)!=1: raise U("target %s"%tg)
        tg=tg[0]; dec=bool(re.search(r"Which word is|decode|Decode|stands for|What word",q)); out=Counter()
        for c in codes():
            for o in(0,1):
                if all(enc(c,a,o)==b for a,b in ex):
                    if dec: out[enc(c,ans,o)==tg]+=1
                    else: out[enc(c,tg,o)==ans]+=1
        if not out: raise U("no simple rule")
        return {ans} if True in out else {"different"}
    ex=re.findall(r"\b([A-Z]{2,}) is coded as (\d+(?:-\d+)+)",q)
    if ex:
        rest=q
        for a,b in ex:rest=rest.replace(f"{a} is coded as {b}","")
        rest=rest.split("Answer")[0]; m=re.search(r"\d+(?:-\d+)+",rest); w=re.findall(r"\b[A-Z]{2,}\b",rest)
        ok=set()
        for rev,z,a,c,s in it.product((0,1),(0,1),range(1,4),range(-30,41),range(-3,4)):
            def f(W):
                W=W[::-1] if rev else W
                return "-".join(str(a*((26-A0(L)) if z else A0(L)+1)+c+s*i) for i,L in enumerate(W))
            if all(f(x)==y for x,y in ex): ok.add((f(ans)==m[0]) if m else (f(w[0])==ans))
        if not ok: raise U("no num rule")
        return {ans} if True in ok else {"different"}
    ex=[(a,int(b)) for a,b in re.findall(r"\b([A-Z]{2,}) = (\d+)",q)]
    if ex:
        w=re.findall(r"\b[A-Z]{2,}\b",re.sub(r"[A-Z]+ = \d+","",q))[0]; o=set()
        for z,a,n,c in it.product((0,1),range(1,4),range(-6,7),range(-40,41)):
            f=lambda W:a*sum((26-A0(L)) if z else A0(L)+1 for L in W)+n*len(W)+c
            if all(f(x)==y for x,y in ex):o.add(str(f(w)))
        if not o:raise U("no val rule")
        return o if len(o)==1 else ({ans} if ans in o else o)
    raise U(q)
def simple(s):
    """is the full list explained by one simple rule?"""
    n=len(s)
    d=s
    for k in range(1,4):
        d=[b-a for a,b in zip(d,d[1:])]
        if len(d)>=2 and len(set(d))==1:return "diff%d"%k
        if k<3 and len(d)>=4 and all(x for x in d) and len({Fr(b,a) for a,b in zip(d,d[1:])})==1:return "geo-diff"
    if n>=4 and all(s) and len({Fr(b,a) for a,b in zip(s,s[1:])})==1:return "geo"
    if n>=5 and s[1]!=s[0]:
        p=Fr(s[2]-s[1],s[1]-s[0]);c=s[1]-p*s[0]
        if all(y==p*x+c for x,y in zip(s,s[1:])):return "affine"
    e=[b-a for a,b in zip(s,s[1:])]
    pr=[2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97,101,103,107,109,113]
    for w in(e,s):
        if any(w==pr[i:i+len(w)] for i in range(len(pr))):return "primes"
    if n>=5:
        for a,b in it.product((1,2,3),repeat=2):
            z={c-a*y-b*x for x,y,c in zip(s,s[1:],s[2:])}
            if len(z)==1:return "fib"
        z=[c-b-a for a,b,c in zip(s,s[1:],s[2:])]; z2={b-a for a,b in zip(z,z[1:])}
        if len(z)>=4 and len(z2)==1:return "fib+lin"
        r=[Fr(b,a) for a,b in zip(s,s[1:]) if a]; 
        if len(r)==n-1 and len({b-a for a,b in zip(r,r[1:])})==1:return "x,x+1"
        for m in range(-4,6): # s' = m*s + linear
            z=[b-m*a for a,b in zip(s,s[1:])]; 
            if len(z)>=4 and len({b-a for a,b in zip(z,z[1:])})==1:return "mul+lin"
        for (a,b) in it.product(range(1,6),repeat=2): # alternating operations
            pass
        # alternate ops: odd steps y=p x+c, even steps y=r x+d
        def aff(P):
            if len(P)<2:return True
            (x1,y1),(x2,y2)=P[:2]
            if x1==x2:return y1==y2
            for pq in [Fr(k) for k in range(-4,7)]+[Fr(1,2),Fr(1,3)]:
                c=y1-pq*x1
                if all(y==pq*x+c for x,y in P):return True
            return False
        st=list(zip(s,s[1:]))
        if n>=6 and aff(st[::2]) and aff(st[1::2]):return "alt-ops"
    return None
def rule(s):
    r=simple(s)
    if r:return r
    if len(s)>=6:
        a,b=s[::2],s[1::2]
        f=lambda z:len(z)>=3 and (simple(z) or len({y-x for x,y in zip(z,z[1:])})==1 or (all(z) and len({Fr(y,x) for x,y in zip(z,z[1:])})==1))
        if f(a) and f(b):return "two series"
    return None
def lett(s):
    e=[(b-a)%26 for a,b in zip(s,s[1:])];f=[(b-a)%26 for a,b in zip(e,e[1:])];g=[(b-a)%26 for a,b in zip(f,f[1:])]
    if len(set(f))==1 or len(set(g))==1 or (len(set(e[::2]))==1 and len(set(e[1::2]))==1):return True
    if any(len({(z-k*y)%26 for y,z in zip(e,e[1:])})==1 for k in(2,3)):return True
    return any(all((x+y+c)%26==z for x,y,z in zip(s,s[1:],s[2:])) for c in range(26)) or all(len({(b-a)%26 for a,b in zip(h,h[1:])})<=1 for h in(s[::2],s[1::2]))
def series(q,ans):
    m=re.search(r"((?:[A-Z]\d+|\d+[A-Z]|\?|\.\.\.)(?:, (?:[A-Z]-?\d+|\d+[A-Z]|\?|\.\.\.)){3,})",q)
    if m:
        z=[ans if x in("?","...") else x for x in m[1].split(", ")]
        L=[A0(re.search("[A-Z]",x)[0]) for x in z];n=[int(re.search(r"-?\d+",x)[0]) for x in z]
        if lett(L) and rule(n):return {ans}
        raise U("mix "+m[1]+"=>"+ans)
    m=re.search(r"((?:-?\d+|\?|\.\.\.)(?:, (?:-?\d+|\?|\.\.\.)){3,})",q)
    if m:
        z=m[1].split(", ")
        if "wrong" in q or "does not fit" in q:
            z=list(map(int,z)); sol=set()
            for i in range(len(z)):
                y=z[:i]+z[i+1:]
                cand={2*z[max(i-1,0)]-z[max(i-2,0)]}|set(range(z[i]-150,z[i]+151))
                for c in cand:
                    if c!=z[i] and rule(z[:i]+[c]+z[i+1:]): sol.add((z[i],c))
            if not sol:raise U("no rule")
            w=any(str((c if re.search("replace the wrong|should replace",q) else x))==ans for x,c in sol); return {ans} if w else {str(sol)[:80]}
        i=z.index("?") if "?" in z else z.index("..."); z=[int(ans) if x in("?","...") else int(x) for x in z]
        z=z[:i+1] if i==len(z)-1 else z
        if rule(z):return {ans}
        raise U("no rule "+q[:110]+"=>"+ans)
    m=re.search(r"((?:[A-Z]{1,3}|\?|\.\.\.)(?:, (?:[A-Z]{1,3}|\?|\.\.\.)){3,})",q)
    if m:
        z=[ans if x in("?","...") else x for x in m[1].split(", ")]
        if len({len(x) for x in z})!=1:raise U("len")
        for k in range(len(z[0])):
            if not lett([A0(x[k]) for x in z]):raise U("letters "+m[1]+"=>"+ans)
        return {ans}
    raise U(q)
def go(r):
    f,q,a,ty=r["family"],r["question"],r["answer"],r["answer_type"]
    if f=="calendar":return {fmt(calendar(q),ty)}
    if f=="arith":return {fmt(arith(q),ty)}
    if f=="coding":return {N(x,ty) for x in coding(q,a)}
    if f=="series":return {N(x,ty) for x in series(q,a)}
    return {N(x,ty) for x in scheduling(q)}
