"""V110PYTHON: the contact sheets in docs/shots/v110python/ (python3 v110pythonsheets.py [sheet ...])"""
import sys
import pyreplay as p, os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(HERE,'../../docs/shots/v110python'); os.makedirs(OUT,exist_ok=True)
DEMO='from math import *\n# Newton: x^3-2x-5=0\nx=2\nfor i in range(5):\n  x=x-(x**3-2*x-5)/(3*x*x-2)\n  print(i+1,x)\nprint("root",x)\n'
ERR='def f(n):\n  return 10/n\n\nfor i in range(3,-1,-1):\n  print(f(i))\n'
PLOT='from casioplot import *\nclear_screen()\nfor x in range(384):\n  y=int(96-(x-192)**2/300+40)\n  if 0<=y<192:\n    set_pixel(x,y,(0,0,255))\n    set_pixel(x,y+1,(0,0,255))\ndraw_string(10,10,"y=-x*x","red" and (255,0,0),"large")\ndraw_string(10,40,"medium",(0,128,0),"medium")\nshow_screen()\n'
TUR='from turtle import *\npencolor("blue")\nfor i in range(36):\n  forward(80)\n  left(130)\n'
PP='from matplotlib.pyplot import *\nx=[0,1,2,3,4,5]\ny=[0,1,4,9,16,25]\nplot(x,y)\nscatter(x,y)\nshow()\n'
BAR='from matplotlib.pyplot import *\nbar([1,2,3,4],[5,7,3,8])\nshow()\n'
INP='a=int(input("a="))\nb=int(input("b="))\nprint("a+b=",a+b)\n'
D={'module.py':DEMO}; F={'module.py':DEMO,'newton.py':DEMO,'plot.py':PLOT,'spiral.py':TUR}
Z='wait=1'
def m(t): return {'module.py':t}
SH={
 'main1':[('HOME: Python, badge D',D,'DOWN DOWN DOWN'),('the Editor',D,'POW'),('the Shell: SHIFT > runs the file',D,'POW NEXTTAB'),
  ('TOOLS',D,'POW TOOLS'),('TOOLS, File',F,'POW TOOLS 2'),('Open',F,'POW TOOLS 2 2'),('Save As',D,'POW TOOLS 2 4'),('New',D,'POW TOOLS 2 1'),
  ('Character Select',D,'POW TOOLS 1'),('HOME search: python',D,'CATALOG 4 MINUS DIV SIN 9 8'),('words suggested: p r',m('import math\n'),'POW DOWN 4 6'),('CATALOG, turtle',D,'POW CATALOG 5'),
  ('CATALOG',D,'POW CATALOG'),('CATALOG, Built-in',D,'POW CATALOG 1'),('CATALOG, All',D,'POW CATALOG UP OK'),('VARIABLE',D,'POW VARIABLE'),('a name in use',F,'POW TOOLS 2 4 OK 8 SQUARE 3 DIV 9 8 EXE'),('copying: SHIFT 0, the arrows',D,'POW SHIFT 0 DOWN DOWN RIGHT')],
 'main2':[('an error in the Shell',m(ERR),'POW NEXTTAB'),('BACK: the Editor, at its line',m(ERR),'POW NEXTTAB BACK'),('input()',m(INP),'POW NEXTTAB 1 2'),('... answered',m(INP),'POW NEXTTAB 1 2 EXE 3 0 EXE'),
  ('casioplot',m(PLOT),'POW NEXTTAB'),('turtle',m(TUR),'POW NEXTTAB'),('pyplot: plot, scatter',m(PP),'POW NEXTTAB'),('pyplot: bar',m(BAR),'POW NEXTTAB'),
  ('Shell, a command',D,'POW NEXTTAB 2 POW 1 0 EXE'),('Shell TOOLS',D,'POW NEXTTAB TOOLS'),('Shell VARIABLE',D,'POW NEXTTAB VARIABLE'),('leaving, not saved',D,'POW 1 HOME 1'),
  ('Jump',D,'POW TOOLS 3'),('Run',D,'POW TOOLS 4'),('Shell',D,'POW TOOLS 5'),('Delete All',D,'POW TOOLS 6'),('1 2, then SHIFT BACK: undone',D,'POW 1 2 SHIFT BACK'),('Character Select, the next page',D,'POW TOOLS 1 DOWN DOWN')]}
def run(sheet,items,env,cols=3):
    with ThreadPoolExecutor(6) as ex: ims=list(ex.map(lambda t:p.play(t[1],t[2].split(),**dict(dict(SIM_VANILLA=None,SIM_LOWER=None,SIM_RAD=None),**env))[0],items))
    im0=next(i for i in ims if i); w,h=im0.size
    S=Image.new('RGB',(cols*(w+6),((len(ims)+cols-1)//cols)*(h+18)),(90,90,90)); d=ImageDraw.Draw(S)
    for i,(t,im) in enumerate(zip(items,ims)):
        x,y=(i%cols)*(w+6),i//cols*(h+18); d.text((x+2,y+1),t[0],fill=(255,255,0))
        if im: S.paste(im,(x,y+14))
        else: print('none',t[0])
    S.save(OUT+'/'+sheet+'.png')
for s in sys.argv[1:] or SH:
    if s in SH: run(s,SH[s],{})
TH=[SH['main1'][i] for i in (1,2,3,9,12,17)]+[SH['main2'][i] for i in (0,4,11)]
if not sys.argv[1:] or 'vs_os' in sys.argv[1:]:      # OS 02.20 (left) and CG100+ (right)
    import json
    K=json.load(open(HERE+'/v101python_ref/keys.json')); NM='ac8_10 ct_tools cat_alla sh_8 tu_b vs_prev'.split()
    S=Image.new('RGB',(2*(774),3*234),(90,90,90)); d=ImageDraw.Draw(S)
    for i,n in enumerate(NM):
        x,y=i%2*774,i//2*234; d.text((x+2,y+1),n+': OS 02.20, CG100+',fill=(255,255,0))
        S.paste(Image.open(HERE+'/v101python_ref/%s.png'%K[n].get('png',n)).convert('RGB').crop((0,0,384,216)),(x,y+14))
        S.paste(p.play(K[n]['files'],p.simkeys(K[n]['keys']))[0].crop((0,0,384,216)),(x+386,y+14))
    S.save(OUT+'/vs_os.png')
if not sys.argv[1:] or 'themes' in sys.argv[1:]:
    for t in (1,3,6): run('theme%d'%t,TH,{'SIM_THEME':str(t)})
    run('fullscreen',TH,{'SIM_FULL':'1'})
