#!/usr/bin/env python3
"""V210CODESPACE: the GitHub Codespace (.devcontainer/) and the simulator's page (sim/page.py).
  1. the machine   pinned, an ordinary user, nothing secret, every package that GitHub's own tests install
  2. the page      every key of sim.c is on it once; it says when the letters are a stand-in's, and only then; what it shows is, pixel
                   for pixel, what the simulator draws; a wrong key, an option instead of a key and a simulator that fails give words
  3. the texts     the commands in README and docs/DEVELOPING.md are files that can be run
    python3 tests/v210codespacetest.py [-v]"""
import io, json, os, re, subprocess, sys, urllib.error, urllib.request
import scratch
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(HERE + '/../..')
sys.path.insert(0, HERE + '/../sim')
import page as P
V = '-v' in sys.argv
passed = total = 0
read = lambda f: open(os.path.join(ROOT, f), encoding='utf-8').read()


def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok: print('ok  ' if ok else 'FAIL', name, '' if ok else info)


# ---- 1. the machine
raw, docker = read('.devcontainer/devcontainer.json'), read('.devcontainer/Dockerfile')
dev = json.loads(re.sub(r'^\s*//.*$', '', raw, flags=re.M))
check('the image is pinned by its digest', re.findall(r'^FROM (\S+)$', docker, re.M) and all(re.search(r'ubuntu-24\.04@sha256:[0-9a-f]{64}$', i) for i in re.findall(r'^FROM (\S+)$', docker, re.M)))
check('an ordinary user', dev.get('remoteUser') == 'vscode' and dev.get('containerUser') != 'root')
check('the toolchain, once', dev.get('onCreateCommand') == 'tools/get-toolchain.sh' and not {'postStartCommand', 'postAttachCommand', 'postCreateCommand'} & set(dev))
check('no secrets, no rights, no larger machine asked for', not {'secrets', 'privileged', 'capAdd', 'runArgs', 'mounts', 'hostRequirements', 'features', 'containerEnv', 'remoteEnv'} & set(dev), list(dev))
check('extensions: C and Python', dev['customizations']['vscode']['extensions'] == ['ms-vscode.cpptools', 'ms-python.python'])
check('the page\'s port, not public', dev['forwardPorts'] == [8100] and 'visibility' not in raw and "'--port', type=int, default=8100" in read('cgos/sim/page.py'))
# (what GitHub's machines get: tools/ci-host.sh, less what only they use, and by pip what Ubuntu has as packages)
want = [p for p in re.search(r'PACKAGES="(.*)"', read('tools/ci-host.sh'))[1].split() if p not in ('python3-pip', 'zstd')]
want += [{'pillow': 'python3-pil', 'numpy': 'python3-numpy', 'sympy': 'python3-sympy'}[p] for p in re.findall(r'^(\w+)==', read('tools/ci-python.txt'), re.M) if p != 'mpmath']      # (python3-sympy brings that)
check('every package GitHub\'s tests install', not set(want) - set(docker.split()), set(want) - set(docker.split()))

# ---- 2. the page
names = re.findall(r'\{"(\w+)",K_\w+\}', re.search(r'names\[\] = \{(.*?)\n\};', read('cgos/sim/sim.c'), re.S)[1])
keys = [k[0] for r in P.ROWS for k in r]
check('every key of the simulator, once', len(names) > 45 and sorted(names) == sorted(keys), set(names) ^ set(keys))


