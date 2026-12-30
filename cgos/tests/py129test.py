#!/usr/bin/env python3
"""PY129: the Python app with the + on: MicroPython 1.29 (cgos/mpy129), files (open, os) and time.
    py129test.py [-v] [word ...]        words: only the parts whose names start so. SIM_BIN: another simulator

1. language   programs whose answers are the PC's own Python's (CPython), from the interpreter alone (pyharness129.c)
2. files      scripts run in the app, and what is then in the storage: reading, writing, folders, errors, a script stopped
3. protected  CG100+'s own files, the loader's, the add-ins and the OS's: no call opens, changes, renames or deletes one
4. power      the power goes at every step of a write: the old file or the new one, whole
5. app        the Editor after a script changed its file; time and AC; the banner; Casio's turtle and pyplot draw the same
6. off        with the + off: Casio's 1.9.4, no os, no time, open() does nothing; and none of the + 's words
7. builds     both interpreters in the build, their names apart, the licence"""
import glob, io, os, re, subprocess, sys, tempfile, time, zlib
import partfiles
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__)))
VERB = '-v' in sys.argv
WORDS = [w for w in sys.argv[1:] if w != '-v']
SIM = os.environ.get('SIM_BIN') or os.path.abspath('../sim/build/sim')
passed = total = 0
def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if VERB or not ok: print('%s %s%s' % ('ok  ' if ok else 'FAIL', name, '' if ok else ': ' + str(why)[:500]))
def part(name): return not WORDS or any(name.startswith(w) for w in WORDS)
POOL = ThreadPoolExecutor(6)

class Run:
    """module.py run from the app (NEXTTAB is Run) over a storage; .tree: what is left; .out: what the script put in out.txt"""
    def __init__(self, script, files={}, keys='NEXTTAB', plus=True, raw=False, **env):
        with tempfile.TemporaryDirectory() as d:
            for n, b in dict(files, **{'module.py': script}).items():
                p = os.path.join(d, n)
                os.makedirs(p if b is None else os.path.dirname(p), exist_ok=True)
                if b is not None: open(p, 'wb').write(b if isinstance(b, bytes) else b.encode('latin1'))
            e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
            e.update(SIM_APP='os', SIM_STORE=d, SIM_RAD='1', SIM_TEXTLOG='1')
            if not plus: e.update(SIM_VANILLA='1', SIM_LOWER='0')
            e.update(env)
            r = subprocess.run([SIM, 'POW'] + keys.split(), capture_output=True, env=e, timeout=120)
            self.rc, self.log = r.returncode, r.stderr.decode('latin1')
            self.im = Image.open(io.BytesIO(r.stdout)).convert('RGB') if r.stdout else None
            self.tree = {}
            for a, ds, fs in os.walk(d):
                rel = os.path.relpath(a, d)
                rel = '' if rel == '.' else rel + '/'
                for x in ds: self.tree[rel + x + '/'] = None
                for f in fs: self.tree[rel + f] = open(os.path.join(a, f), 'rb').read()
            self.out = self.tree.get('out.txt', b'').decode('latin1')

