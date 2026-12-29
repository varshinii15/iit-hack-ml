"""Solves our generated puzzle types from the question text alone."""
import json,os,re,sys,itertools as it,math,datetime as dt
from collections import Counter
from fractions import Fraction as Fr
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),".."))
from official_scorer import normalize_answer as N
class U(Exception):pass
I=lambda s:[int(x) for x in re.findall(r"\d+",s)]
def T(s): h,m=map(int,s.split(":"));return h*60+m
def t(m): m%=1440; return f"{m//60:02d}:{m%60:02d}"
def one(x):
    x=set(x)
    if len(x)!=1: raise U("not unique %s"%x)
    return x.pop()
def arrangements(q):
    m=re.search(r"team of (\d+) is to be chosen from (\d+) men and (\d+) women.*at least one (woman|man)",q)
    if m:
        k,a,b=map(int,m.groups()[:3]); p="m"*a+"w"*b; return sum(1 for c in it.combinations(p,k) if m[4][0] in c)
    m=re.search(r"committee of (.*?) is to be chosen from (.*?)\.",q)
    if m:
        a=I(m[1]);b=I(m[2]); 
        if len(a)==len(b): return math.prod(math.comb(y,x) for x,y in zip(a,b))
        raise U(q)
    m=re.search(r"letters of the word ([A-Z]+)",q)
    if m and not re.search("vowel|together|begin|start",q):
        w=m[1]; x=math.factorial(len(w))
        for c in Counter(w).values(): x//=math.factorial(c)
        return x
    m=re.search(r"can (\d+) people, including (\w+) and (\w+), (stand|sit) in a (line|row)(.*)\?",q)
    if m:
        n=int(m[1]); tog=2*math.factorial(n-1)
        if "must not" in m[6]: return math.factorial(n)-tog
        if "next to each other" in m[6] or "together" in m[6]: return tog
    raise U(q)
def bells(q):
    iv=I(re.search(r"intervals of (.*?) minutes",q)[1]); l=math.lcm(*iv); s=T(re.search(r"at (\d\d:\d\d)",q)[1])
    if "At what time" in q: return t(s+l)
    m=re.search(r"until (\d+) minutes later",q)
    if m: return int(m[1])//l+1
    raise U(q)
def slot(q):
    fs=[(T(a),T(b)) for a,b in re.findall(r"free from (\d\d:\d\d) to (\d\d:\d\d)",q)]; a=max(x for x,_ in fs);b=min(y for _,y in fs)
    if "For how many minutes" in q: return max(0,b-a)
    m=re.search(r"meet for (\d+) minutes",q); assert b-a>=int(m[1])
    if "latest" in q: return t(b-int(m[1]))
    if "earliest" in q: return t(a)
    raise U(q)
def walk(q):
    if "passengers" in q:
        x=I(q)[0]
        for a,b in re.findall(r"(\d+) gets? off and (\d+) gets? on",q): x+=int(b)-int(a); assert x>=0
        return x
    m=re.search(r"on floor (\d+)\.",q)
    if m:
        x=int(m[1])
        for d,k in re.findall(r"goes (up|down) (\d+) floor",q): x+=int(k)*(1 if d=="up" else -1)
        return x
    raise U(q)
def culprit(q):
    n=re.split(r", | and ",re.search(r"Exactly one of (.*?) (?:broke|left|ate|hid|took|spilled|spilt|lost|tore|drew|rang|\w+ed)\b",q)[1]); k=int(re.search(r"Exactly (\d+) of these",q)[1])
    st=re.findall(r"^(\w+): \"(.*?)\"",q,re.M); assert len(st)==len(n)
    def tr(w,s,c):
        s=re.sub(r"^I ",w+" ",s); m=re.match(r"(\w+) did (not do )?it",s)
        if not m: raise U(s)
        return (m[1]==c)!=bool(m[2])
    return one(c for c in n if sum(tr(w,s,c) for w,s in st)==k)
def dic(q):
    w=re.search(r"order: (.*?)\.",q)[1].split(", ");return sorted(w)[int(re.search(r"comes (\d+)",q)[1])-1]