def start(**env):
    e = {k: v for k, v in os.environ.items() if not k.startswith(('CG100_OS', 'SIM_'))}
    p = subprocess.Popen([sys.executable, HERE + '/../sim/page.py', '--port', '0'], env={**e, **env}, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    said = ''
    for l in p.stdout:
        said += l
        m = re.search(r'http://127\.0\.0\.1:(\d+)/', l)
        if m: return p, m[0], said
    p.wait()
    return p, None, said


def ask(url, keys=None):
    try:
        with urllib.request.urlopen(url, None if keys is None else keys.encode(), timeout=120) as r: return r.status, r.read()
    except urllib.error.HTTPError as e: return e.code, e.read()


def drawn(keys, **env):
    store = scratch.path('store'); subprocess.run(['rm', '-rf', store]); os.mkdir(store)
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    r = subprocess.run([P.SIM] + keys.split(), stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                       env={**e, 'CG100_OS': HERE + '/../sim/build/standin.bin', 'SIM_APP': 'os', 'SIM_PANEL': '1', 'SIM_FULLDEF': '1', 'SIM_STORE': store, **env})
    return Image.open(io.BytesIO(r.stdout)).convert('RGB').tobytes()


p, url, said = start()
try:
    check('it starts', url, said)
    if url:
        text = ask(url)[1].decode()
        check('it says that the letters are not the calculator\'s', "Not the calculator's own letters" in text and 'look different' in said)
        check('a button for every key', re.findall(r'data-k="(\w+)"', text) == keys)
        seen = set()
        for k in ('', '1', '1 1 PLUS 2 EXE', '1 1 FRAC 3 RIGHT PLUS 1 FRAC 6 EXE', 'CATALOG', 'SHIFT AC', 'DOWN DOWN RIGHT:800', '5'):
            code, png = ask(url + 'screen', k)
            im = Image.open(io.BytesIO(png)) if code == 200 else None
            check('[%s]: what the simulator draws' % k, im and im.size == (396, 224) and im.tobytes() == drawn(k), code)
            seen.add(png)
        check('and not one screen for all', len(seen) >= 7, len(seen))
        check('the same keys again: the same screen (nothing is kept)', ask(url + 'screen', '1 1 PLUS 2 EXE') == ask(url + 'screen', '1 1 PLUS 2 EXE'))
        for k, no in ('1 FOO', 'FOO'), ('--cas x', '--cas'), ('1:99999999', '1:99999999'), ('CRASH', 'CRASH'):
            check('[%s] is no key' % k, ask(url + 'screen', k) == (422, b'There is no key ' + no.encode()))
        check('no other file is served', ask(url + 'page.py')[0] == 404 and ask(url + '../sim.c')[0] == 404)
finally: p.terminate(); p.wait()

p, url, said = start(CG100_OS=HERE + '/../sim/build/standin.bin', SIM_THEME='dark')
try:
    check('with an OS image: no word about a stand-in', url and 'calculator\'s own letters' not in ask(url)[1].decode() and 'look different' not in said, said)
    check('SIM_THEME counts', url and Image.open(io.BytesIO(ask(url + 'screen', '1')[1])).tobytes() == drawn('1', SIM_THEME='dark') != drawn('1'))
finally: p.terminate(); p.wait()
p, url, said = start(CG100_OS=scratch.path('none.bin'))
check('an OS image that isn\'t there: it says so', not url and p.returncode and 'there is no file' in said, said)
bad = scratch.path('sim')
for body, words in ('echo oops >&2; exit 3', 'oops'), ('kill -SEGV $$', 'crashed (signal 11)'):
    with open(bad, 'w') as f: f.write('#!/bin/sh\n%s\n' % body)
    os.chmod(bad, 0o755)
    P.SIM = bad
    r = P.screen(['1'], 'x')
    check('a simulator that fails: ' + words, isinstance(r, str) and words in r, r)

# ---- 3. the texts
for f in ('README.md', 'docs/DEVELOPING.md'):
    t = read(f)
    check(f + ': the link', re.search(r'https://codespaces\.new/(PointOfPressure|Kin1009)/cg100-plus', t))
    for c in ('cgos/sim/page.py', './build.sh cgos', 'cgos/tests/run.sh --public cqtest'):
        check('%s: %s' % (f, c), '\n    ' + c in t and os.access(os.path.join(ROOT, c.split()[0]), os.X_OK))
t = read('docs/DEVELOPING.md')
check('the files for the calculator: all of one build', 'cgos/CGOS.g3a cgos/CG*.CGP' in t and 'from the same build' in t)
check('README links to a heading that is there', '#in-the-browser-github-codespaces' in read('README.md') and '\n## In the browser (GitHub Codespaces)\n' in t)
check('AGENTS.md names it', '.devcontainer/' in read('AGENTS.md'))
print('passed %d of %d' % (passed, total))