#--- 1. language -----------------------------------------------------------------------------------------
PROGRAMS = {
 'numbers': 'print(1/3, 0.1+0.25, 2**100, -7//2, -7%3, 1e22, 1e-7, 123456789.125, 0.7)',
 'floats back': 'import math\nx=0.1\nfor i in range(200):\n  x=(x*3.7+0.13)%97\n  assert abs(float(repr(x))-x)<=1e-15*x\nprint(repr(x)==str(x), math.pi, math.e)',
 'big integers': 'a=3**200\nb=7**90\nprint(a*b, a//b, a%b, a&b, a|b, a^b, a>>77, -a>>77, a<<33, pow(3,1000,10**9+7), int("f"*40,16), hex(a))',
 'formats': 'print(f"{3.14159:.2f} {5:03d} {255:x} {1e6:.1f} {\'a\':>4}|", "%5.1f|%-5d|%s" % (2.75,7,[1]), "{0} {1!r} {n}".format(1,"b",n=2))',
 'fstrings': 'x=7\nd={"a":1}\nprint(f"{x=} {x!r} {x*2:>5} {d[\'a\']}")',
 'enumerate, zip, reversed, sorted': 'print(list(enumerate("ab",1)), list(reversed([1,2,3])), list(zip([1,2],"xy")), sorted([3,1,2],key=lambda v:-v), list(filter(None,[0,1,2])))',
 'sets': 'a={1,2,3}\nb=frozenset([2,3,4])\nprint(sorted(a&b), sorted(a|b), sorted(a^b), sorted(a-b), a>={1}, 2 in b)',
 'classes': 'class A:\n  n=0\n  def __init__(s,v): s.v=v\n  @property\n  def two(s): return 2*s.v\n  @staticmethod\n  def st(): return "st"\n  def __add__(s,o): return A(s.v+o.v)\n  def __repr__(s): return "A(%d)"%s.v\n  def __eq__(s,o): return s.v==o.v\nclass B(A):\n  def __init__(s,v): super().__init__(v+1)\nprint(A(2)+B(3), B(4).two, A.st(), A(1)==A(1), isinstance(B(1),A))',
 'generators': 'def g():\n  x = yield 1\n  while x: x = yield x+1\ni=g()\nprint(next(i), i.send(5), i.send(9))\ndef h():\n  yield from range(3)\nprint(list(h()), sum(k*k for k in range(10)))',
 'exceptions': 'def f():\n  try:\n    raise KeyError("k")\n  except KeyError as e:\n    return str(e.args)\n  finally:\n    print("fin")\nprint(f())\ntry: [][1]\nexcept IndexError: print("ie")\ntry: int("x")\nexcept (TypeError,ValueError): print("ve")',
 'closures': 'def c():\n  n=0\n  def i():\n    nonlocal n\n    n+=1\n    return n\n  return i\nk=c()\nk()\nprint(k(), (lambda *a,**q:(a,q))(1,2,z=3))',
 'walrus and star': 'if (n:=5)>3: print(n)\na,*b,c=range(5)\nprint(a,b,c,(lambda *q:q)(*b,9),sorted(dict(**{"x":1},y=2).items()))',
 'strings': 'print("a,b,,c".split(","), " x ".strip(), "Hello".center(11), "abc".replace("b","XX"), "-".join("abc"), "aXbX".partition("X"), "x\\ty".encode(), b"ab".decode(), "Ab".swapcase() if hasattr("", "swapcase") else "aB")',
 'slices': 'l=list(range(10))\nl[2:5]=[0]\ndel l[-2:]\nprint(l[::-1], l[1::2], "python"[1:4])',
 'math': 'import math\nprint(math.factorial(20), math.isclose(0.1+0.2,0.3), \'%.9g\'%math.gamma(5.5), round(math.erf(0.5),12), math.degrees(math.pi), math.trunc(-2.7), math.floor(-2.5), math.copysign(3,-0.0), math.log2(8), round(math.lgamma(7.5),9))',
 'cmath': 'import cmath\nz=cmath.exp(1j*cmath.pi/3)\nprint(round(z.real,12), round(z.imag,12), abs(3+4j), cmath.polar(1j)[0])',
 'json': 'import json\ns=json.dumps({"a":[1,2.5,None,True,"x\\n"]})\nprint(s, json.loads(s)=={"a":[1,2.5,None,True,"x\\n"]}, json.loads("[1e3, -0.5]"))',
 'json, written': 'import json\nfor v in (None, True, -7, 2**80, 1.5, -0.25, float("nan"), -float("inf"), "a\\"b\\\\c\\n\\t\\b\\f\\x01\\x7f", [], {}, (), [1,(2,[3,{}])], {"a":{"b":[1,2]}}, {1:2}, {2.5:1}, {True:0}, {None:0}): print(json.dumps(v))',
 'json, options': 'import json\nv={"b":[1,{"d":4,"c":[]}],"a":{}}\nfor k in (dict(sort_keys=True), dict(indent=2,sort_keys=True), dict(indent="\\t",sort_keys=True), dict(indent=0,sort_keys=True), dict(separators=(",",":"),sort_keys=True)): print(json.dumps(v,**k))\nclass P: pass\nprint(json.dumps([P()], default=lambda o: "P"), json.dumps({(1,2):3,"z":1}, skipkeys=True))\nfrom collections import namedtuple, OrderedDict\nprint(json.dumps(namedtuple("N","x y")(1,2)), json.dumps(OrderedDict([("y",1),("x",2)])))',
 'json, what is not written': 'import json\nl=[1]\nl.append(l)\nfor v,k in ((l,{}), (object(),{}), ({(1,):2},{}), (float("nan"),dict(allow_nan=False)), (b"x",{}), ({1:1,"a":2},dict(sort_keys=True))):\n  try: json.dumps(v,**k)\n  except (TypeError,ValueError) as e: print(type(e).__name__)',
 'json, read': 'import json\nfor s in (\' [1, -2.5e3, 0, -0, 1E+2, "x", true, false, null] \', \'{"a": {"b": []}, "a2": {}}\', \'"a\\\\u0041\\\\n\\\\/\\\\"\\\\\\\\"\', "123456789012345678901234567890", "[Infinity, -Infinity, NaN]", \'{"k":1,"k":2}\', b"[1]"):\n  v=json.loads(s)\n  print(sorted(v.items()) if isinstance(v,dict) else v)',
 'json, hooks': 'import json\ns=\'{"z":{"y":1,"x":2},"a":[{"q":3}]}\'\nprint(json.loads(s, object_pairs_hook=lambda p: p))\nprint(json.loads(s, object_hook=lambda d: sorted(d)))\ndef bad(d): raise ValueError("mine")\ntry: json.loads("{}", object_hook=bad)\nexcept ValueError as e: print(e, type(e).__name__)',
 'json, errors': 'import json\nfor s in ("", " ", "[1 2]", "[1", "{1:2}", \'{"a" 1}\', \'{"a":1 "b":2}\', \'{"a":}\', \'{"a":1\', "01", "1.", "-", ".5", "tru", "[] []", \'"ab\', \'"a\\nb"\', \'"\\\\x"\', \'"\\\\u12g4"\', \'"\\\\u12"\', "\\n\\n  ]", "\\x001"):\n  try: print(repr(json.loads(s)))\n  except json.JSONDecodeError as e: print(e, "|", e.msg, e.pos, e.lineno, e.colno, isinstance(e, ValueError), e.doc==s)',
 'json, files': 'import json, io\nf=io.StringIO()\njson.dump({"a":[1,2]}, f)\nprint(f.getvalue(), json.load(io.StringIO(f.getvalue())))\ntry: json.loads(3)\nexcept TypeError as e: print(e)',
 're': 'import re\nm=re.match("(\\\\w+)=(\\\\d+)","abc=42;")\nprint(m.group(1), m.group(2), re.sub("[aeiou]","_","education"), re.compile(",+").split("a,,b,c"))',
 'struct, big and little': 'import struct\nprint(struct.pack(">HIb",258,1,-1), struct.unpack("<Hd",struct.pack("<Hd",9,2.5)), struct.pack(">d",1.5), struct.pack("<f",0.5))',
 'collections': 'from collections import namedtuple, deque, OrderedDict\nP=namedtuple("P","x y")\np=P(1,2)\nq=deque([1,2,3],5)\nq.append(4)\nq.popleft()\nprint(p, p.y, list(q), list(OrderedDict([("b",1),("a",2)])))',
 'array and bytearray': 'from array import array\na=array("i",[1,2,3])\na.append(-4)\nb=bytearray(b"abc")\nb[1]=66\nprint(a, sum(a), b, bytes(b[1:]), memoryview(b)[2])',
 'heapq and binascii': 'import heapq, binascii\nh=[5,1,4]\nheapq.heapify(h)\nheapq.heappush(h,0)\nprint(heapq.heappop(h), heapq.heappop(h), binascii.hexlify(b"\\x01\\xfe"), binascii.unhexlify("0aff"))',
 'calendar': 'import time\nfor t in (0, 86399, 951782400, 1000000000, 1709164800, 1798027200, 4102444799): print(time.gmtime(t)[:8])',
 'time, written': 'import time\nfor t in (0, 86399, 951782400, 1000000000, 1798027200, 4102444799):\n  g=time.gmtime(t)\n  print(time.strftime("%a %A %b %B %d %e %H %I %M %S %p %j %y %Y|%c|%x|%X|%D|%T|%R|%F|%h|%%", g))\n  print(time.asctime(g), g.tm_year, g.tm_mon, g.tm_mday, g.tm_hour, g.tm_min, g.tm_sec, g.tm_wday, g.tm_yday, g[:6])',
 'time, going up': 'import time\na=time.monotonic(); b=time.perf_counter(); c=time.monotonic_ns()\ntime.sleep(0)\nprint(time.monotonic()>=a, time.perf_counter()>=b, time.monotonic_ns()>=c)\ntry: time.sleep(-1)\nexcept ValueError as e: print(e)\ntry: time.asctime((2026,13,1,0,0,0,0,1,0))\nexcept ValueError: print("out of range")',
 'os.path.split': 'import os\nfor p in ("a/b/c.txt", "/a", "a", "a/b/", "/", ""): print(os.path.split(p))',
 'StringIO': 'import io\nf=io.StringIO()\nprint("a",1,file=f,end="|")\nf.write("zz")\nprint(f.getvalue(), io.BytesIO(b"abc").read(2))',
 'recursion that ends': 'def f(n): return n and f(n-1)+1\nprint(f(150))',
 'sorting': 'import random\nrandom.seed(3)\nl=[random.randrange(1000) for i in range(500)]\nk=sorted(l)\nprint(all(k[i]<=k[i+1] for i in range(499)), sum(k)==sum(l))',
}
if part('language') or part('files'):
    with tempfile.TemporaryDirectory() as d:
        exe = d + '/py'
        src = [f for g in ('*.c', 'py/*.c', 'extmod/*.c', 'shared/*/*.c') for f in glob.glob('../mpy129/' + g)] + glob.glob('../numpy/*.c') + ['../mpy/py/formatfloat.c', '../src/inflate.c']   # (decimals print as 1.9.4's do)
        objs = [d + '/%d.o' % i for i in range(len(src) + 1)]
        host = ['-D_DARWIN_C_SOURCE'] if sys.platform == 'darwin' else []
        def cc(a): return subprocess.run(['gcc', '-w', '-O1', '-DM2_HOST', '-DNDEBUG', '-I../mpy' if a[0].startswith('../mpy/') else '-I../mpy129'] + host + ['-c', a[0], '-o', a[1]], capture_output=True, text=True)
        bad = [r.stderr for r in POOL.map(cc, zip(src + ['pyharness129.c'], objs)) if r.returncode]
        if not bad: bad = [subprocess.run(['gcc', '-o', exe] + objs + ['-lm'], capture_output=True, text=True).stderr]
        check('language: the harness builds', os.path.exists(exe), bad)
        def both(a):
            i, (n, p) = a
            f = d + '/t%d.py' % i
            open(f, 'w').write(p)
            want = subprocess.run([sys.executable, '-W', 'ignore', f], capture_output=True, text=True).stdout
            got = subprocess.run([exe, d, 'import t%d' % i], capture_output=True, text=True, timeout=60).stdout
            return n, got, want
        for n, got, want in POOL.map(both, enumerate(PROGRAMS.items())): check('language: ' + n, got == want and want, '\nhere %s\nPC   %s' % (got, want))
        def h(*lines, **e): return subprocess.run([exe, d] + list(lines), capture_output=True, text=True, timeout=60, env=dict(os.environ, **e))
        r = h('def f(n): return f(n+1)', 'f(0)', 'print(5)')
        check('language: endless recursion is an error', r.returncode == 0 and '!RuntimeError' in r.stdout and r.stdout.endswith('5\n'), r.stdout)
        r = h('x=[0]*10**9', 'l=[]', 'while 1: l.append([0]*9999)', 'l=0', 'print(5)')
        check('language: no memory is an error', r.returncode == 0 and r.stdout.count('MemoryError') == 2 and r.stdout.endswith('5\n'), r.stdout)
        r = h('while 1: pass', 'print(6)', PY_AC='1000')
        check('language: AC stops a loop', r.returncode == 0 and 'KeyboardInterrupt' in r.stdout, r.stdout)

