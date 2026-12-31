"""V210FORMALL: a form's answer page has the answers alone; how they are found is in its Show Working (the page used to have both, one
under the other). For a suite that asks for both: with_work() gives the log of an answer page with what its Working says after it, all
as drawn after the last key. The suite's keys stay as they are.

    log = with_work(log, lambda more: the log of the same keys and these after them)"""
import re

WORK_NEXT = '(its Working:)'            # between the two: what must not be on the answer page is looked for before it
MORE = ['UP', 'EXE'] + ['DOWN'] * 40        # from the first answer to Show Working, into it, to its end


def with_work(log, again):
    at = log.rfind('KEY ')
    last = log[at:] if at >= 0 else log
    if not re.search(r'^TEXT -?\d+ -?\d+ Show Working$', last, re.M) and log.rfind('\nLOOKANS\t') <= log.rfind('\nLOOKROW\t'): return log       # (it may be further down)
    if re.search(r'^TEXT -?\d+ -?\d+ (Tools|Working.*)$', last, re.M): return log
    if len(re.findall(r'^LOOKANS\t', last, re.M)) > 30: return log
    more = again(list(MORE))
    keys = [m.start() for m in re.finditer(r'^KEY ', more, re.M)]
    if len(keys) < len(MORE): return log
    return log + 'TEXT 0 0 ' + WORK_NEXT + '\n' + '\n'.join(l for l in more[keys[-len(MORE) + 1]:].splitlines() if not l.startswith('KEY ')) + '\n'
