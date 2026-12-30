#!/usr/bin/env python3
"""noexamtest: 1.0.0 never blocks on CASIO's Exam Mode (Sayer, 18 Dec 2026).

  src   the removed examlock files are gone; lib/sys.c's cg_init has no exam check;
        none of the old examlock identifiers or refusal text is back in lib/,
        cgos/src/ or cgos/sim/; apps.c still uses the ordinary stub for Exam Mode.
  bin   when cgos/CGOS.g3a or .CGGIAC.CGP is built, the old refusal text is not
        in the calculator build either.

    tests/noexamtest.py
"""
import os, re, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
passed = total = 0


def check(name, ok, what=''):
    global passed, total
    total += 1
    passed += bool(ok)
    print('%s %-28s %s' % ('ok  ' if ok else 'FAIL', name, what))


def body(src, head):
    i = src.find(head)
    if i < 0:
        return ''
    j = src.find('\n}\n', i)
    return src[i:j]


# 1. the examlock files are gone
gone = [not os.path.exists(os.path.join('..', '..', x))
        for x in ('lib/exam.c', 'lib/exam.h', 'cgos/tests/examtest.py', 'cgos/tests/examcalc.py')]
check('files-gone', all(gone), 'lib/exam.* and the old exam test files stay removed')

# 2. cg_init does not ask exam_state / cg_exam_allowed
sysc = open('../../lib/sys.c').read()
init = body(sysc, 'bool cg_init(void)')
check('cg_init-no-exam', bool(init) and 'exam' not in init.lower(),
      'cg_init has no exam check')

# 3. no old identifiers or refusal text in the sources
pat = re.compile(r"cg_exam_allowed|cg_exam_say|cg_exam_text|cg_exam_state|CG_EXAM|SIM_EXAM|"
                 r"IsExamMode|doesn't run in Exam Mode|0xA0B20000|0x95ff|0x95FF|0x9505|"
                 r"EXAM_SLOT|EXAM_OFF|EXAM_ON|exam_state|exam_log|EXAM_LOG")
# LOCK: CG100+ still never refuses to run in Exam Mode. These only read the OS's record: the power-on
# password is not asked in it, and the off hook leaves the restart at ON out (it loses what was typed)
READS = {'../src/exam.h', '../src/lockui.c', '../src/lock.h'}
hits = []
for root in ('../../lib', '../src', '../sim'):
    for dp, _, fs in os.walk(root):
        for f in fs:
            if not f.endswith(('.c', '.h', '.py', '.sh')):
                continue
            p = os.path.join(dp, f)
            if p in READS:
                continue
            try:
                s = open(p, encoding='utf-8', errors='replace').read()
            except OSError:
                continue
            for m in pat.finditer(s):
                hits.append('%s: %s' % (os.path.relpath(p), m.group(0)))
check('source-no-examlock', not hits, '; '.join(hits[:5]) or 'old examlock names and refusal text absent')

# 4. the flash log address is not read anywhere
loghits = []
for root in ('../../lib', '../src', '../sim'):
    for dp, _, fs in os.walk(root):
        for f in fs:
            if os.path.join(dp, f) not in READS and f.endswith(('.c', '.h')) and 'A0B20000' in open(os.path.join(dp, f), errors='replace').read():
                loghits.append(os.path.join(dp, f))
check('no-exam-log-read', not loghits, '; '.join(loghits) or 'no 0xA0B20000 log reader but exam.h (LOCK)')

# 5. the Exam Mode HOME app is the ordinary stub, not a refusal
appsc = open('../src/apps.c').read()
# (V200KINFIX: the stub is no function at all: apps.c declares it weak and app_coming() shows a pop-up; nothing may define it)
defs = [f for f in sorted(os.listdir('../src')) if f.endswith('.c')
        and re.search(r'^(static |__attribute__\(\(weak\)\) )?os_next_t exam_run\(void\)\s*\{', open('../src/' + f, errors='replace').read(), re.M)]
check('exam-app-stub', 'os_next_t exam_run(void) __attribute__((weak));' in appsc and not defs and
      "doesn't run in Exam Mode" not in appsc,
      'Exam Mode stays an ordinary app that is not built: no code of its own %s' % defs)

# 6. the built calculator files carry no refusal text (when present)
for tag, path in (('bin-normal', '../CGOS.g3a'), ('bin-giac', '../.CGGIAC.CGP')):
    p = path
    if os.path.exists(p):
        d = open(p, 'rb').read()
        ok = b"doesn't run in Exam Mode" not in d
        what = 'no refusal text in %s' % os.path.basename(path)
    else:
        ok, what = True, '%s not built here' % os.path.basename(path)
    check(tag, ok, what)

print('noexamtest: passed %d of %d' % (passed, total))
sys.exit(0 if passed == total else 1)