def digits(q):
    a,b=I(q)[:2]; s=1 if "increases" in q else -1
    return one(n for n in range(10,100) if n//10+n%10==a and (n%10*10+n//10)-n==s*b)
def divis(q):
    a,b=I(re.search(r"from (\d+ to \d+)",q)[0]); z=q.split(" divisible by ",1)[1]; x=I(z)
    if "neither" in q: f=lambda n:n%x[0] and n%x[1]
    elif "but not" in z: f=lambda n:n%x[0]==0 and n%x[1]
    elif "or both" in z: f=lambda n:n%x[0]==0 or n%x[1]==0
    elif "both" in q or " and " in z: f=lambda n:n%x[0]==0 and n%x[1]==0
    else: raise U(q)
    return sum(1 for n in range(a,b+1) if f(n))
def ineq(q):
    c=re.search(r"Given: (.*?)\. Is",q)[1]; e=[]
    for part in re.split(r"[;,]",c):
        k=part.split(); e+=[(k[i],k[i+1],k[i+2]) for i in range(0,len(k)-2,2)]
    a,o,b=re.search(r"'(\w) (\S) (\w)'",q).groups()
    v=sorted({x for z in e for x in(z[0],z[2])}|{a,b})
    ge={(x,x):0 for x in v} # 0: >=, 1: >
    def add(x,y,s): ge[x,y]=max(ge.get((x,y),-1),s)
    for x,p,y in e:
        if p=="=": add(x,y,0);add(y,x,0)
        elif p in"≥>": add(x,y,int(p==">"))
        else: add(y,x,int(p=="<"))
    for k in v:
        for i in v:
            for j in v:
                if (i,k) in ge and (k,j) in ge: add(i,j,max(ge[i,k],ge[k,j]))
    r={">":ge.get((a,b))==1,"≥":(a,b) in ge,"<":ge.get((b,a))==1,"≤":(b,a) in ge,"=":(a,b) in ge and (b,a) in ge}[o]
    return "Yes" if r else "No"
VB={"picked":0}
def matching(q):
    hd=q.split("\n")[0]; ppl=re.split(r", | and ",re.search(r"friends: (.*?)\.",hd)[1]); n=len(ppl)
    cats=[(m[0],re.split(r", | and ",m[1])) for m in re.findall(r"The (\w+) are (.*?)\.",hd)]
    K={x:i+1 for i,(c,g) in enumerate(cats) for x in g}; assert len(K)==n*len(cats)
    cl=re.findall(r"^\d+\. (.*?)\.?$",q,re.M); Q=q.split("\n")[-1]
    F=[]
    for c in cl:
        w=[x for x in re.findall(r"\w+",c) if x in K or x in ppl]; assert len(w)==2,c
        F.append((w[0],w[1],not re.search(r"\bnot\b",c)))
    qw=[x for x in re.findall(r"\w+",Q) if x in K or x in ppl]; assert len(qw)==1,Q
    sols=set()
    cons=F
    def ok(p):
        for a,b,s in cons:
            if a in p and b in p and (p[a]==p[b])!=s: return False
        return True
    def tgt(p):
        d=p[qw[0]]
        if Q.startswith("Who"): return ppl[d]
        for i,(c,g) in enumerate(cats):
            if re.search({"colours":"colour|bag"}.get(c,c.rstrip("s")[:4]),Q): return next(x for x in g if p[x]==d)
        raise U(Q)
    def rec(i,p):
        if len(sols)>1:return
        if i==len(cats): sols.add(tgt(p));return
        def r2(j,used):
            g=cats[i][1]
            if j==n: rec(i+1,p);return
            for d in range(n):
                if d in used: continue
                p[g[j]]=d
                if ok(p): r2(j+1,used|{d})
                del p[g[j]]
        r2(0,frozenset())
    rec(0,{x:i for i,x in enumerate(ppl)}); return one(sols)
def motion(q):
    x=I(q)
    if "returns by the same road" in q and "average speed" in q: return Fr(2)/(Fr(1,x[0])+Fr(1,x[1]))
    m=re.search(r"train (\d+) m long runs at (\d+) km/h\. How many seconds does it take to (?:cross|pass) (.*)\?",q)
    if m:
        l=int(m[1]);v=Fr(int(m[2])*5,18); e=re.search(r"(\d+) m long",m[3]); return (l+(int(e[1]) if e else 0))/v
    if "towns are" in q and "towards the other" in q: return Fr(x[0],x[1]+x[2])
    m=re.search(r"trains? .*?(\d+) m.*?(\d+) m",q)
    raise U(q)
def newop(q):
    m=re.search(r"defined by a (\S+) b = (.*?)\. Find (.*?)\.",q); o,e,f=m.groups()
    g=lambda a,b:eval(e.replace("x","*").replace("^","**"),{"a":a,"b":b})
    m=re.fullmatch(rf"\((\d+) {re.escape(o)} (\d+)\) {re.escape(o)} (\d+)",f)
    if m: return g(g(int(m[1]),int(m[2])),int(m[3]))
    m=re.fullmatch(rf"(\d+) {re.escape(o)} \((\d+) {re.escape(o)} (\d+)\)",f)
    if m: return g(int(m[1]),g(int(m[2]),int(m[3])))
    m=re.fullmatch(rf"(\d+) {re.escape(o)} (\d+)",f)
    if m:return g(int(m[1]),int(m[2]))
    raise U(q)
def grid(q):
    r=[I(x) for x in re.findall(r"Row \d: (.*)",q)]
    rules=[]
    for p,qq,k in it.product(range(-3,6),range(-3,6),range(-6,11)):
        f=lambda a,b,p=p,qq=qq,k=k:p*a+qq*b+k
        if all(f(*x[:2])==x[2] for x in r[:-1]): rules.append(((p,qq,k),f(*r[-1][:2])))
    for c,k in it.product(range(1,4),range(-10,11)):
        f=lambda a,b,c=c,k=k:c*a*b+k
        if all(f(*x[:2])==x[2] for x in r[:-1]): rules.append((("ab",c,k),f(*r[-1][:2])))
    for s in(1,-1):
      for w in (lambda a,b:a*a+s*b,lambda a,b:a*a+s*b*b,lambda a,b:a*b+s*a,lambda a,b:a*b+s*b,lambda a,b:a+s*b*b,lambda a,b:a*b+a+b):
        if all(w(*x[:2])==x[2] for x in r[:-1]): rules.append((("sq",),w(*r[-1][:2])))
    return rules
def cube(q):
    k=dict(zero=0,no=0,one=1,two=2,three=3); m=re.search(r"exactly (\w+) painted|(no) painted|(no) paint",q); f=k[(m[1] or "no")]
    m2=re.search(r"measuring (\d+) cm by (\d+) cm by (\d+)",q)
    if m2:d=list(map(int,m2.groups()))
    else:
        m2=re.search(r"side (\d+) cm.*?side (\d+) cm",q); 
        if not m2: raise U(q)
        d=[int(m2[1])//int(m2[2])]*3
    return sum(1 for c in it.product(*map(range,d)) if sum((x==0)+(x==n-1) for x,n in zip(c,d))==f)
def prob(q):
    if "Two balls" in q:
        r,b=I(q)[:2]; bs="r"*r+"b"*b; ps=list(it.permutations(range(r+b),2)); E=q.split("probability that")[1]
        C={"red":"r","blue":"b"}
        m=re.search(r"both are (red|blue)",E)
        if m:f=lambda x:x[0]==x[1]==C[m[1]]
        elif (m:=re.search(r"at least one is (red|blue)",E)):f=lambda x:C[m[1]] in x
        elif "same colour" in E:f=lambda x:x[0]==x[1]
        elif re.search("different colour|one of each",E):f=lambda x:x[0]!=x[1]
        else: raise U(q)
        if "putting" in q and "without" not in q: raise U(q)
        return Fr(sum(f((bs[i],bs[j])) for i,j in ps),len(ps))
    if "One pen" in q or "One ball" in q:
        c={k:int(v) for v,k in re.findall(r"(\d+) (red|blue|green|black|white|yellow)",q)}; E=q.split("probability that")[1]; n=sum(c.values())
        w=re.findall(r"red|blue|green|black|white|yellow",E); s=sum(c[x] for x in w); return Fr(n-s if "not" in E else s,n)
    if "dice" in q:
        E=q.split("probability that")[1]; x=I(E); P=[a+b for a,b in it.product(range(1,7),repeat=2)]
        if "at least" in E or "or more" in E:f=lambda s:s>=x[0]
        elif "same number" in E or "doubles" in E: return Fr(1,6)
        elif re.search("less than|below",E):f=lambda s:s<x[0]
        elif re.search("more than|greater|above",E):f=lambda s:s>x[0]
        elif "at most" in E:f=lambda s:s<=x[0]
        elif re.search(r"(sum|total|add up).*?\d+",E):f=lambda s:s==x[0]
        else:raise U(q)
        return Fr(sum(map(f,P)),36)
    if "coin" in q:
        n=I(q)[0]; E=q.split("probability")[1]; x=I(E); 
        P=[sum(z) for z in it.product((0,1),repeat=n)]; h=lambda s:s if "head" in E else n-s
        f=(lambda s:h(s)>=x[0]) if "at least" in E else (lambda s:h(s)==x[0]) if "exactly" in E else None
        if not f or not x: raise U(q)
        return Fr(sum(map(f,P)),len(P))
    raise U(q)
def queue(q):
    x=I(q)
    if re.search(r"In a queue, \w+ is \d+\w+ from the front and \d+\w+ from the back\. How many people are in the queue",q): return x[0]+x[1]-1
    m=re.search(r"class of (\d+) students ranked by marks with no ties, \w+ is (\d+)\w+ from the (top|bottom)\. What is \w+'s rank from the",q)
    if m:return int(m[1])-int(m[2])+1
    m=re.search(r"(\w+) is (\d+)\w+ from the left and (\w+) is (\d+)\w+ from the right\. When they swap places, (\w+) becomes (\d+)\w+ from the (left|right)",q)
    if m and m[5]==m[1] and m[7]=="left": return int(m[6])+int(m[4])-1
    raise U(q)
def scale(q):
    s=lambda w:w[:-1] if w.endswith("s") else w
    v={}; H,Q=q.split("How many "); eq=[(int(a),s(b),int(c),s(d)) for a,b,c,d in re.findall(r"(\d+) (\w+) weighs? the same as (\d+) (\w+)",H)]
    v[eq[-1][3]]=Fr(1)
    for _ in eq:
        for a,b,c,d in eq:
            if d in v:v[b]=v[d]*c/a
            elif b in v:v[d]=v[b]*a/c
    u=s(Q.split()[0]); return sum(int(a)*v[s(b)] for a,b in re.findall(r"(\d+) (\w+)",Q.split("?")[0]))/v[u]
def scan(q):
    a=re.search(r"row: (.*)",q)[1].split(); Q=q.split("\n")[-1]
    m=re.search(r"Which element is (\d+)\w+ to the (right|left) of the (\d+)\w+ element from the (right|left) end",Q)
    if m:
        i=int(m[3])-1 if m[4]=="left" else len(a)-int(m[3]); return a[i+(1 if m[2]=="right" else -1)*int(m[1])]
    kind={"vowel":lambda c:c in"AEIOU","consonant":lambda c:c.isalpha() and c not in"AEIOU","letter":str.isalpha,"number":str.isdigit,"digit":str.isdigit,"symbol":lambda c:not c.isalnum()}
    m=re.search(r"How many (\w+?)s are immediately (followed|preceded) by an? (\w+)(?: and immediately (followed|preceded) by an? (\w+))?\?",Q)
    if m:
        o={"followed":1,"preceded":-1}; n=0
        for i,c in enumerate(a):
            if kind[m[1]](c) and all(0<=i+o[d]<len(a) and kind[k](a[i+o[d]]) for d,k in ((m[2],m[3]),(m[4],m[5])) if d): n+=1
        return n
    raise U(Q)
def toggles(q):
    n=I(q)[0];s=[0]*(n+1)
    for k in [int(m[1] or 1) for m in re.finditer(r"flips every switch(?: whose number is a multiple of (\d+))?",q)]:
        for i in range(int(k),n+1,int(k)): s[i]^=1
    if re.search(r"How many switches are ON",q):return sum(s)
    if re.search(r"How many switches are OFF",q):return n-sum(s)
    raise U(q)
def tour(q):
    x=I(q)
    if "married couples" in q:n=2*x[0];return n*(n-1)//2-x[0]
    if "league" in q:return x[0]*(x[0]-1)//2*(2 if "twice" in q else 1)
    if "There were" in q:return one(n for n in range(2,300) if n*(n-1)//2==x[0])
    if "knock" in q or "loses" in q:return x[0]-1
    if "handshake" in q or "shook hands" in q or "shakes hands" in q:return x[0]*(x[0]-1)//2
    raise U(q)
def two(q):
    x=I(q)
    m=re.search(r"holds (\d+) coins and notes, each worth ₹(\d+) or ₹(\d+)\. Their total value is ₹(\d+)\. How many are worth ₹(\d+)",q)
    if m:
        n,a,b,v,z=map(int,m.groups()); k=one(i for i in range(n+1) if i*a+(n-i)*b==v); return k if z==a else n-k
    m=re.search(r"gives (\d+) marks? for each right answer and takes away (\d+) for each wrong one\. \w+ answered all (\d+) questions and scored (-?\d+)\. How many answers were (right|wrong)",q)
    if m:
        a,b,n,v=map(int,m.groups()[:4]);k=one(i for i in range(n+1) if i*a-(n-i)*b==v);return k if m[5]=="right" else n-k
    m=re.search(r"(\d+) heads and (\d+) (?:legs|feet)",q)
    if m:
        h,l=int(m[1]),int(m[2]);k=one(i for i in range(h+1) if 4*i+2*(h-i)==l);Q=q.split("How many")[1]; return h-k if re.search("hen|chicken|duck|bird",Q) else k
    raise U(q)
def venn(q):
    x=I(q)
    if "three" in q:
        n,a,b,c=x[:4]; p=[z.split() for z in[]]
        m=re.findall(r"(\d+) like both (\w+) and (\w+)",q)+re.findall(r"(\d+) like (\w+)(?=,| and \d+ like \w+\.|\.)()",q)
        s={k:int(v) for v,k in re.findall(r"(\d+) like (?!both|all)(\w+)",q)}; pr={frozenset(g[1:]):int(g[0]) for g in re.findall(r"(\d+) like both (\w+) and (\w+)",q)}; pr.update({frozenset(g[1:]):int(g[0]) for g in re.findall(r"(\d+) like both (\w+) and (\w+)",q)})
        al=int(re.search(r"(\d+) like all three",q)[1]); assert len(s)==3 and len(pr)==3
        e2=sum(pr.values())-3*al; e1=sum(s.values())-2*sum(pr.values())+3*al; un=e1+e2+al; Q=q.split("How many")[-1]
        m=re.search(r"like only (\w+)|like (\w+) only|like (\w+) but",Q)
        if "exactly one" in Q:return e1
        if "exactly two" in Q:return e2
        if "none" in Q:return n-un
        if "at least one" in Q:return un
        if m:
            k=next(z for z in m.groups() if z); return s[k]-sum(v for g,v in pr.items() if k in g)+al
        raise U(Q)
    n,a,b,c=x[:4];Q=q.split("How many")[-1]
    if not re.search("both",q.split("How many")[0]): raise U(q)
    if "exactly one" in Q:return a+b-2*c
    if "neither" in Q or "none" in Q:return n-(a+b-c)
    if "at least one" in Q:return a+b-c
    m=re.search(r"(?:drink|play|like|speak|read|study) only (\w+)|(?:drink|play|like|speak|read) (\w+) but not",Q)
    if m:
        k=m[1] or m[2]; return (a if re.search(rf"{a} \w+ {k}",q) else b)-c
    raise U(q)
def well(q):
    d,u,s=I(q)[:3];h=0;k=0
    while 1:
        k+=1;h+=u
        if h>=d:return k
        h-=s
def work(q):
    x=I(q)
    if re.search("working together|together\?",q) and "leaves" not in q:return 1/sum(Fr(1,i) for i in x[:3 if len(re.findall("in \d+ days",q))==3 else 2])
    m=re.search(r"(\w+) can finish a job alone in (\d+) days and (\w+) in (\d+) days\. They work together for (\d+) days?, then (\w+) leaves\. How many more days does (\w+)",q)
    if m:
        r={m[1]:Fr(1,int(m[2])),m[3]:Fr(1,int(m[4]))}; return (1-int(m[5])*sum(r.values()))/r[m[7]]
    raise U(q)
FN=dict(arrangements=arrangements,bells_together=bells,common_slot=slot,counter_walk=walk,culprit=culprit,dictionary_order=dic,digits=digits,divisibility=divis,inequality=ineq,matching=matching,motion=motion,new_operator=newop,number_grid=grid,painted_cube=cube,probability=prob,queue=queue,scale_balance=scale,sequence_scan=scan,toggles=toggles,tournament=tour,two_unknowns=two,venn=venn,well_climb=well,work_rate=work)
def fmt(v,ty):
    if isinstance(v,Fr): 
        from decimal import Decimal,ROUND_HALF_UP
        v=str((Decimal(v.numerator)/Decimal(v.denominator)).quantize(Decimal("0.01"),ROUND_HALF_UP)) if v.denominator>1 else str(v.numerator)
    return N(str(v),ty)