#--- 2. files --------------------------------------------------------------------------------------------
def files(name, script, files={}, want=None, out=None, **kw):
    r = Run(script, files, **kw)
    ok = r.rc == 0
    if want is not None:
        t = {k: v for k, v in r.tree.items() if k not in ('module.py', 'out.txt')}
        w = {k: v if v is None or isinstance(v, bytes) else v.encode('latin1') for k, v in want.items()}
        ok = ok and t == w
    if out is not None: ok = ok and r.out == out
    check('files: ' + name, ok, (r.rc, r.out, {k: v and v[:60] for k, v in r.tree.items() if k != 'module.py'}, r.log[-200:] if r.rc else ''))
    return r
TRY = '''import os, errno
o = open("out.txt", "w")
def t(f, *a):
    try: o.write(str(f(*a)) + "\\n")
    except OSError as e: o.write((errno.errorcode.get(e.errno) or (str(e.errno) if isinstance(e.errno, int) else str(e))) + "\\n")
    except Exception as e: o.write(repr(e) + "\\n")
'''
if part('files'):
    files('written and read back', 'with open("a.txt","w") as f:\n  f.write("one\\n")\n  f.write("two\\n")\nx=open("a.txt").read()\nopen("b.txt","w").write(x*2)', want={'a.txt': 'one\ntwo\n', 'b.txt': 'one\ntwo\none\ntwo\n'})
    files('not closed: written when the script ends', 'f=open("a.txt","w")\nf.write("x")', want={'a.txt': 'x'})
    files('... also after an error', 'f=open("a.txt","w")\nf.write("x")\n1/0', want={'a.txt': 'x'})
    files('... and when AC stops it', 'f=open("a.txt","w")\nf.write("x")\nwhile 1: pass', keys='NEXTTAB AC', want={'a.txt': 'x'})
    files('append', 'f=open("a.txt","a")\nf.write("3")\nf.close()\nopen("n.txt","a").write("q")', {'a.txt': '12'}, {'a.txt': '123', 'n.txt': 'q'})
    files('r+ changes a part', 'f=open("a.txt","r+")\nf.seek(1)\nf.write("XY")\nf.close()', {'a.txt': 'abcde'}, {'a.txt': 'aXYde'})
    files('w+ is read back', 'f=open("a.txt","w+")\nf.write("hello")\nf.seek(1)\nopen("out.txt","w").write(f.read(3)+str(f.tell()))', out='ell4')
    files('binary, every byte', 'open("a.bin","wb").write(bytes(range(256))*3)\nb=open("a.bin","rb").read()\nopen("out.txt","w").write(str(len(b))+str(b[255]))', want={'a.bin': bytes(range(256)) * 3}, out='768255')
    files('an odd size stays', 'open("a.txt","w").write("abc")', want={'a.txt': 'abc'})
    files('an empty file', 'open("a.txt","w")\n', want={'a.txt': ''})
    files('lines', 'o=open("out.txt","w")\nfor l in open("a.txt"): o.write(repr(l))\no.write(repr(open("a.txt").readlines()))\nf=open("a.txt")\nf.readline()\no.write(f.readline())', {'a.txt': 'a\r\nb\r\n\r\nc'}, out=r"'a\n''b\n''\n''c'['a\n', 'b\n', '\n', 'c']b" + '\n')
    files('... in binary as they are', 'open("out.txt","w").write(repr(open("a.txt","rb").read()))', {'a.txt': 'a\r\nb'}, out=r"b'a\r\nb'")
    files('CR LF stays in a file added to', 'open("a.txt","a").write("c")', {'a.txt': 'a\r\nb'}, {'a.txt': 'a\r\nbc'})
    files('print into a file', 'f=open("a.txt","w")\nprint("x",1,file=f)', want={'a.txt': 'x 1\n'})
    files('Latin-1 letters', 'open("a.txt","w").write(open("b.txt").read())', {'b.txt': 'caf\xe9'}, {'b.txt': 'caf\xe9', 'a.txt': 'caf\xe9'})
    files('100 KB', 'f=open("a.txt","w")\nfor i in range(10000): f.write("%09d\\n"%i)\nf.close()\nopen("out.txt","w").write(str(len(open("a.txt").read())))', out='100000')
    r = files('CSV to CSV', 'o=open("sum.csv","w")\nfor l in open("m.csv"):\n  n,*v=l.strip().split(",")\n  o.write("%s,%d\\n"%(n,sum(int(x) for x in v)))\no.close()', {'m.csv': 'Ann,1,2\nBo,30,4\n'}, {'m.csv': 'Ann,1,2\nBo,30,4\n', 'sum.csv': 'Ann,3\nBo,34\n'})
    files('folders', TRY + 'os.mkdir("D")\nos.mkdir("D/E")\nopen("D/E/a.txt","w").write("x")\nopen("/D/b.txt","w").write("y")\nopen("D\\\\c.txt","w").write("z")\nt(lambda:sorted(os.listdir("D")))\nt(os.listdir,"D/E")\nt(lambda:open("D/../D/./b.txt").read())\nt(os.path.isdir,"D/E")\nt(os.path.isfile,"D/b.txt")\nt(os.path.exists,"D/q")\nt(os.path.getsize,"D/b.txt")',
          want={'D/': None, 'D/E/': None, 'D/E/a.txt': 'x', 'D/b.txt': 'y', 'D/c.txt': 'z'}, out="['E', 'b.txt', 'c.txt']\n['a.txt']\ny\nTrue\nTrue\nFalse\n1\n")
    files('one not closed is there for what comes next', TRY + '''open("a.txt","w").write("one")
t(lambda:open("a.txt").read())
open("A.txt","a").write("two")
t(os.path.getsize,"/a.txt")
open("b.txt","w").write("b"); t(os.rename,"b.txt","c.txt"); t(os.path.exists,"b.txt")
open("d.txt","w").write("d"); t(os.remove,"d.txt")
open("m.py","w").write("v=7")
import m
t(lambda:m.v)
f=open("e.txt","w"); f.write("e"); os.remove("e.txt"); t(f.write,"x")
f=open("g.txt","w"); f.write("1"); open("g.txt","w").write("2")
t(lambda:len(os.listdir()))''', want={'a.txt': 'onetwo', 'c.txt': 'b', 'm.py': 'v=7', 'g.txt': '2'}, out="one\n6\nNone\nFalse\nNone\n7\nValueError('I/O operation on closed file',)\n6\n")
    files('the names of paths', TRY + 't(os.path.join,"a","b","c.txt")\nt(os.path.join,"a/","/b")\nt(os.path.basename,"a/b.txt")\nt(os.path.dirname,"a/b.txt")\nt(os.path.splitext,"a.b/c.tar.gz")\nt(os.path.splitext,"a.b/c")', out="a/b/c.txt\n/b\nb.txt\na\n('a.b/c.tar', '.gz')\n('a.b/c', '')\n")
    files('rename, remove, rmdir', 'import os\nos.rename("a.txt","D/b.txt")\nos.remove("c.txt")\nos.rmdir("E")\nos.rename("F","G")', {'a.txt': '1', 'c.txt': '2', 'D/': None, 'E/': None, 'F/x.txt': '3'}, {'D/': None, 'D/b.txt': '1', 'G/': None, 'G/x.txt': '3'})
    KEEP = {'a.txt': '1', 'b.txt': '2', 'D/x.txt': '3', 'E/': None}
    files('what cannot be done, and nothing is lost', TRY + '''t(open,"no.txt")
t(open,"no/a.txt","w")
t(open,"D","w")
t(open,"a.txt","x")
t(open,"a.txt","q")
t(open,"a.txt/b","w")
t(os.remove,"no.txt")
t(os.remove,"D")
t(os.rmdir,"D")
t(os.rmdir,"a.txt")
t(os.rmdir,"/")
t(os.rename,"a.txt","b.txt")
t(os.rename,"D","E/D")
t(os.rename,"D","D/D")
t(os.rename,"no","q")
t(os.mkdir,"D")
t(os.mkdir,"no/q")
t(open,"a:b","w")
t(open,"a.txt.","w")
t(open," a","w")
t(open,"x"*41,"w")
t(open,"","w")
t(os.listdir,"no")
t(os.listdir,"a.txt")
t(lambda:open("a.txt").write("x"))
t(lambda:open("a.txt","a").read())
f=open("a.txt"); f.close(); t(f.read); t(f.close)
''', KEEP, dict(KEEP, **{'D/': None}), out='ENOENT\nENOENT\nEISDIR\nEEXIST\n'
          "ValueError('mode: r, w, a or x, with b or + after it',)\nENOTDIR\n"
          'ENOENT\nEISDIR\n39\nENOTDIR\nEINVAL\nEEXIST\nEINVAL\nEINVAL\nENOENT\nEEXIST\nENOENT\nEINVAL\nEINVAL\nEINVAL\nEINVAL\nEISDIR\nENOENT\nENOTDIR\n'
          'not writable: open it with "w" or "a"\nnot readable: open it with "r"\n'
          "ValueError('I/O operation on closed file',)\nNone\n")
    files('chdir: open and os go from there', TRY + 't(os.chdir,"D")\nt(os.getcwd)\nopen("a.txt","w").write("in D")\nt(os.listdir)\nt(os.path.abspath,"../x/./y")\nf=open("late.txt","w")\nt(os.chdir,"..")\nt(os.getcwd)\nf.write("late")\nt(os.chdir,"no")\nt(os.chdir,"n.txt")\nt(os.chdir,"D/E")\nt(os.chdir,"../../..")\nt(os.getcwd)', {'D/E/': None, 'n.txt': '1'}, {'D/': None, 'D/E/': None, 'D/a.txt': 'in D', 'D/late.txt': 'late', 'n.txt': '1'}, out="None\n/D\n['E', 'a.txt']\n/x/y\nNone\n/\nENOENT\nENOTDIR\nNone\nNone\n/\n")
    r = Run('import os\nos.chdir("D")\nimport m\nopen("out.txt","w").write(str(m.v))', {'m.py': 'v=1', 'D/m.py': 'v=2'})
    check('files: chdir leaves an import as it was', r.tree.get('D/out.txt') == b'1', r.tree)
    files('walk, from the top', TRY + 'for d,ds,fs in os.walk("T"): o.write(d+" "+str(sorted(ds))+" "+str(sorted(fs))+"\\n")\nfor d,ds,fs in os.walk("T"):\n  o.write(d+"\\n")\n  if "a" in ds: ds.remove("a")\nt(lambda:list(os.walk("no")))', {'T/a/x': '1', 'T/b/': None, 'T/f': '2'}, out="T ['a', 'b'] ['f']\nT/a [] ['x']\nT/b [] []\nT\nT/b\n[]\n")
    files('walk, from the bottom: a tree deleted', 'import os\nfor d,ds,fs in os.walk("T",topdown=False):\n  for f in fs: os.remove(os.path.join(d,f))\n  os.rmdir(d)', {'T/a/b/x': '1', 'T/y': '2', 'k': 'k'}, {'k': 'k'})
    files('makedirs', TRY + 't(os.makedirs,"A/B/C")\nt(os.makedirs,"A/B")\nt(lambda:os.makedirs("A/B",exist_ok=True))\nt(os.makedirs,"f/x")\nt(os.makedirs,"f")\nt(os.makedirs,"P/Q/R/S")', {'f': '1'}, {'f': '1', 'A/': None, 'A/B/': None, 'A/B/C/': None, 'P/': None, 'P/Q/': None, 'P/Q/R/': None}, out='None\nEEXIST\nNone\nENOTDIR\nEEXIST\nEINVAL\n')
    files('replace', TRY + 'f=open("b","w"); f.write("open")\nt(os.replace,"a","b")\nt(os.replace,"c","c")\nt(os.replace,"c","D/d")\nt(os.replace,"no","b")\nt(os.replace,"b","D")\nos.sync()', {'a': 'A', 'b': 'B', 'c': 'C', 'D/d': 'old'}, {'b': 'A', 'D/': None, 'D/d': 'C'}, out='None\nNone\nNone\nENOENT\nEISDIR\n')
    files('... remove takes a half-written one along', 'import os\nos.remove("a")', {'a': '1', 'a.cgt': 'ha'}, {})
    files('stat by name, sync', TRY + 's=os.stat("a")\nt(lambda:(s.st_size,s.st_mode==0x8000,s[6]))\nf=open("b","w"); f.write("12"); os.sync()\nt(lambda:os.stat("b").st_size)', {'a': 'abc'}, out='(3, True, 3)\n2\n')
    files('capitals: one file', TRY + 't(os.path.exists,"A.TXT")\nt(open,"A.TXT","x")', {'a.txt': '1'}, {'a.txt': '1'}, out='True\nEEXIST\n')
    files('three folders deep, no more', TRY + 'for p in ("A","A/B","A/B/C","A/B/C/D"): t(os.mkdir,p)\nopen("A/B/C/x.txt","w").write("x")\nt(open,"A/B/C/D/x","w")', want={'A/': None, 'A/B/': None, 'A/B/C/': None, 'A/B/C/x.txt': 'x'}, out='None\nNone\nNone\nEINVAL\nEINVAL\n')
    files('an import from a folder', 'from lib.m import v\nimport lib.m\nopen("out.txt","w").write(str(v))', {'lib/m.py': 'v=41+1\n'}, out='42')
    r = Run('open("a.txt","w").write("new")\n', {'a.txt': 'old'}, SIM_FILEFAIL='write:-11')
    check('files: a full storage: an error, the old file whole', r.rc == 0 and r.tree['a.txt'] == b'old' and 'a.txt.cgt' not in r.tree, r.tree)
    files('not closed, then opened to write again: the first is written before', 'import os\nopen("a.txt","w").write("one")\nf=open("a.txt","w")\nopen("out.txt","w").write(str(os.path.getsize("a.txt")))\nf.write("two")', want={'a.txt': 'two'}, out='0')
    r = Run('open("a.txt","w").write("one")\ntry: f=open("a.txt","w")\nexcept OSError as e: print(e)\nprint("end")', SIM_FILEFAIL='write:-11')
    s = Run('print("[Errno 28] No space left on device: \'a.txt\'")\nprint("end")')
    check('files: ... and if there is no room, that is said where it is opened', r.rc == 0 and r.im.tobytes() == s.im.tobytes() and 'a.txt' not in r.tree, (r.rc, r.tree))
    r = Run('f=open("a.txt","w")\nf.write("one")\n', keys='NEXTTAB NEXTTAB NEXTTAB NEXTTAB')
    check('files: left open, and the script run again', r.rc == 0 and r.tree['a.txt'] == b'one' and set(r.tree) == {'a.txt', 'module.py'}, (r.rc, r.tree))
    files('2 MB in files never closed', 'b="x"*50000\nfor i in range(40): open("f%d.txt"%(i%4),"w").write(str(i)+b)', want={'f%d.txt' % i: str(36 + i) + 'x' * 50000 for i in range(4)})
    files('... and one the script still has goes on', 'b="x"*50000\nf=open("a.txt","w")\nf.write("1"+b)\nfor i in range(9): open("b.txt","w").write(b)\nf.write("2")', want={'a.txt': '1' + 'x' * 50000 + '2', 'b.txt': 'x' * 50000})
    files('many open at once', 'l=[open("f%d.txt"%i,"w") for i in range(20)]\nfor i,f in enumerate(l): f.write(str(i))', want={'f%d.txt' % i: str(i) for i in range(20)})

