"""Recompute and verify the robot supplement. No network or scientific packages."""
from fractions import Fraction as F
import sys,json,factor,cyclic,generic,residues,transient
import bounds,validate,period,records,coarsening,third,tickets,fixed


def small():
    rows=bounds.read()
    levels=validate.verify()
    assert levels==29
    assert sum(s[-2]*s[2] for s in rows)==389 and sum(s[-1]*s[2] for s in rows)==64
    assert sum(s[-2]*s[4] for s in rows)==263 and sum(s[-1]*s[4] for s in rows)==72
    assert sum(s[-2]*s[2]*s[4] for s in rows)==193 and sum(s[-1]*s[2]*s[4] for s in rows)==10
    print('PASS robot data totals, 29 envelope segments and four exact-size menus.')


def ticket_tests():
    assert tickets.small()==1014
    assert third.check()==(110,256)
    assert period.cases()==(124,6949)
    print('PASS ticket enumeration, three-report constructions and shortest path formula.')
    _,cost=period.observed()
    d=fixed.pure_curve(bounds.read(),'task')
    opt=[0]
    for n in range(1,16):
        new=[-1]*(min(15*39,389*n)+1)
        for j,z in enumerate(opt):
            for i in range(min(390,len(new)-j)):
                new[i+j]=max(new[i+j],z+d[i][0])
        opt=new
        gap=F(245*n,11)-opt[n*39]
        assert gap==cost[n%11]+int(n in (1,4))
    pure=fixed.pure_curve(bounds.read(),'verdict')
    assert pure[39][0]==0 and min(j for j in pure if pure[j][0]>=28)==353
    assert d[39][0]==17 and min(j for j in d if d[j][0]>=28)==62
    print('PASS exact loss residues from five onward and two initial exceptions.')


def main():
    small()
    if sys.argv[1:]==['--quick']:
        return
    raw=bounds.read()
    results=bounds.analysis(raw)
    report={'verdict':(2,10,39),'task':(9,10,20),'score':(10,10,11),'run':(10,10,10)}
    for level,x in report.items():
        assert results[level,'both']==x
        assert results[level,'disagreement']==tuple(64-h for h in x[::-1])
    assert results['score','A']==(F(671,29),)*3
    assert results['score','B']==(F(23,2),F(47,4),12)
    assert results['score','uniform']==(F(2496,389),)*3
    assert results['score','difference']==(F(-675,58),F(-1321,116),F(-323,29))
    ticket_tests()
    for module in (factor,cyclic,generic,residues,transient):
        stats=module.check()
        assert json.loads(json.dumps(stats))==json.loads((bounds.HERE/(module.__name__+'.json')).read_text())
        print('PASS',module.__name__,'tables')
    checks=coarsening.check(raw)
    assert checks=={
        'verdict':(4,0,2,39,0,171,F(2496,389),F(2496,389)),
        'task':(28,0,9,20,5,52,F(245,11),F(245,11)),
        2:(33,1,9,18,6,51,F(294,13),F(294,13)),
        4:(57,3,10,14,11,43,F(1566,59),F(1584,59)),
        5:(72,12,10,11,13,35,30,31),
        10:(118,23,10,11,14,33,32,32),
        20:(197,41,10,11,21,29,F(176,5),F(179,5)),
        50:(303,85,10,11,28,28,F(293,8),F(293,8)),
        100:(375,125,10,11,34,28,38,38),
        'score':(375,125,10,11,34,28,38,38),
        'run':(1333,754,10,10,61,28,39,39)}
    generated=records.files(raw)
    assert set(generated)=={p.name for p in (bounds.HERE/'plans').iterdir()}
    for name,text in generated.items():
        assert (bounds.HERE/'plans'/name).read_text()==text
    print('PASS sharp robot bounds, independent certificates, finite menus and score resolution.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run without Python optimization.')
    main()
