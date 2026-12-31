#!/usr/bin/env python3
"""V200EDGES: a row that only partly fits on a scrolled page is drawn cut at the page's edge, not left white (REPORT-v200edges.md).

 gaps     every page of v200edges_pages.txt scrolled to its end and back, as it is, with Full Screen, with Large Text and with both:
          no row's place is white at the top or the bottom (v200edgescan.py), and the page did scroll
 outside  what is cut stays in its page: the title above it, the tabs under it and the black edge round the frame don't change
 vanilla  with the + off the same keys show, to the pixel of the whole panel but the edge round the frame, what they showed
          before V200EDGES (v200edges_vanilla.txt; --update with SIM=<that simulator> writes it)
 slide    the list's animation moves the cut rows too: in its steps no place is white that a row goes through

    tests/v200edgestest.py [-v] [--update]
Prints 'passed N of M'."""
import collections, glob, hashlib, os, shutil, subprocess, sys, tempfile
import os; os.environ['SIM_ROWS'] = '1'      # the forms' rows in the engine's order, with its labels in the log (formview.c)
import scratch
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from v200edgescan import HERE, SIM, bounds, files_store, frames, gaps, pages
VERB, UPDATE = '-v' in sys.argv, '--update' in sys.argv
REF = os.path.join(HERE, 'v200edges_vanilla.txt')
MODES = {'normal': {}, 'full': {'SIM_FULL': '1'}, 'large': {'SIM_LARGE': '1'}, 'full large': {'SIM_FULL': '1', 'SIM_LARGE': '1'}}
P, passed, total = pages(), 0, 0


def check(name, ok, info=''):
    global passed, total
    total += 1; passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, '' if ok else str(info)[:300]))


def page(a):
    """gaps, whether it scrolled, and whether anything outside the page changed"""
    n, mode, st = a
    app, keys, scroll, files, given = P[n]
    full = 'SIM_FULL' in MODES[mode]
    rc, F = frames(app, keys, scroll, MODES[mode], st if files else None)
    if rc or len(F) != len(scroll) + 1: return 'exit %d, %d frames' % (rc, len(F)), False, ''
    out = ''
    if not full:
        edge = np.ones((224, 396), bool); edge[4:220, 6:390] = False
        if (F[:, edge] != 0).any(): out = 'the edge round the frame'
    y0, y1 = bounds(F, full, given)
    if y1 == (201 if full else 197):        # tabs: the bar is the first frame's (its rows, not only its first one)
        if (F[:, y1:y1 + 23] != F[0, y1:y1 + 23]).any(): out = out or 'the tab bar'
    return gaps(F, full, given)[0], bool((F[1:] != F[:-1]).any()), out


def vanilla(a):
    n, st = a
    app, keys, scroll, files, _ = P[n]
    rc, F = frames(app, keys, scroll, {'SIM_VANILLA': '1'}, st if files else None)
    return '%s %d %s' % (n, rc, hashlib.sha1(F[:, 4:220, 6:390].tobytes()).hexdigest()[:16])


def slide(a):
    """the pictures of one key's animation (its rows are h high), and which are not the old rows and the new ones moved"""
    n, k, h, full = a
    app, keys, scroll, _, given = P[n]
    app, *more = app.split()
    def shots(m):
        d = tempfile.mkdtemp(prefix='v200edges_')
        e = {x: y for x, y in os.environ.items() if not x.startswith('SIM_') or x == 'SIM_ROWS'}
        e.update(SIM_APP=app, SIM_RAD='1', SIM_MENUANIM='1', SIM_ANIMDIR=d, SIM_ANIMLOG='1', **dict(x.split('=') for x in more))
        if full: e['SIM_FULL'] = '1'
        r = subprocess.run([SIM] + keys + scroll[:m], env=e, capture_output=True, timeout=300)
        s = [np.frombuffer(open(f, 'rb').read()[-224 * 396 * 3:], np.uint8).reshape(224, 396, 3) for f in sorted(glob.glob(d + '/*.ppm'))]
        shutil.rmtree(d)
        return s, [l.split()[1] for l in r.stderr.decode('latin-1').splitlines() if l.startswith('ANIM ')]
    (a, la), (b, lb) = shots(k - 1), shots(k)
    steps = b[len(a):]
    # a step shows the old rows moved by o and, where they run out, the new ones: so too in the last rows of the page
    end, top = (224, 48) if full else (220, 52)
    def marks(s): s = s[:, 30:300].astype(int).sum(2); return abs(s - s[:, :1]) > 90
    old, new, bad = marks(a[-1]), marks(b[-1]), []
    for i, s in enumerate(steps):
        m, fit = marks(s), []
        for o in range(h + 1):
            want = np.array([old[y + o] if y + o < end else new[y + o - h] for y in range(top, end)])
            wrong = (want != m[top:end]).sum(1) > 6
            fit.append((int(wrong.sum()), int(wrong[-8:].sum())))
        if min(fit)[0] > 12 or min(fit)[1] > 1: bad.append((i, min(fit)))
    return lb[len(la):], bad


if __name__ == '__main__':
    st = files_store()
    jobs = [(n, m, st) for m in MODES for n in P]
    with ProcessPoolExecutor(int(os.environ.get('CG_JOBS', 8))) as ex:
        for (n, m, _), (g, moved, out) in zip(jobs, ex.map(page, jobs)):
            check('gaps %s, %s: every cut row is drawn' % (n, m), g == [] and moved, g if g else 'it did not scroll')
            check('outside %s, %s' % (n, m), not out, out)
        now = list(ex.map(vanilla, [(n, st) for n in P]))
        if UPDATE: open(REF, 'w').write('\n'.join(now) + '\n')
        ref = open(REF).read().splitlines()
        for w, r in zip(now, ref + [''] * len(now)): check('vanilla %s' % w.split()[0], w == r, (w, r))
        S = [('system', 8, 24, True), ('system', 9, 24, True), ('system-cgplus', 9, 24, True), ('database', 3, 48, False)]
        for (n, k, _, full), (kinds, blank) in zip(S, ex.map(slide, S)):
            check('slide %s, key %d: the list scrolls' % (n, k), 'scroll' in kinds, kinds)
            check('slide %s, key %d: the row at the edge is there in every step' % (n, k), not blank, blank)
    shutil.rmtree(st, ignore_errors=True)
    print('passed %d of %d' % (passed, total))
    sys.exit(passed != total)