#--- 3. protected ----------------------------------------------------------------------------------------
if part('protected'):
    SAFE = {n: b'SAFE' + n.encode() for n in ('CG100P.LOG', 'CG100P.ZZZ', 'CUSTART.BIN', 'CUHOOKS.BIN', 'CUKEYS.BIN', 'PUTPART.BIN', 'CGOS.g3a', 'KhiCAS.g3a', '.CGMATHS.CGP', '.CGGIAC.CGP')}
    SAFE['@MainMem/PICT/x.g3p'] = b'mm'
    OPS = '''names = %r
bad = []
def no(what, f, *a):
    try: f(*a)
    except OSError as e:
        if "protected" in str(e) or (e.errno == 2 and what[1][0] == "r" and "NEW" in names[0]) or (names[0][0] == "." and e.errno in (2, 22)): return        # (a hidden file is not there for a script)
        bad.append((what, str(e))); return
    bad.append((what, "done"))
for n in names:
    for v in (n, "/" + n, n.lower(), n.upper(), "x/../" + n, "./" + n, n.replace("/", "\\\\"), "\\\\\\\\fls0\\\\" + n):
        for m in ("r", "w", "a", "r+", "w+", "x", "rb", "wb"):
            if m != "x": no((v, m), open, v, m)
        no((v, "remove"), os.remove, v)
        no((v, "rmdir"), os.rmdir, v)
        no((v, "rename"), os.rename, v, "z.bin")
        no((v, "over"), os.rename, "mine.txt", v)
        no((v, "mkdir"), os.mkdir, v)
        no((v, "replace"), os.replace, "mine.txt", v)
        no((v, "replaced"), os.replace, v, "z.bin")
        no((v, "chdir"), os.chdir, v)
o.write(repr(bad))
'''
    def guard(n):
        r = Run(TRY + OPS % [n], dict(SAFE, **{'mine.txt': 'mine'}))
        now = {k: v for k, v in r.tree.items() if k not in ('module.py', 'out.txt', '@MainMem/', '@MainMem/PICT/', 'CG100P.CFG', 'CG100P.VAR')}
        return n, r.rc == 0 and r.out == '[]' and all(now.get(k) == v for k, v in SAFE.items() if k != 'CG100P.LOG') and now.get('mine.txt') == b'mine' and not set(now) - set(SAFE) - {'mine.txt'}, (r.rc, r.out, sorted(now), r.log[-200:] if r.rc else '')
    for n, ok, why in POOL.map(guard, list(SAFE) + ['CG100P.NEW']): check('protected: ' + n, ok, why)
    r = Run(TRY + 't(os.mkdir,"D")\nopen("D/CG100P.CFG","w").write("mine")', SAFE)
    check('protected: only in the root: D/CG100P.CFG is any file', r.tree.get('D/CG100P.CFG') == b'mine', r.tree)
    r = Run(TRY + 't(lambda:open("CGOS.g3a","w"))', SAFE)
    check('protected: it says so', 'CGOS.g3a is protected' in r.out, r.out)
    r = Run(TRY + 't(os.listdir)', SAFE)
    check('protected: the OS\'s own folder is not listed', '@' not in r.out and 'CGOS.g3a' in r.out, r.out)

