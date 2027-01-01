"""Verify the Arena trio and JudgmentBench examples without a solver or network."""
import subprocess
import sys
from pathlib import Path

if not __debug__:
    raise SystemExit('Run with assertions enabled')
sys.path.insert(0,str(Path(__file__).resolve().parent/'arena'))
from checks import agreement

agreement('140k')
print('All 21 pairs fail. An actual three-judge selection reproduces all 53 scores.')
print('For this trio the exact endpoints are 8,300 and 13,736 disagreements out of 18,927.')

subprocess.run([sys.executable, '-B', str(Path(__file__).resolve().parent / 'judgment' / 'solve.py'),
                '--quick'], check=True)

subprocess.run([sys.executable,'-B',str(Path(__file__).resolve().parent/'robot'/'replay.py'),'--quick'],check=True)
