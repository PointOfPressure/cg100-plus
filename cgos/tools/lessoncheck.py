#!/usr/bin/env python3
"""Every lesson of Show Me played to its end in the simulator, and its last screen compared with the lesson's see: lines. build.sh runs it
(tools/selftest-sums.py), so a lesson that no longer gets to its answer stops the build; tests/v210showtest.py uses it too.

    lessoncheck.py [SIM] [name ...]     the names of cgos/lessons/ that end otherwise, and what they show"""
import concurrent.futures
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mklessons                                                                # noqa: E402

PLAIN = {b'\x7fP': 'i', b'\x87': '-', b'\x90': 'x', b'\xe6\xf1': 'y', b'\xe6\xf0': 'y', b'\xe5\x4e': '-', b'\xe5\xde': 'n', b'\xe5\xd0': '0', b'\xe5\xd1': '1', b'\xe5\xd2': '2',
         **{v: k for k, v in mklessons.CODES.items()}}


def decode(t):
    b = re.sub(r'\\x([0-9a-f]{2})', lambda g: chr(int(g[1], 16)), t).encode('latin-1')
    out, i = '', 0
    while i < len(b):
        for n in (2, 1):
            if b[i:i + n] in PLAIN:
                out += PLAIN[b[i:i + n]]
                break
        else:
            n = 1
            out += chr(b[i])
        i += n
    return out


def play(sim, i, keys='PLAY', turn=False, **env):
    """(the program's end, the log)"""
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update({'SIM_SHOW': '%d%s' % (i, ',turn' if turn else ''), 'SIM_TEXTLOG': '1', 'SIM_MATHLOG': '1', 'SIM_FIELDLOG': '1', **env})
    p = subprocess.run([sim] + keys.split(), env=e, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=300)
    return p.returncode, p.stdout, p.stderr.decode('latin-1')


def screen(log):
    """what the last screen says, under the bar"""
    last = log[log.rfind('KEY show'):]
    got = []
    for m in re.finditer(r'^(TEXT|MATH|FIELD) (-?\d+) (-?\d+) (.*)$', last, re.M):
        if int(m[3]) > 12:
            t = decode(m[4])
            if t not in got[-1:]:
                got.append(t)
    return re.sub(r'\s+', ' ', ' '.join(got))


def flat(s):
    return re.sub(r'\s+', '', s.replace('−', '-'))


def wrong(sim, i, lesson, **env):
    """'' or what is not as the lesson says"""
    rc, out, log = play(sim, i, **env)
    if rc or len(out) < 1000:
        return 'it ended with code %d: %s' % (rc, log[-200:])
    if 'KEY show-leave' in log or log.count('KEY show ') < 1:
        return 'it did not play'
    s = screen(log)
    miss = [t for t in lesson['see'] if flat(t) not in flat(s)]
    return 'not there: %s | the screen: %s' % (miss, s[:600]) if miss else ''


def main():
    args = sys.argv[1:]
    sim = args.pop(0) if args and os.path.exists(args[0]) else os.path.join(HERE, '../sim/build/sim')
    todo = [(i, l) for i, l in enumerate(mklessons.lessons()) if not args or l['name'] in args]
    # (HOME's order is the country's: the United States' is the one most unlike the United Kingdom's; a question type begins in its form)
    runs = [(i, l, c) for i, l in todo for c in (('uk',) if l['form'] else ('uk', 'int', 'us'))]
    with concurrent.futures.ThreadPoolExecutor(int(os.environ.get('CG_JOBS', 8))) as ex:
        bad = {}
        for (i, l, c), w in zip(runs, ex.map(lambda p: wrong(sim, p[0], p[1], SIM_COUNTRY=p[2]), runs)):
            if w:
                bad.setdefault(l['name'], '(%s) %s' % (c, w))
        bad = list(bad.items())
    for n, w in bad:
        print('%s: %s' % (n, w))
    print('%d of %d lessons end as they say' % (len(todo) - len(bad), len(todo)))
    return bool(bad)


if __name__ == '__main__':
    sys.exit(main())