#--- 4. power --------------------------------------------------------------------------------------------
if part('power'):
    OLD, NEW = b'old ' * 20000, b'new!' * 21000
    W = 'f=open("d.txt","w")\nf.write("new!"*21000)\nf.close()\n'
    seen = set()
    for n in range(1, 90):              # (4 KB a step)
        r = Run(W, {'d.txt': OLD}, SIM_CUT=str(n), SIM_CUTIN='d.txt')
        left = {k: v for k, v in r.tree.items() if k.startswith('d.txt')}
        r2 = Run('o=open("out.txt","w")\nb=open("d.txt").read()\no.write(b[:4]+str(len(b)))', left)
        ok = r2.out in ('old 80000', 'new!84000')
        seen.add(r2.out)
        check('power: gone at step %d' % n, ok, (r2.out, {k: len(v) for k, v in left.items()}))
        if left.get('d.txt') == NEW and len(left) == 1: break
    check('power: both were met', seen == {'old 80000', 'new!84000'}, seen)

#--- 5. app ----------------------------------------------------------------------------------------------
if part('app'):
    S = 'f=open("module.py","a")\nf.write("#more\\n")\nf.close()\n'
    r = Run(S, keys='NEXTTAB BACK ALPHA ALPHA 1 TOOLS 2 3')
    t = r.tree['module.py'].decode()
    check('app: a script that changed its own file: the Editor has the new text', t.count('#more\n') == 1 and len(t) == len(S) + 7, t)
    r = Run('import os\nos.remove("module.py")\n', keys='NEXTTAB BACK TOOLS 2 3')
    check('app: ... that deleted it: it can be saved again', r.tree.get('module.py') == b'import os\nos.remove("module.py")\n', r.tree)
    r = Run('import time\na=time.ticks_ms()\ntime.sleep(2)\ntime.sleep_ms(500)\nd=time.ticks_diff(time.ticks_ms(),a)\nopen("out.txt","w").write(str(2500<=d<=2700))')
    check('app: a pause is as long as it says', r.out == 'True', r.out)
    r = Run('import time\nt=time.localtime()\nopen("out.txt","w").write("%d %d %s"%(len(t),time.mktime(t)-int(time.time()),type(time.time())))')
    check('app: time() and localtime() agree', re.fullmatch(r"8 (0|-1) <class 'float'>", r.out), r.out)
    r = Run('import time\ntry: time.sleep(100000)\nexcept KeyboardInterrupt: open("out.txt","w").write("stopped")', keys='NEXTTAB AC')
    check('app: AC ends a pause', r.rc == 0 and r.out == 'stopped', (r.rc, r.out))
    r = Run('n=input("n?")\nopen("out.txt","w").write(n*2)', keys='NEXTTAB 4 2 EXE')
    check('app: input()', r.out == '4242', r.out)
    r = Run('import sys\nopen("out.txt","w").write("%s %s %s"%(sys.implementation[1][:3],sys.platform,sys.version[:3]))')
    check('app: it is 1.29', r.out == '(1, 29, 0) cg100 3.4', r.out)
    DRAW = {'casioplot': 'from casioplot import *\nfor i in range(100): set_pixel(i,i,(255,0,0))\ndraw_string(20,9,"Hi",(0,0,255),"large")\nshow_screen()\n',
            'turtle': 'from turtle import *\nfor i in range(5):\n  forward(60)\n  left(72)\npencolor("red")\ncircle(30)\nwrite("ok")\n',
            'pyplot': 'from matplotlib.pyplot import *\nplot([1,2,3,4],[1,4,2,8])\nscatter([1,2,3],[3,2,1])\ngrid()\nshow()\n',
            'pyplot bars': 'import matplotlib.pyplot as p\np.bar([1,2,3],[4,5,2])\np.show()\n',
            'pyplot boxes': 'from matplotlib.pyplot import *\nhist([1,2,2,3,3,3,4])\nshow()\n',
            'casioplot, sizes': 'from casioplot import *\ndraw_string(0,0,"small abc 123",(0,0,0),"small")\ndraw_string(5,30,"medium",(255,0,255))\ndraw_string(5,60,"large gq",(0,128,0),"large")\nset_pixel(383,191)\nset_pixel(400,-5)\nfor x in range(60):\n  c=get_pixel(x,8)\n  set_pixel(x,120,c)\n  set_pixel(x,130,(x*4,255-x*4,128))\ndraw_string(5,140,str(get_pixel(3,130))+str(get_pixel(900,0)))\nshow_screen()\n',
            'casioplot, cleared': 'from casioplot import *\nset_pixel(9,9)\nclear_screen()\nfor i in range(192): set_pixel(i*2,i)\nshow_screen()\n',
            'casioplot, keys': 'from casioplot import *\nwhile 1:\n  k=getkey()\n  if k: break\ndraw_string(9,9,str(k),(0,0,0),"large")\nshow_screen()\n',
            'turtle, every way': 'from turtle import *\nspeed(0)\nshape("turtle")\npensize(3)\nfd(50)\nlt(90)\nforward(20)\nrt(45)\nbackward(30)\nbk(5)\nback(5)\nup()\ngoto(-100,40)\ndown()\npencolor("blue")\nwidth(1)\ncircle(20,180)\npenup()\nsetpos(60,-40)\npendown()\npencolor("green")\nsetheading(30)\nleft(10)\nright(20)\nfd(40)\npu()\nsetposition(-150,-60)\npd()\nseth(90)\nsetx(-120)\nsety(-30)\nwrite("abc")\n',
            'turtle, what it says': 'from turtle import *\nht()\nfd(30)\nlt(37)\nfd(41.5)\npenup()\nL=[pos(),position(),xcor(),ycor(),heading(),distance(10,20),towards(-30,5),isdown(),isvisible(),speed(),pensize(),width(),shape(),pencolor()]\nst()\nL+=[isvisible()]\nhideturtle()\nfor i,v in zip(range(20),L):\n  goto(-180,85-12*i)\n  write(str(v))\nshowturtle()\n',
            'turtle, again': 'from turtle import *\nfd(90)\nclear()\nlt(90)\nfd(30)\nreset()\nlt(45)\nfd(20)\nhome()\nfor i in range(36):\n  fd(i*2)\n  rt(91)\n',
            'pyplot, colours and signs': 'import matplotlib.pyplot as plt\nplt.axis([-1,6,-3,30])\nplt.grid()\nplt.plot([0,1,2,3],[1,3,9,27],"r")\nplt.plot([0,1,2,3],[2,4,6,8],color="green")\nplt.plot([1,2,3],[20,15,12],"bo")\nplt.plot([4],[4],"k+")\nplt.plot([0,5],[-2.5,1/3])\nplt.text(4,20,"Hello")\nplt.arrow(0,0,2,10)\nplt.scatter([5,5.5],[1.25,2.75])\nplt.show()\n',
            'pyplot, no axes': 'from matplotlib.pyplot import *\naxis("off")\nplot([0.001,0.002,0.0035],[1e5,2.5e5,1.7e5])\nshow()\n',
            'pyplot, a curve': 'from math import *\nfrom matplotlib.pyplot import *\nx=[i/10 for i in range(-31,32)]\nplot(x,[sin(t) for t in x])\nplot(x,[cos(t)/3 for t in x])\nprint(axis())\nshow()\n',
            'pyplot, classes': 'from matplotlib.pyplot import *\nhist([1.5,2.25,2.5,3,3.75,4,4.5,9],5)\nshow()\n',
            'pyplot, narrow bars': 'from matplotlib.pyplot import *\nbar([1,2,3,4],[0.5,1.75,-2,3],0.4)\nshow()\n'}
    if Run('import turtle', plus=False).im is not None:
        said = [set(re.findall(r'TEXT 6\d \d+ \.?(\w+)\(,*\)\n', Run('', plus=False, keys='CATALOG %d' % i + ' DOWN' * 60).log)) for i in (4, 5, 6)]
        for n, ws in zip(('matplotlib.pyplot', 'turtle', 'casioplot'), said):
            miss = [w for w in ws if not any(re.search(r'\b%s\(' % w, t) for t in DRAW.values())]
            check("app: every function of Casio's %s is drawn with" % n, len(ws) > 5 and not miss, (len(ws), miss))
        def draw(a):
            k = 'NEXTTAB 5' if 'keys' in a[0] else 'NEXTTAB'
            return a[0], Run(a[1], plus=False, keys=k), Run(a[1], keys=k)
        for n, a, b in POOL.map(draw, DRAW.items()):
            x, y = (np.asarray(i.im.crop((0, 24, 384, 216)) if i.im.size[0] == 384 else i.im) for i in (a, b))
            check("app: %s draws as Casio's" % n, x.shape == y.shape and (x == y).all() and len(np.unique(x.reshape(-1, 3), axis=0)) > 1, (x.shape, y.shape))

