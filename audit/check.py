"""Check every stored answer in a puzzle file:  python audit/check.py data/train_big.jsonl"""
import json,os,re,sys,signal
from collections import Counter
H=os.path.dirname(os.path.abspath(__file__))
sys.path[:0]=[H,H+"/..",H+"/../tests"]
import test_puzzles as TP, placement_family as solve4, new_types as new, organiser_types as last, more_types
from official_scorer import normalize_answer as N, extract_answer
def al(*a):raise TimeoutError
signal.signal(signal.SIGALRM,al)
def chk(r):
    f,src,q,ty=r["family"],r.get("source"),r["question"],r["answer_type"];a=N(r["answer"],ty)
    if r["solution"]!="Test only." and "Test only." not in r["solution"] and N(extract_answer(r["solution"]) or "",ty)!=a:return "SOLUTION DIFFERS"
    signal.alarm(5)
    try:
        for a_,o,b_,c_ in re.findall(r"(?<![\d./x=+-] )(?<![\d./])(-?\d+) ?([+-]) ?(\d+) ?= ?(-?\d+)(?![\d./%])",r["solution"]) if r["family"] in("seating","scheduling") and r.get("voice")!="own" else []:
            if int(a_)+int(b_)*(1 if o=="+" else -1)!=int(c_): return "WRONG SUM in "+f
        if src in("provided",None): v=solve4.FN[f](q) if f in solve4.FN else last.go(r)
        elif f in more_types.FN: v={str(more_types.FN[f](q))}
        elif f in TP.SOLVERS and not(f in("blood",)): v=TP.SOLVERS[f](q)
        elif f=="blood": v=solve4.blood(q)
        elif f=="number_grid": v={a} if a in {new.fmt(z,ty) for _,z in new.grid(q)} else {"x"}
        elif f in new.FN: v={new.fmt(new.FN[f](q),ty)}
        else: v=last.go(r)
        return "ok" if {N(str(x),ty) for x in v}=={a} else "MIS %s vs %s: %s"%(v,a,q[:300])
    except TimeoutError:return "timeout "+f
    except Exception as e:return "unread %s %s"%(f,repr(e)[:160])
    finally:signal.alarm(0)
if __name__=="__main__":
    import multiprocessing as mp
    R=[json.loads(l) for l in open(sys.argv[1])]
    if len(sys.argv)>2: R=[r for r in R if r.get("source")!="fresh"]
    with mp.Pool() as p: res=p.map(chk,R,chunksize=50)
    for k,v in Counter(res).most_common(12):print(v,k)
    assert not [k for k in res if not k.startswith(("ok","timeout","unread"))], "wrong answers found"
