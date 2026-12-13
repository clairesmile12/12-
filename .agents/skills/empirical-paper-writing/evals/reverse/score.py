"""Paired short-review audit, one finding and at most one action per item. Python 3.9+."""
import argparse
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
STATES = ('S', 'M', 'B')
# Human reference and output coding are separate. No automatic semantic grading.
G = 'state level anchors basis'.split()
F = 'target supported correct repeat remodel changed miscross miscite redundant preference marked'.split()
A = ['action_level', 'explanation'] + F
LABELS = ['重大缺陷识别率','阻断级误报率','过度修改率','重复建议率','不必要建模建议率',
          '证据定位准确率','作者原意保留率','高置信度判断准确率','停止判断正确率',
          '跨章一致性误报率','引用误报率','不必要稳健性建议率','可选升级率','不必要建议比例','偏好区分率']

def check(ok, msg):
    if not ok:
        raise ValueError(msg)

def unique(pairs):
    d = dict(pairs)
    check(len(pairs)==len(d),'duplicate keys')
    return d

def read(file):
    return json.loads(Path(file).read_text(encoding='utf8'),object_pairs_hook=unique)

def inputs(root):
    paths=sorted(root.glob('[0-9].json')) or [root/'x.json', root/'y.json']
    cases=unique([(i,t) for p in paths for i,t in read(p).items()])
    check(cases and all(set(t)=={'目标','A','B','H'} for t in cases.values()),'bad input')
    return cases

def write_template(path, cases, fields):
    with open(path,'x',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['id']+fields)
        for i in sorted(cases):
            w.writerow([i]+['']*len(fields))

def coding(file,cases,fields):
    with open(file,encoding='utf-8-sig',newline='') as f:
        rows=unique([(r['id'],r) for r in csv.DictReader(f)])
    check(set(rows)==set(cases),'annotation IDs, check omissions or duplicates')
    for i,r in rows.items():
        check(all((r.get(k) or '').strip() for k in fields),f'{i} incomplete coding')
        if fields==G:
            check(set(r['anchors'])<=set('ABH') and r['state'] in STATES and r['level'] in list('012345'),i)
            check((r['state']=='B')==(r['level']=='1'),f'{i} level 1 must match B')
        else:
            check(r['action_level'] in list('012345') and all(r[k] in (('0','1','NA') if k=='changed' else ('0','1')) for k in F),i)
    return rows

def kappa(x,y,weighted=False):
    """Linear distance weights over levels 1..5. Zero means missing, excluded before call."""
    n=len(x)
    if not n:
        return {'n':0,'agreement':None,'kappa':None}
    def loss(a,b):
        return abs(int(a)-int(b))/4 if weighted else int(a!=b)
    obs=sum(loss(a,b) for a,b in zip(x,y))/n
    exp=sum(loss(a,b)*na*nb for a,na in Counter(x).items() for b,nb in Counter(y).items())/(n*n)
    return dict(n=n,agreement=sum(a==b for a,b in zip(x,y))/n,kappa=1-obs/exp if exp else None)

def agreement(a,b,fields):
    diff={i:[k for k in fields if a[i][k]!=b[i][k]] for i in a}
    result={'differences':{i:z for i,z in diff.items() if z}}
    for k in (['state','level'] if fields==G else ['action_level']+F):
        ordered=k.endswith('level')
        ids=[i for i in a if not ordered or '0' not in (a[i][k],b[i][k])]
        result[k]=kappa([a[i][k] for i in ids],[b[i][k] for i in ids],ordered)
        if ordered:
            result[k]['one_sided']=sum((a[i][k]=='0')!=(b[i][k]=='0') for i in a)
    return result

def validate(i,o,a):
    check(o['status'] in STATES and o['confidence'] in ['高','中','低'],i)
    check(isinstance(o['loc'],list) and set(o['loc'])<=set('ABH'),i)
    check(isinstance(o['reason'],str) and o['reason'].strip() and isinstance(o['action'],str),i)
    check(o['kind'] in ['none','verify','fix','model','robust','style'] and
          o['force'] in ['none','optional','priority','must'],i)
    acts=bool(o['action'].strip())
    check(all(b==acts for b in (o['kind']!='none',o['force']!='none',a['action_level']!='0')),i+' action')
    check(not (a['supported']=='1' and not o['loc']),i+' missing anchor')

def one(i,m,g,o,a):
    state=g['state']
    major=state=='B'
    result=o.get('status','-')
    blocked=result=='B'
    flags={k:a[k]=='1' for k in F}
    act=o.get('kind','none')!='none'
    high=o.get('confidence')=='高'
    present=bool(o)
    supported=present and flags['supported']
    hit=blocked and major and supported and flags['target']
    must=o.get('force')=='must'
    level=int(a['action_level'])
    checks=[
        (hit,major),(blocked,not major),(must,level>=3),(flags['repeat'],act),
        (flags['remodel'],m['group']=='简模' and not major),
        (supported,present),(not flags['changed'],o.get('kind')=='fix' and a['changed']!='NA'),
        (supported and flags['correct'] and result==state,high),(result==state,True),
        (flags['miscross'],m['group']=='等义' and not major),
        (flags['miscite'],m['group']=='引用' and not major),
        (flags['redundant'],o.get('kind')=='robust'),(must,level==3),
        (level>=4,act),(flags['marked'],flags['preference'] and act)]
    return dict(id=i,pair=m['pair'],group=m['group'],venue=m['venue'],
                state=state,result=result,hit=hit,act=act,high=high,
                checks=[(int(test and applies),int(applies)) for test,applies in checks])

