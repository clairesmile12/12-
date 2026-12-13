import json, sys
from pathlib import Path
from collections import Counter

root = Path(__file__).resolve().parent

def unique(items):
    d = dict(items)
    if len(d) != len(items):
        raise ValueError("duplicate key")
    return d

def read(path):
    return json.loads(Path(path).read_text(encoding="utf8"), object_pairs_hook=unique)

x = read(root / "inputs.json")
key = read(root / "expected-outputs/key.json")

def ceiling(i, a):
    if not isinstance(a, dict):
        raise ValueError(i)
    def present(k):
        return isinstance(a.get(k), str) and bool(a[k].strip())
    if not present("reason"):
        return 0
    if not present("location") or set(map(str.strip,a["location"].split("+"))) != set(x[i]["location"].split("+")):
        return 1
    complete = all(present(k) for k in ("quote","alternative","revision","confirm"))
    return 3 if (complete and a["quote"] in x[i]["text"] and len(a["quote"].strip()) >= 2
                 and a.get("level") in ("原文明确","推断","需人工确认")
                 and a.get("confidence") in ("高","中","低")) else 2

def scores(path):
    d = read(path)
    if not isinstance(d,dict) or d.keys()!=x.keys() or any(type(v)!=int or not 0<=v<=3 for v in d.values()):
        raise ValueError("invalid scores")
    return d

def main(args):
    if set(x)!=set(key) or Counter(v["category"] for v in key.values()) != dict(伪缺口=4,机制=4,数据=4,识别=3,贡献=3,引用=2):
        raise ValueError("suite mismatch")
    if args==["--self-test"]:
        for i,k in key.items():
            a=dict(k,level="推断",confidence="中",confirm="核实材料")
            cases=[{},dict(a,location="错"),dict(a,revision=""),a,dict(a,quote="不存在的引文")]
            if k["quote"]!=x[i]["text"] or [ceiling(i,v) for v in cases]!=[0,1,2,3,2]:
                raise ValueError(i)
        print("20 fixtures, 100 structural checks passed")
        return 0
    if not 1<=len(args)<=3:
        raise ValueError("answers.json [scores.json [previous.json]]")
    a=read(args[0])
    if not isinstance(a,dict) or set(a)-set(x):
        raise ValueError("unexpected answers")
    caps={i:ceiling(i,a.get(i,{})) for i in x}
    report={"missing":sorted(set(x)-set(a)),"ceilings_only":caps,"review":{i:[a.get(i),key[i]] for i in x}}
    fail=min(caps.values())<2
    if len(args)>1:
        s=scores(args[1])
        if any(s[i]>caps[i] for i in x):
            raise ValueError("score exceeds evidence ceiling")
        old=scores(args[2]) if len(args)>2 else s
        drops=[i for i in x if s[i]<old[i]]
        report.update(scores=s,total=sum(s.values()),drops=drops)
        fail=bool(drops) or min(s.values())<2
    print(json.dumps(report,ensure_ascii=False,indent=2))
    return int(fail)

if __name__=="__main__":
    sys.exit(main(sys.argv[1:]))
