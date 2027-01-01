"""Offline checks for CACHE.md, EQUAL_CACHE.md and JOINT.md.

Without options, test generated data using Python only. Pass --sample for the
selected historical cases or --full for those and the full C++17 calculation.
"""
from argparse import ArgumentParser
from importlib import import_module
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
EVIDENCE=HERE/'evidence'


def check(module,archive):
    solver=import_module(module)
    if module in ('cache_retest','cache_trace'):
        selected=json.loads((EVIDENCE/'cache_sample.json').read_text())
        current=solver.run(archive=archive,sample=selected)
    else:
        current=solver.run()
    expected=json.loads((EVIDENCE/(module+'.json')).read_text())
    assert current==expected, (module,'results differ from archived values')
    print('PASS',module,flush=True)


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--sample',action='store_true')
    parser.add_argument('--full',action='store_true')
    parser.add_argument('--geometry-dir',type=Path,default=EVIDENCE,
                        help='directory of original mixed-size geometry and one-path cost archives')
    args=parser.parse_args()
    modules=['cache_check','cache_boundaries','cache_shape','cache_plan','cache_joint','cache_switch','cache_hard']
    if args.full or args.sample:
        modules.append('cache_retest')
    if args.full:
        modules.append('cache_trace')
    for module in modules:
        check(module,args.geometry_dir)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled.')
    main()