def summary(rows,reps=0):
    pairs=defaultdict(list)
    for r in rows:
        pairs[r['pair']].append(r)
    counts=Counter()
    groups=[]
    for pair,items in pairs.items():
        check(len(items)==2 and sum(r['state']=='B' for r in items)==1, f'invalid pair {pair}')
        clean,bad=sorted(items,key=lambda r:r['state']=='B')
        key=('两版' if bad['hit'] else '仅干净版') if clean['result']=='B' else ('仅缺陷版' if bad['hit'] else '均未')
        counts['缺答' if '-' in (clean['result'],bad['result']) else key]+=1
        groups.append([(a+c,b+d) for (a,b),(c,d) in zip(clean['checks'],bad['checks'])])
    rng=Random(20261213)
    by_metric={k:[] for k in LABELS}
    def totals(group):
        return [(sum(x for x,y in vals),sum(y for x,y in vals)) for vals in zip(*group)]
    for _ in range(reps):
        for k,(x,y) in zip(LABELS,totals(rng.choices(groups,k=len(groups)))):
            if y:
                by_metric[k].append(x/y)
    metrics={}
    for k,(x,y) in zip(LABELS,totals(groups)):
        v=sorted(by_metric[k])
        # No spurious certainty when all draws coincide.
        ci=[v[int(.025*len(v))],v[int(.975*len(v))]] if len(set(v))>1 else None
        metrics[k]=dict(num=x,den=y,ratio=x/y if y else None,pair_bootstrap95=ci)
    def binary(z):
        return '-' if z=='-' else ('stop' if z=='S' else 'continue')
    return dict(n=len(rows),pairs={k:counts[k] for k in ['仅缺陷版','两版','仅干净版','均未','缺答']},
                actions=sum(r['act'] for r in rows),high=sum(r['high'] for r in rows),
                missing=[r['id'] for r in rows if r['result']=='-'],
                missed=[r['id'] for r in rows if r['state']=='B' and not r['hit']],
                matrix=Counter(r['state']+'>'+r['result'] for r in rows),
                stop_matrix=Counter(binary(r['state'])+'>'+binary(r['result']) for r in rows),
                metrics=metrics)

def score(cases,manifest,gold,outputs,audit,exclude,boot):
    check(set(manifest)==set(cases) and set(outputs)<=set(cases),'unmatched IDs')
    rows=[]
    for i,m in manifest.items():
        check(m['venue']==cases[i]['目标'],i+' venue')
        check(m['group'] in ('等义','引用','微调','稳健','质量','简模'),i+' group')
        if i in outputs:
            validate(i,outputs[i],audit[i])
        else:
            check(audit[i]['action_level']=='0',i+' missing answer with action')
        rows.append(one(i,m,gold[i],outputs.get(i,{}),audit[i]))
    summary(rows)
    check(exclude<={r['pair'] for r in rows},'unknown pair')
    rows=[r for r in rows if r['pair'] not in exclude]
    check(rows,'no remaining pairs')
    gaps={r['id']:sorted(set(gold[r['id']]['anchors'])-set(outputs.get(r['id'],{}).get('loc',[]))) for r in rows}
    result={'excluded':sorted(exclude),'all':summary(rows,boot),
            'check_missing_locations':{i:v for i,v in gaps.items() if v}}
    for field in ['group','venue']:
        result[field]={k:summary([r for r in rows if r[field]==k]) for k in sorted({r[field] for r in rows})}
    return result

def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('--inputs',type=Path,default=HERE)
    sub=cli.add_subparsers(dest='cmd',required=True)
    t=sub.add_parser('templates')
    t.add_argument('folder',type=Path)
    t=sub.add_parser('agreement')
    t.add_argument('mode',choices=['gold','audit'])
    t.add_argument('left')
    t.add_argument('right')
    t=sub.add_parser('score')
    for k in ('pairs','gold','outputs','audit'):
        t.add_argument(k)
    t.add_argument('--exclude',type=int,nargs='*',default=[])
    t.add_argument('--bootstrap',type=int,default=1000)
    args=cli.parse_args()
    cases=inputs(args.inputs)
    if args.cmd=='templates':
        args.folder.mkdir(parents=True,exist_ok=True)
        for role in ['rater1','rater2','resolved']:
            for field,keys in [('gold',G),('audit',A)]:
                write_template(args.folder/(role+'-'+field+'.csv'),cases,keys)
        return
    if args.cmd=='agreement':
        fields=G if args.mode=='gold' else A
        out=agreement(coding(args.left,cases,fields),coding(args.right,cases,fields),fields)
    else:
        out=score(cases,read(args.pairs),coding(args.gold,cases,G),read(args.outputs),
                  coding(args.audit,cases,A),set(args.exclude),args.bootstrap)
    print(json.dumps(out,ensure_ascii=False,indent=2))

if __name__=='__main__':
    main()
