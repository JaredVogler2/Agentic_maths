"""Draw the VLA-Arena retained-credit comparison from the exact solutions."""
from fractions import Fraction as F
from pathlib import Path
import json

ROOT=Path(__file__).resolve().parent
SVG=ROOT.parent/'figures'/'retained.svg'


def make():
    rules=json.loads((ROOT/'rules.json').read_text())['AB']
    base=json.loads((ROOT/'observed.json').read_text())['source']['B']['success']
    navy,slate,light,teal,sand='#12354A','#365768','#DDE6E7','#087D73','#F4F7F7'
    font='DejaVu Sans'
    code=['<svg xmlns="http://www.w3.org/2000/svg" width="1050" height="411" viewBox="0 0 1050 411">',
          '<title>Maximum retained GPT-6 Astra successes at a one-credit reversal</title>',
          '<desc>One cutoff on calls can keep four successes. A fractional monotone rule on calls and steps can keep about 315 of 1,201.</desc>']
    def text(x,y,msg,size=19,color=navy,anchor='start',bold=False):
        w=700 if bold else 400
        code.append(f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{w}" fill="{color}" text-anchor="{anchor}">{msg}</text>')
    def bar(x,y,w,h,color):
        code.append(f'<rect x="{x}" y="{y}" width="{w:.3f}" height="{h}" fill="{color}"/>')
    bar(0,0,1050,411,'white')
    left,width=259,513
    text(8,27,'Maximum baseline credit at a one-success reversal',25,bold=True)
    text(8,56,'The bar scale is the share of 1,201 GPT-6 Astra successes kept. Columns show counts.',19,slate)
    bar(0,92,1049,300,sand)
    for i in range(5):
        pos=left+i*width/4
        text(pos,84,str(i*25)+'%',16,slate,'middle')
        bar(pos,92,1.25,300,light)
    text(860,84,'Fixed',17,navy,'end',True)
    text(1034,84,'Randomized',17,teal,'end',True)
    for j,(k,title) in enumerate([('calls','Tool calls'),('steps','Simulator steps'),
                      ('box','Both limits'),('monotone','Monotone on both'),('wall_ms','Recorded time')]):
        y=122+60*j
        z=rules[k]
        fixed=z['single'][1]
        mixed=F(z['expected_B'])
        text(10,y+7,title,20)
        bar(left,y-14,width*fixed/base,12,navy)
        bar(left,y+2,float(width*mixed/base),12,teal)
        text(860,y+7,str(fixed),21,navy,'end',True)
        text(1034,y+7,f'{float(mixed):.2f}',21,teal,'end',True)
        if j<4:bar(0,y+29,1049,1.5,'white')
    code.append('</svg>')
    return '\n'.join(code)+'\n'


if __name__=='__main__':
    print(make(),end='')