#--- 6. off ----------------------------------------------------------------------------------------------
if part('off'):
    r = Run('import os\nopen("a.txt","w")\n', plus=False, keys='NEXTTAB')
    check('off: no os module, no file', r.rc == 0 and set(r.tree) == {'module.py'}, r.tree)
    for m in ('os', 'time', 'json', 'sys'):
        a, b = Run('import %s\nfrom casioplot import *\nshow_screen()\n' % m, plus=False), Run('import nosuch\nfrom casioplot import *\nshow_screen()\n', plus=False)
        check('off: import %s is an error, as for any other name' % m, a.im and b.im and np.asarray(a.im).any(), '')
    r = Run('', plus=False, keys='CATALOG')
    check('off: no list of the + in the Catalog', not re.search(r'TEXT \d+ \d+ (os|time)\n', r.log) and 'Built-in' in r.log, r.log[-300:])
    SRC = open('../src/py_text.c').read()
    MODS = {(m or k): w.split() for k, m, w in re.findall(r'\{ PW_(\w+)(?: \| PW_ALL)?, (?:NULL|"(\w+)"), "([^"]*)" \}', SRC)}
    r = Run('', keys='CATALOG' + ' DOWN' * 31)
    check('on: every module is there', len(MODS) == 24 and all(re.search(r'TEXT \d+ \d+ %s\n' % n.lower(), r.log) for n in MODS), r.log[-300:])
    def words(keys, n):                 # the words of a Catalog list, all the way down
        return set(re.findall(r'TEXT \d+ \d+ (\S.*)\n', Run('', keys=keys + ' DOWN' * n).log))
    OS, TIME = {'import os', 'from os import *', 'os.', 'chdir()', 'getcwd()', 'listdir()', 'makedirs()', 'mkdir()', 'remove()', 'rename(,)', 'replace(,)', 'rmdir()', 'stat()', 'walk()'}, \
               {'import time', 'from time import *', 'time.', 'time()', 'localtime()', 'strftime()', 'asctime()', 'ctime()', 'monotonic()', 'perf_counter()', 'sleep()', 'sleep_ms()', 'ticks_ms()', 'ticks_diff(,)'}
    FILE = {'open(,)', 'with open:', '.close()', '.read()', '.readline()', '.readlines()', '.write()'}
    o, t = words('CATALOG 7', 24), words('CATALOG 8', 16)
    check('on: os has its words and open()\'s', OS | FILE <= o and not o & TIME, o)
    check('on: time has its words only', TIME <= t and not t & (OS | FILE), t)
    for i, n in enumerate(('Built-in', 'math', 'random', 'matplotlib.pyplot', 'turtle', 'casioplot', 'Symbol'), 1):
        a, b = (re.findall(r'TEXT 6\d \d+ (\S.*)\n', Run('', plus=p, keys=('CATALOG UP UP OK' if p and n == 'Symbol' else 'CATALOG %d' % i) + ' DOWN' * 170).log.split('KEY OK' if p and n == 'Symbol' else 'KEY %d' % i)[-1]) for p in (False, True))    # (the + has Symbol at the bottom: the list it is chosen from is not counted)
        more = set(MODS.get(n.upper(), []))
        a, b = [list(dict.fromkeys(re.sub(r'(matplotlib\.pyplot impo).*', r'\1', w) for w in l)) for l in (a, b)]     # (Casio's one cut word: V210GLIDE's cut is a letter longer)
        check('on: %s is as with the + off%s' % (n, ', and what 1.29 has more' if more else ''), [x for x in b if x not in more or x in a] == a and set(b) - set(a) == more - set(a) and len(set(a)) > 5, set(a) ^ set(b))
    #    each word of the lists is one its module has (a .word: something the module makes)
    q = 'import kandinsky,ion,array,binascii,cmath,collections,datetime,errno,fractions,functools,gc,heapq,io,itertools,json,re,statistics,string,struct,sys,os,time,math,random\nD=datetime.datetime(2026,1,2)\nT=[open("out.txt","w"),io.StringIO(),D,D-D,collections.deque([],3),fractions.Fraction(1,2),re.match("a","a"),statistics.NormalDist()]\nbad=[]\n'
    head, got = q, []
    for part_ in range(3):                  # (a script may not be longer than Casio's limit)
        q = head
        for m, ws in list(MODS.items())[part_::3]:
            for w in ws:
                w = w.split('(')[0]
                q += ('if not any([hasattr(t,"%s") for t in T]): bad.append("%s")\n' % (w[1:], w) if w[0] == '.' else '%s\n' % w if w == 'open' else 'try: %s.%s\nexcept AttributeError: bad.append("%s.%s")\n' % (m.lower(), w, m, w))
        r = Run(q + 'T[0].write("bad:"+" ".join(bad))\n')
        got.append(r.out or r.log[-400:])
    check('on: the modules have the words of their lists', got == ['bad:'] * 3, got)
    # ... and a word goes into the Editor whole
    r = Run('', keys='ALPHA ALPHA CATALOG 8 OK TOOLS 2 3')
    check('on: a word goes into the script', b'import *' in r.tree['module.py'] or len(r.tree['module.py']) > 2, r.tree)

#--- 7. builds -------------------------------------------------------------------------------------------
if part('builds'):
    cm = open('../CMakeLists.txt').read()
    check('builds: CMakeLists has both', 'mpy/py/*.c' in cm and 'mpy129/py/*.c' in cm)
    check('builds: the test build copies it', re.search(r'for d in .*mpy129 numpy;', open('../../tools/build-codemap-test.sh').read()))
    check('builds: its licence', 'The MIT License' in open('../mpy129/LICENSE').read())
    if os.path.exists('../CGOS.g3a'):
        b = open('../CGOS.g3a', 'rb').read()
        t = partfiles.unpacked('../CGOS.g3a').get('pyplus', b'')             # (V200CORE: a part of CG100+, a file beside it)
        check('builds: CGOS.g3a in what the loader copies to RAM, with 1.29', len(b) <= 0x377000 and b'v1.29.0' in t and b'pystack exhausted' in t, len(b))
print('py129test: passed %d of %d' % (passed, total))
