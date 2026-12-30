#!/usr/bin/env python3
"""What has passed already, for run.sh: notes in CG_TESTED_DIR under the name of the tree (git's id of all the files), so that the same
files needn't be tested twice. Only what was committed is noted, and only if every build that the suites load is of this code.
    tested.py builds           says which builds are missing or not of this code (exit 1)
    tested.py has SUITE...     exit 0: these passed on this very tree
    tested.py note SUITE...    they did (every suite of baseline.txt: a full pass, the note <tree>; else <tree>.some)
    tested.py full [COMMIT]    exit 0: that commit (HEAD) had a full pass; prints when"""
import os, re, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
DIR = os.environ.get('CG_TESTED_DIR') or os.path.expanduser('~/.cache/cg100-tested')
BUILDS = (('cgos/CGOS.g3a', './build.sh cgos'), ('cgos/.CGGIAC.CGP', 'tools/build-giac.sh'), ('cgos/CGOS-cmtest.g3a', 'tools/build-codemap-test.sh'),
          ('hwbig/HwBig.g3a', 'CG_ROM_MIB=8 ./build.sh hwbig'), ('hwbig/HwBigF.g3a', 'CG_ROM_MIB=8 ./build.sh hwbig'))
GIAC = ('cgos/giac', 'cgos/parts-info.json', 'tools/build-giac.sh')     # V200GIAC: all that giac's file is made of here; build-giac/of says of which commit
CODE = ('cgos/src', 'cgos/giac', 'cgos/assets', 'cgos/mpy', 'cgos/mpy129', 'cgos/numpy', 'cgos/tools', 'cgos/CMakeLists.txt', 'cgos/parts-info.json', 'lib', 'hwbig', 'build.sh', 'tools')


def git(*a):
    p = subprocess.run(['git', '-C', ROOT, *a], capture_output=True, text=True)
    return p.stdout.strip() if p.returncode == 0 else None


def suites():
    return {l.split()[0] for l in open(HERE + '/baseline.txt') if len(l.split()) == 3}


def clean(new='-uno'): return git('status', '--porcelain', new) == ''


def builds():
    """[(file, how it is built, why it won't do)]. With uncommitted changes only a missing one is known to be wrong"""
    bad, tidy = [], clean()
    for f, how in BUILDS:
        p = os.path.join(ROOT, f)
        if not os.path.exists(p): bad.append((f, how, 'missing')); continue
        if f.endswith('.CGP'):
            of = os.path.join(ROOT, 'build-giac', 'of')
            c = open(of).read().strip() if os.path.exists(of) else ''
            if tidy and (not c or git('diff', '--quiet', c, 'HEAD', '--', *GIAC) is None): bad.append((f, how, 'not of this code'))
            continue
        m = re.search(rb'CGBUILD:([-.\w/]+)', open(p, 'rb').read())
        # what git describe says (build.sh): a commit; once there is a release's tag, v2.0.0-3-g<commit>, and at the tag itself v2.0.0
        c = re.search(r'-(?:g?([0-9a-f]{7,})|(v\d+(?:\.\d+)+))-\d{4}-\d{4}$', m[1].decode()) if m else None
        if tidy and (not c or b'-dirty-' in m[1] or git('diff', '--quiet', c[1] or c[2], 'HEAD', '--', *CODE) is None): bad.append((f, how, 'not of this code'))
    return bad


def main(k, a):
    tree = lambda c='HEAD': git('rev-parse', '--verify', '-q', c + '^{tree}')
    note = os.path.join(DIR, tree() or '-')
    if k == 'builds':
        bad = builds()
        for f, how, why in bad: print('%s is %s: %s' % (f, why, how))
        return bool(bad)
    if k == 'full':
        p = os.path.join(DIR, tree(*a[:1]) or '-')
        if not os.path.exists(p): return 1
        print(open(p).read().strip()); return 0
    if k == 'has':
        some = open(note + '.some').read().split() if os.path.exists(note + '.some') else []
        return not (a and clean('-unormal') and (os.path.exists(note) or set(a) <= set(some)))
    if k == 'note':
        if not clean('-unormal') or builds(): return 1
        os.makedirs(DIR, exist_ok=True)
        if set(a) >= suites(): open(note, 'w').write(time.strftime('%Y-%m-%d %H:%M full pass\n'))
        else: open(note + '.some', 'a').write(' '.join(a) + '\n')
        return 0
    print(__doc__); return 2


if __name__ == '__main__': sys.exit(int(main((sys.argv[1:2] or [''])[0], sys.argv[2:])))
