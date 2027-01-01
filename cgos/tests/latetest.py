#!/usr/bin/env python3
"""The late packs (src/coldstr.h): the constants of the files that CMakeLists.txt lists as LATE are not there until
LATE(name) has unpacked them, and the simulator, where they are always there, would not notice a way in that forgets it.
    tests/latetest.py [-v]
1. ways in   what other files use of a pack: only functions that ask LATE() first, or that read no constant (NONE), and
             the tables in READ, by files that ask themselves.
2. the start a simulator whose packs can't be read until LATE() asks for them: it starts, and shows the same screens as the
             ordinary one in the apps that use them; no pack is asked for by the start itself.
3. the parts (PARTS)  code and constants of these can be closed: here one is, whenever another opens and nothing on the stack runs in
             it or in a part that calls it (the calculator does that when it needs the memory). A function of it that other files
             call opens it again, as its stub in the core does (lib/coldlink.py); anything else of it that is touched while it is closed faults.
             From every screen of one to every screen of another and back, all the text drawn on the way is the ordinary
             simulator's; and at each closing all of the memory is searched for pointers into the part that goes: only its own files may keep one.
Prints 'passed N of M'."""
import bisect, functools, glob, os, re, shutil, subprocess, sys, tempfile
import scratch
from concurrent.futures import ThreadPoolExecutor
from sciplay import LET
os.chdir(os.path.dirname(os.path.abspath(__file__)))
VERB = '-v' in sys.argv
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))

LATE = dict(x.split('=') for x in re.search(r'\n  LATE (.*)', open('../CMakeLists.txt').read()).group(1).replace('${CGOS_PYPLUS}', 'pyplus=mpy129/*.obj').split())       # (and mpy/py/formatfloat.c, below)
SHARE = [n for x in re.search(r'\n  PARTS (.*)', open('../CMakeLists.txt').read()).group(1).split() for n in x.split('=')[1].split(',')]      # (the parts: src/parts.h)
SRC = {n: sorted(f for q in p.split(',') for f in glob.glob('../' + q[:-4] + ('' if q.endswith('.c.obj') else '.c'))) for n, p in LATE.items()}
SRC['python'] += [f for f in glob.glob('../mpy/py/*.c') if not f.endswith('/formatfloat.c')]
SRC['pyplus'] = sorted(glob.glob('../mpy129/*.c') + glob.glob('../mpy129/py/*.c') + glob.glob('../mpy129/extmod/*.c') + glob.glob('../mpy129/shared/*/*.c')) + ['../mpy/py/formatfloat.c']
NUMPY = lambda f: '/numpy/' in f            # (V210NUMPY: compiled as 1.29's own files, sim/build.sh)
objpath = lambda f: 'py129_numpy_' + os.path.basename(f) if NUMPY(f) else ('py129_' + f[len('../mpy129/'):].replace('/', '_')) if '/mpy129/' in f else ('py_' if '/mpy/' in f else '') + os.path.basename(f)
READ = {('x_solve.c', 'xf_forms')}
SCI = ('bio', 'chem', 'phys', 'gcse')
SUBJ = {('sci_core.c', os.path.basename(f)[:-2]) for n in SCI for f in SRC[n]}      # (its table of subjects: read after LATE_TAKE, 3. below)
ADDR = {('subject.c', 'sci_' + n) for n in SCI}        # (its address only, for sci_run)
SCIENCES = {f for _, f in SUBJ}         # (they run only inside sci.c, and use its functions freely)
SCIENCES = {f + '.c' for f in SCIENCES}
KEEP = re.compile(r'part_keep_')        # (PART_KEEP: what the core's copies are made from when it is linked)
obj = lambda f: '../sim/build/obj%s/%s.o' % ('py129', objpath(f)[6:-2]) if '/mpy129/' in f or NUMPY(f) else '../sim/build/obj%s/%s.o' % ('py' if '/mpy/' in f else '', os.path.basename(f)[:-2])

#--- 1. ways in
@functools.lru_cache(None)
def nm(o): return [l.split() for l in subprocess.run(['nm', o], capture_output=True, text=True).stdout.splitlines()]
every = sorted(glob.glob('../sim/build/obj/*.o') + glob.glob('../sim/build/objpy/*.o') + glob.glob('../sim/build/objpy129/*.o'))
for name, files in SRC.items():
    own = {os.path.normpath(obj(f)) for f in files}
    check('%s: its files' % name, files and all(os.path.exists(o) for o in own), own)
    defined = {s[2]: s[1] for o in own for s in nm(o) if len(s) == 3 and s[1] in 'TRDB'}
    text = '\n'.join(open(f, encoding='latin1').read() for f in files)
    text += ''.join('\n' + open('../src/' + i, encoding='latin1').read() for i in sorted(set(re.findall(r'\n#include "(\w+\.inc)"', text))) if os.path.exists('../src/' + i))     # (a file's own code kept beside it)
    used = {}
    for o in every:
        if os.path.normpath(o) in own: continue
        for s in nm(o):
            if (s[0] == 'U' or s[0] == 'w' and os.path.basename(o) != 'sim.o') and s[1] in defined and not (name == 'sci' and os.path.basename(o)[:-2] + '.c' in SCIENCES): used.setdefault(s[1], set()).add(os.path.basename(o)[:-2] + '.c')
    check('%s: used by other files' % name, used)
    for s, by in sorted(used.items()):
        if defined[s] == 'T' and name in SHARE:
            check('%s: %s has a stub (%s)' % (name, s, ', '.join(sorted(by))), True)
        elif defined[s] == 'T':
            body = re.search(r'\n[a-z][^\n;]*\b%s\([^;{]*\)(?: */\*[^\n]*?\*/)?\s*\{(.*?\n.*?\n.*?\n)' % s, text, re.S)
            check('%s: %s asks first (%s)' % (name, s, ', '.join(sorted(by))), body and 'LATE(%s);' % name in body.group(1), body and body.group(1))
        elif defined[s] == 'R':
            check('%s: the table %s only where it is asked for' % (name, s), KEEP.match(s) or all((f, s) in READ | SUBJ | ADDR for f in by), by)
    if name in SHARE:           # (in the build that runs from flash Casio's file calls can't see a part's memory: they are the core's, with its own buffers)
        # (V210PACK: Spreadsheet's and Database's files go through these, which copy the name, and a buffer that isn't on the heap: lib/files.c, is_p1)
        copied = {'file_' + x for x in 'delete find mkdir read_part size write_exact write_part_exact'.split()} if name in ('sheet', 'data') else set()
        check('%s: calls no file function' % name, not [s for o in own for s in nm(o) if s[0] == 'U' and re.match(r'file_|cg_world|gint_world', s[1]) and s[1] not in copied], own)
for f, s in sorted(ADDR):
    code = re.sub(r'/\*.*?\*/', '', open('../src/' + f, encoding='latin1').read(), flags=re.S)
    check('%s takes only the address of %s' % (f, s), re.findall(r'\b%s\b' % s, code) and len(re.findall(r'\b%s\b' % s, code)) == len(re.findall(r'sci_run\(&%s\)' % s, code)))
for f, s in sorted(READ):
    code = open('../src/' + f, encoding='latin1').read()
    fn = [b for b in re.split(r'\n}\n', code) if re.search(r'\b%s\b' % s, re.sub(r'/\*.*?\*/', '', b, flags=re.S))]
    check('%s asks before it reads %s' % (f, s), fn and all(0 <= b.find('LATE(') < re.search(r'= *&?%s\b' % s, b).start() for b in fn))

#--- 2. a simulator that faults
HOOK = '''#define _GNU_SOURCE
#include <malloc.h>
#include <signal.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <ucontext.h>
#include <unistd.h>
#include "coldstr.h"
bool mpy_running(void), mpy129_running(void);
%s
static void look(late_t const *p, int start);
static struct { late_t *p; char const *name; int part; unsigned long needs; } pack[];     /* (needs: the parts it calls, by their bits) */
static void *const ways[];              /* the functions of parts that other files call */
static void open_it(int k, char const *how);
static void fault(int s, siginfo_t *i, void *c)
{
    char *at = i->si_addr;
    if(((ucontext_t *)c)->uc_mcontext.gregs[REG_RIP] == (long)at)
        for(int k = 0; pack[k].p; k++) if(pack[k].part && at >= (char *)pack[k].p->ram && at < (char *)pack[k].p->ram + pack[k].p->len)
            for(int w = 0; ways[w]; w++) if(ways[w] == at) { open_it(k, "stub"); return; }
    fprintf(stderr, "LATE fault at %%p from %%p\\n", i->si_addr, (void *)((ucontext_t *)c)->uc_mcontext.gregs[REG_RIP]);
    _exit(99);
}
__attribute__((constructor)) static void hide(void)
{
    struct sigaction a = { .sa_sigaction = fault, .sa_flags = SA_SIGINFO };
    sigaction(SIGSEGV, &a, NULL);
    if(getenv("LATE_LOOK")) mallopt(M_PERTURB, 0xa5);       /* (what is freed is overwritten: only what is in use is looked at) */
    %s
}
static char const *name(late_t const *p) { return %s; }
static struct { unsigned long *q, v; } was[64];      /* the C library's own numbers that look like one, there before main */
static int nwas;
static void look(late_t const *p, int start)           /* pointers into it, in everything writable but the stack */
{
    FILE *f = fopen("/proc/self/maps", "r");
    char l[400], r[8], w[300];
    unsigned long a, b;
    while(fgets(l, sizeof l, f)) {
        w[0] = 0;
        if(sscanf(l, "%%lx-%%lx %%7s %%*s %%*s %%*s %%299s", &a, &b, r, w) < 3 || r[1] != 'w' || r[0] != 'r' || (w[0] == '[' && strcmp(w, "[heap]")) || strstr(w, ".so")) continue;
        /* (on a Mac, where Rosetta runs this: its own tables have the addresses of all code that ran, above what an x86-64 program can have, and the
           stack has no name. On a PC neither line leaves anything out) */
        extern void *__libc_stack_end;
        if(a >> 47 || (a <= (unsigned long)__libc_stack_end && (unsigned long)__libc_stack_end < b)) continue;
        if(start && a < 1UL << 32) continue;
        for(unsigned long *q = (unsigned long *)a; (unsigned long)q < b; q++)
            if(*q >= (unsigned long)p->ram && *q < (unsigned long)p->ram + p->len && q != (unsigned long *)&p->ram) {
                int i = 0;
                if(start) { if(nwas < 64) { was[nwas].q = q; was[nwas++].v = ~*q; } continue; }
                while(i < nwas && (was[i].q != q || was[i].v != ~*q)) i++;
                if(i == nwas) fprintf(stderr, "LATE pointer %%s %%lx %%s %%lx\\n", name(p), (unsigned long)q, w[0] == '[' ? "heap" : "static", *q);
            }
    }
    fclose(f);
}
%s
/* the parts that something runs in: an address of its on the stack (an old one left there too: then it stays open, that is all) */
static int uses[64];             /* (counted below) */
static unsigned long running(void)
{
    extern void *__libc_stack_end;
    unsigned long here = 0, *end = __libc_stack_end;
    unsigned long on = 0;
    if(&here > end || end - &here > 1L << 20) return ~0ul;       /* (an interpreter's own stack) */
    for(unsigned long *q = &here; q < end; q++)
        for(int k = 0; pack[k].p; k++) if(pack[k].part && !(on >> k & 1) && *q >= (unsigned long)pack[k].p->ram && *q < (unsigned long)pack[k].p->ram + pack[k].p->len) {
            /* (where a function starts is no place to return to: it is what fault() left there when it opened the part, and how much of that
               stays depends on the processor. On some the sciences' engine was never closed for it.) Nor is the start of its memory, which is
               what open_it() gave mprotect(): there is no code in the first page (PAD) */
            if(*q == (unsigned long)pack[k].p->ram) continue;
            int w = 0;
            while(ways[w] && (unsigned long)ways[w] != *q) w++;
            if(!ways[w]) on |= 1ul << k;
        }
    for(int k = 0; pack[k].p; k++) if(*pack[k].p->done && ((!strcmp(pack[k].name, "python") && mpy_running()) || ((!strcmp(pack[k].name, "pyplus") || !strcmp(pack[k].name, "numpy")) && mpy129_running()))) on |= 1ul << k;
    for(int k = 0; pack[k].p; k++) if(uses[k]) on |= 1ul << k;
    for(int n = 0; n < 4; n++) for(int k = 0; pack[k].p; k++) if(on >> k & 1) on |= pack[k].needs;
    return on;
}
/* and those whose tables are in use, as parts.c counts them */
bool late_test_uses(late_t const *p, int more)
{
    for(int k = 0; pack[k].p; k++) if(pack[k].p == p && pack[k].part && *p->done) { uses[k] += more; return true; }
    return false;
}
static void open_it(int k, char const *how)
{
    late_t const *p = pack[k].p;
    if(*p->done) return;
    unsigned long on = pack[k].part ? running() : ~0ul;
    for(int o = 0; pack[o].p; o++) {
        late_t const *over = pack[o].p;
        if(!pack[o].part || o == k || !*over->done || (on | pack[k].needs) >> o & 1) continue;
        if(getenv("LATE_LOOK")) look(over, 0);
        *over->done = 0;
        mprotect(over->ram, over->len, PROT_NONE);
        fprintf(stderr, "LATE gone %%s\\nLATE turn %%s %%s\\n", pack[o].name, pack[o].name, pack[k].name);
    }
    *p->done = 1;
    mprotect(p->ram, p->len, PROT_READ | PROT_EXEC);
    fprintf(stderr, "LATE unpacked %%s\\nLATE by %%s\\n", pack[k].name, how);
}
void late_unpack(late_t const *p, late_t const *over) { for(int k = 0; pack[k].p; k++) if(pack[k].p == p) open_it(k, "LATE"); }
void late_test_open(char const *n) { for(int k = 0; pack[k].p; k++) if(!strcmp(pack[k].name, n)) open_it(k, "asked"); }
void late_test_peek(bool on) { for(int k = 0; pack[k].p; k++) if(!*pack[k].p->done) mprotect(pack[k].p->ram, pack[k].p->len, on ? PROT_READ : PROT_NONE); }
bool late_test_is_open(late_t const *p) { return !p || *p->done; }
uint8_t *late_copy(late_t const *p) { return NULL; }
'''
# the shared packs at addresses that no number in memory looks like by chance (near 0x777777 every grey of a picture did)
# (from 0x136d1000 on: the top byte of every address is no letter, so no four letters of a text look like a pointer; "F=ma" did)
AT = ['-Wl,--section-start=late_%s=%#x' % (n, 0x136d1000 + 0x400000 * i) for i, n in enumerate(SHARE)]
PAD = '__attribute__((section("late_%s"), aligned(4096))) char const late_%s_%s[4096] = { 1 };\n'
tmp = tempfile.mkdtemp()
try:
    open(tmp + '/head.c', 'w').write(''.join(PAD % (n, n, 'head') for n in SRC))
    open(tmp + '/tail.c', 'w').write(''.join(PAD % (n, n, 'tail') for n in SRC))
    # who calls whom, and where: from the object files, as lib/coldlink.py does
    order = list(SRC)
    inside = {n: {s[2]: s[1] for f in SRC[n] for s in nm(obj(f)) if len(s) == 3 and s[1] in 'TRDB'} for n in SHARE}
    calls_, ways = {n: set() for n in SHARE}, set()
    for o in every:
        me = next((n for n in SHARE if os.path.normpath(o) in {os.path.normpath(obj(f)) for f in SRC[n]}), None)
        for s in nm(o):
            if s[0] in 'Uw':
                for n in SHARE:
                    if n != me and inside[n].get(s[1]) == 'T':
                        ways.add(s[1])
                        if me: calls_[me].add(n)
    table = ''.join('extern char const %s[];\n' % w for w in sorted(ways)) + 'static void *const ways[] = { %s, 0 };\n' % ', '.join('(void *)' + w for w in sorted(ways))
    table += 'static __typeof__(pack[0]) pack[] = { %s, { 0 } };\n' % ', '.join('{ &late_%s, "%s", %d, %dul }' % (n, n, n in SHARE, sum(1 << order.index(x) for x in calls_.get(n, ()))) for n in order)
    decl = ''.join('extern char const late_%s_head[], late_%s_tail[]; static int32_t done_%s; late_t late_%s = { 0 };\n' % (n, n, n, n) for n in SRC)
    init = ''.join('late_{0}.ram = (uint8_t *)late_{0}_head; late_{0}.done = &done_{0}; late_{0}.len = late_{0}_tail - late_{0}_head; if({1} && getenv("LATE_LOOK")) look(&late_{0}, 1); mprotect(late_{0}.ram, late_{0}.len, PROT_NONE); '.format(n, int(n in SHARE)) for n in SRC)
    open(tmp + '/hook.c', 'w').write(HOOK % (decl, init, ' : '.join('p == &late_%s ? "%s"' % (n, n) for n in SRC) + ' : "?"', table))
    base = 'gcc -w -O1 -fno-pie -fno-merge-constants -DM2_HOST -DCG_LATE_TEST'.split()
    def cc(a):
        n, f = a
        o = '%s/%s.o' % (tmp, objpath(f)[:-2])
        fl = ['-DNDEBUG', '-I../mpy129'] if '/mpy129/' in f or NUMPY(f) else ['-DNDEBUG', '-I../mpy'] if '/mpy/' in f else '-DSIM_COST_ON -I../sim -I../src -include fxprintf.h -DSIM_WRAP_TEXT'.split()
        rc = subprocess.run(base + fl + ['-c', f, '-o', o]).returncode
        if n: rc |= subprocess.run(['objcopy', '--rename-section', '.rodata=late_' + n] + (['--rename-section', '.text=late_' + n] if n in SHARE else []) + [o]).returncode
        return rc, o
    jobs = [(n, f) for n, fs in SRC.items() for f in fs] + [('', '../src/coldstr.c'), ('', '../src/parts.c'), ('', '../src/sci_core.c')]        # (sci_core.c: it has the subjects' packs)
    with ThreadPoolExecutor(int(os.environ.get("SIM_JOBS", "6"))) as ex: made = list(ex.map(cc, jobs))
    mine = {os.path.normpath(obj(f)) for _, f in jobs}
    rest = [o for o in every if os.path.normpath(o) not in mine]
    pads = []
    for f in ('head', 'hook', 'tail'):
        pads.append('%s/%s_.o' % (tmp, f))
        made.append((subprocess.run(['gcc', '-w', '-fno-pie', '-DCG_LATE_TEST', '-I../src', '-c', '%s/%s.c' % (tmp, f), '-o', pads[-1]]).returncode, ''))
    # (-z now: bound at its first call, a function of the C library leaves all registers on the stack, how and where depends on the processor;
    # running() took an old address among them for a call in progress, and on GitHub's machines Python was never closed for the Solve forms)
    rc = subprocess.run(['gcc', '-w', '-no-pie', '-Wl,-z,now', '-Wl,--wrap=os_text', '-Wl,--wrap=m2_draw', '-Wl,--wrap=m2_draw_color', '-Wl,-Map=' + tmp + '/map', *AT, '-o', tmp + '/sim', pads[0], pads[1]]
                        + [o for _, o in made if o] + rest + ['../sim/build/assets.o', pads[2], '-lm']).returncode
    check('the simulator with hidden packs builds', not any(r for r, _ in made) and not rc)
    env = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    env['SIM_LANGDIR'] = os.path.abspath('../sim/build')        # (the languages' files lie beside the ordinary one)
    def shot(exe, runs, **more):        # (runs: keys, then keys after the next start, on the same storage)
        st = tempfile.mkdtemp(dir=tmp)
        got = []
        for keys in runs:
            r = subprocess.run([exe] + keys.split(), capture_output=True, env=dict(env, SIM_APP='os', SIM_STORE=st, **more))
            err = r.stderr.decode('latin1')
            got.append((r.returncode, r.stdout, set(re.findall('LATE unpacked (\\w+)', err)), err[-200:], err))
        return got
    W = lambda s: 'CATALOG ' + ' '.join('DOT' if c == ' ' else LET[c] for c in s)
    CHEM, BIO, CSCI = (W(s) + ' OK' for s in ('CHEMISTRY', 'BIOLOGY', 'COMPUTER SCIENCE'))        # (a subject's own screens, by its name)
    SEARCH = {'catalog'}        # (of the parts it has the names in the core: PART_KEEP; the sciences' engine too: sci_core.c)
    FORMS = SEARCH | {'sci'}
    # keys from HOME, and the packs they need; ('a', 'b'): b after the next start
    WAYS = [('', set()), ('1 1 PLUS 2 EXE', None), ('SETTINGS', None), ('CATALOG', None), (W('MASS'), SEARCH), (W('MASS') + ' OK', SEARCH | {'data'}),
            (W('NORMAL') + ' OK', SEARCH | {'stat'}), ('SQRT', {'data'}), ('UP LEFT OK', None), (CHEM, FORMS | {'chem'}),
            (BIO + ' OK OK', FORMS | {'bio', 'fview'}), (CSCI + ' OK', SEARCH | {'cs'}), (CSCI + ' OK OK TOOLS OK UP OK', SEARCH | {'cs', 'fview'}), (W('EIGENVALUES') + ' OK', SEARCH | {'furth', 'solve', 'fview', 'flook'}), (W('SECOND COLLISION') + ' OK', SEARCH | {'furth', 'solve', 'fview', 'flook'}), (W('KRUSKAL') + ' OK TOOLS OK UP OK', SEARCH | {'cs', 'disc', 'rfn', 'fview'}), ('0 ' + W('KRUSKAL')[8:] + ' OK', None), (W('SELF TEST') + ' OK', SEARCH | {'test'}), (W('PRACTISE') + ' OK', SEARCH | {'pract', 'solve'}), (W('SHOW ME') + ' OK OK', SEARCH | {'show'}), ('0 ' + W('DECISION')[8:] + ' UP OK OK OK', None), (W('SLOPE') + ' OK', None), (W('SLOPE') + ' OK XTT EXE 0 EXE 1 EXE EXE TOOLS 1 RIGHT BACK TOOLS 3', None), (W('EPIDEMIC') + ' OK 7 NEXTTAB TOOLS 5 BACK TOOLS 3 RIGHT HOME 5 NEXTTAB', None), (W('FLOATING') + ' OK', None), ('XTT TOOLS OK', None), ('2 TOOLS', None), ('2 TOOLS 1 1 2 0 EXE NEXTTAB', None),
            ('POW', set()), ('POW CATALOG', set()), ('POW NEXTTAB 2 POW 1 0 EXE', {'pyplus'}), ('POW NEXTTAB SHIFT ALPHA ' + W('IMPORT NUMPY')[8:] + ' EXE', {'pyplus', 'numpy'}), ('1 CATALOG', {'catalog'}), ('1 5 SHIFT VARIABLE 3 1 EXE FORMAT DOWN OK TOOLS OK', {'catalog', 'units', 'sheet'}), ('1 5 SHIFT VARIABLE 1 7 OK', {'catalog', 'units'}), ('1 CATALOG 1 OK', {'catalog'})]
    # the sciences' engine (V210SCIENGINE): a search for a form, a subject's row or My Subjects leaves it closed; the form opens it
    WAYS += [(W(w) + o, SEARCH | n) for w, p in (('TITRATION', 'chem'), ('MITOTIC', 'bio'), ('RESISTIVITY', 'phys')) for o, n in (('', set()), (' BACK', set()), (' OK', {'sci', p, 'fview'}))]
    WAYS += [(BIO + ' OK OK DOWN 5 EXE 2 EXE 1 EXE NEXTTAB OK', FORMS | {'bio', 'fview', 'rfb', 'rfn', 'tex'})]
    WAYS += [(W('PRACTISE'), SEARCH), (W('PHYSICS'), SEARCH), (W('MY SUBJECTS') + ' OK', SEARCH)]
    WAYS += [('HOME ' + k + e, None) for k in ('0', '1', '2', '3', '4', '5', '6', '7', '8', '9', 'XTT', 'FRAC', 'SQUARE', 'EXP', 'COMMA', 'SIN', 'COS')
             for e in ('', ' OK', ' TOOLS', ' TOOLS OK', ' TOOLS DOWN DOWN OK', ' CATALOG', ' VARIABLE', ' OK 2 EXE 3 EXE')]
    WAYS += [('%s %s' % (app, t), None) for app in ('4', '4 1 EXE 2 EXE 5 EXE', '3', '3 OK') for t in ('TOOLS', 'TOOLS 1', 'TOOLS 2', 'TOOLS 3', 'TOOLS 4', 'TOOLS 5', 'NEXTTAB TOOLS', 'NEXTTAB TOOLS 1', 'NEXTTAB TOOLS 2', 'NEXTTAB TOOLS 3')]
    jobs = [(k, n, {}) for k, n in WAYS] + [('POW NEXTTAB 2 POW 1 0 EXE', {'python'}, {'SIM_VANILLA': '1'})]
    for k in (W('MASS') + ' OK', CHEM + ' OK OK', '2 TOOLS 1 1 2 0 EXE', '0', '0 OK', '1 CATALOG', 'POW NEXTTAB', '2 DOWN OK'):
        for lang in ('fr', 'it'): jobs.append((k, None, {'SIM_LANG': lang}))
        for then in ('', 'HOME', '1 1 PLUS 2 EXE', 'SQRT', 'SHIFT BACK'): jobs.append(((k + ' PAUSE=3000', then), None, {}))
    # Menu Numbers on (V200MENUNUM): the badges are drawn, and a row opened, from the menus that are in packs too
    # the reading letters (V200FONT): each size when it is asked for, over a subject's page, a note and Help
    for keys, need in ((W('KRUSKAL') + ' OK TOOLS OK UP OK', SEARCH | {'cs', 'disc', 'fview'}),):
        jobs += [(keys + ' ' + k, need | {'rfn', p}, {}) for k, p in (('PLUS', 'rfl'), ('MINUS', 'rfs'), ('PLUS MINUS DOWN', 'rfl'))]
    jobs += [(k, None, {'SIM_MENUNUM': '1'}) for k in ('2 3', '3 DOWN 2', CHEM + ' 3', CSCI + ' 2', BIO + ' ALPHA SIN')]
    # CAS (Experimental) and its documents, off by default
    CAS = 'SHIFT CATALOG SQRT XTT MUL OK'
    jobs += [(k, None, {'SIM_CASHOME': '1'}) for k in (CAS, CAS + ' XTT SQUARE MINUS 1 EXE', CAS + ' CATALOG', 'SQRT DOWN DOWN OK TOOLS 4')]
    # TeX Typing: a typed line's own drawer, with the largest letters
    jobs += [(k, {'catalog', 'tex', 'texl', 'texin'} if k[0] == '1' else None, {'SIM_TEXTYPE': '1'}) for k in ('1 1 FRAC 2 RIGHT MUL SIN XTT RPAR LEFT LEFT DEL', '1 SQRT 8 EXE UP', '5 XTT SQUARE MUL 2 EXE UP', '7 2 MUL 3')]
    # V210FONTS: everything smooth: the large letters and the maths of the typed line are packs too
    jobs += [(k, {'catalog', 'rfs', 'rfn', 'rfb', 'rfm'} if k[0] == '1' else None, {'SIM_FONTS': '111120'}) for k in ('1 1 FRAC 2 RIGHT PLUS SQRT 3 EXE', '4 1 EXE 2 EXE', '5 XTT SQUARE EXE', 'SQRT', CHEM)]
    def pair(j):
        runs = j[0] if isinstance(j[0], tuple) else (j[0],)
        return shot('../sim/build/sim', runs, **j[2]), shot(tmp + '/sim', runs, **j[2])
    with ThreadPoolExecutor(int(os.environ.get("SIM_JOBS", "6"))) as ex: res = list(ex.map(pair, jobs))
    for (keys, need, more), (A, B) in zip(jobs, res):
        for a, b in zip(A, B):
            check('[%s]%s: the same screen%s' % (keys, more or '', '' if need is None else ', unpacks ' + str(sorted(need))),
                  a[0] == b[0] == 0 and a[1] and a[1] == b[1] and need in (None, b[2]), (a[0], b[0], a[1] == b[1], sorted(b[2]), b[3] if b[0] else ''))
    for th in ('1', '6'):
        a, b = shot('../sim/build/sim', ('',), SIM_THEME=th), shot(tmp + '/sim', ('',), SIM_THEME=th)
        check('the start in theme %s unpacks nothing' % th, a[0][1] == b[0][1] and not b[0][2], b[0][2])
    #--- 3. the parts
    sciences = [n for n in SHARE if n in SCI and any(os.path.getsize(obj(f)) > 20000 for f in SRC[n])]      # (not one still without forms)
    A = [W('TANGENT') + ' OK', W('PROJECTILE') + ' OK 2 0 EXE 3 0 EXE NEXTTAB', W('SOLVE') + ' OK', W('EIGENVALUES') + ' OK 2 COMMA 1 EXE 1 COMMA 2 EXE NEXTTAB', '2 TOOLS OK', '4 1 EXE 2 EXE 5 EXE TOOLS', '1 1 PLUS 2 EXE TOOLS DOWN OK']
    B = [CHEM, CHEM + ' OK OK 1 EXE 2 EXE 3 EXE NEXTTAB', CHEM + ' DOWN OK DOWN OK', BIO + ' OK OK 5 EXE', W('TITRATION') + ' OK 1 EXE NEXTTAB TOOLS', W('PHOTOSYNTHESIS') + ' OK TOOLS OK', 'SQRT DOWN DOWN DOWN OK']
    # (Physics and GCSE Maths, once their files have forms; that one with its exam board only)
    LT = 'SHIFT CATALOG ' + ' '.join(LET[c] for c in 'LESS') + ' DOWN EXE'
    MORE = {'phys': [(W('RESISTIVITY') + ' OK 1 EXE', {})],
            'gcse': [(k, {'SIM_BOARD': '2'}) for k in (W('PYRAMID') + ' OK 1 EXE', W('GCSE') + ' OK OK OK 1 EXE', W('INEQUALITY') + ' OK 2 XTT ' + LT + ' 6 EXE NEXTTAB TOOLS EXE', W('HISTOGRAM') + ' OK TOOLS OK')]}
    # a script, a sum in the interpreter; the symbolic maths from Calculate; the formula forms
    B += ['POW NEXTTAB 2 POW 1 0 EXE', '1 XTT SQUARE SHIFT LPAR 9 EXE']
    B += [CSCI + ' DOWN DOWN OK OK TOOLS OK UP OK']        # (Computer Science: a trace table)
    B += ['EXP DOWN OK DOWN DOWN 1 EXE 2 EXE', 'EXP DOWN TOOLS 1', 'COMMA TOOLS 2 1 EXE']        # (Financial: its rows, what one is; Geometry: a triangle's first corner)
    B += ['SQRT DOWN DOWN OK TOOLS 4 2 EXE DOWN DOWN DOWN RIGHT']        # (a document of My files: a slider moved, all of it again)
    B += [W('CAS') + ' OK 2 XTT PLUS XTT EXE CATALOG 1 2 XTT PLUS 1 EXE', W('CAS') + ' OK SHIFT CATALOG DOWN FORMAT EXE']        # (CAS: sums, the menus, the list)
    B += [W('CAS') + ' OK 1 FRAC 0 EXE VARIABLE', W('CAS') + ' OK XTT SQUARE SHIFT LPAR 9 EXE TOOLS 9 HOME ' + W('CAS') + ' OK TOOLS 7 1']      # (why there is no answer, the letters; a page of CAS and back)
    # Casio's apps (V210PACK): each with something typed and worked out, and a menu of its
    C = ['2 OK OK 1 EXE 2 EXE 3 EXE 4 EXE 5 EXE 6 EXE NEXTTAB', '2 DOWN OK OK 1 EXE 2 EXE 1 EXE NEXTTAB', '3 OK 1 EXE 2 EXE 1 EXE', '4 1 EXE 2 EXE 5 EXE NEXTTAB OK', '5 XTT SQUARE EXE NEXTTAB', '5 XTT SQUARE EXE TOOLS',
         '6 OK 1 EXE 2 EXE', '7 1 EXE NEXTTAB', '8 OK OK 1 EXE 2 EXE 3 EXE NEXTTAB', '9 OK 1 EXE 2 EXE NEXTTAB', 'XTT OK XTT SQUARE EXE NEXTTAB', 'FRAC 1 EXE 2 EXE TOOLS', 'SQRT OK 1', 'SQRT DOWN OK', 'SQRT DOWN DOWN DOWN OK OK',
         'SIN OK OK OK', '1 SHIFT SQUARE 1 EXE', '1 XTT SQUARE SHIFT LPAR 9 EXE']
    EXPER = (W('CAS') + ' OK', 'SQRT DOWN DOWN OK TOOLS 4')
    IN = ['CATALOG', 'OK CATALOG', '1 CATALOG', 'VARIABLE', 'TOOLS', 'SETTINGS', 'OK SHIFT CATALOG']         # (keys that open something over a screen)
    trips = ['%s HOME %s HOME %s' % (a, b, a) for a in A for b in B] + ['%s HOME %s HOME %s' % (b, a, b) for a in A for b in B]
    trips += ['%s HOME %s' % (a, b) for a in B for b in B if a != b]
    trips += ['%s HOME %s HOME %s' % (a, b, a) for a in C for b in C + A[:4] + B[:4] if a != b] + ['%s %s HOME %s' % (a, i, b) for i in IN for a in C for b in (A[0], C[0])]
    trips += ['%s %s HOME %s' % (a, i, b) for i in IN for x, y in ((A, B), (B, A)) for a in x for b in y[1:3]]
    trips += ['%s BACK BACK BACK BACK HOME %s BACK BACK BACK %s' % (a, b, W('TANGENT')) for x, y in ((A, B), (B, A)) for a in x for b in y]
    # the statistics notes, opened over their screens: Conditions, Assumptions, Comment, Sampling, Which Test?
    X = '1 EXE 2 EXE 3 EXE 9 EXE '
    N = ['HOME 3 OK TOOLS DOWN OK', 'HOME 3 DOWN OK TOOLS DOWN DOWN DOWN OK', 'HOME 4 NEXTTAB OK DOWN DOWN OK DOWN DOWN OK 2 DOWN DOWN 5 EXE 2 EXE 6 EXE 9 EXE NEXTTAB TOOLS DOWN OK',
         'HOME 4 ' + X + 'NEXTTAB NEXTTAB TOOLS OK OK', 'HOME 4 ' + X + 'NEXTTAB NEXTTAB TOOLS OK DOWN OK 9 EXE', 'HOME 4 ' + X + 'TOOLS UP OK OK 9 EXE 3 EXE',
         'HOME 4 ' + X + 'TOOLS UP OK DOWN DOWN OK 5 EXE', 'HOME 4 TOOLS UP OK UP OK', 'HOME 4 NEXTTAB OK DOWN DOWN OK TOOLS DOWN OK DOWN DOWN OK']
    trips += [t for n in N for x in A[:2] + B[1:3] for t in ('%s HOME %s HOME %s' % (n, x, n), '%s %s HOME %s' % (x, n, x), '%s CATALOG BACK DOWN HOME %s' % (n, x))]
    trips += ['%s %s DOWN BACK BACK' % (n, i) for n in N for i in IN]
    # Check My Working (a pack of its own beside the forms that show it)
    V = W('CHECK MY WORKING') + ' OK XTT SQUARE EXE XTT EXE NEXTTAB'
    trips += [t % ((V, x, V) if t[0] == '%' else (x, V)) for x in A[:3] + B[:3] for t in ('%s HOME %s HOME %s', 'HOME %s HOME %s')]
    def text(e): return [l for l in e.split('\n') if not l.startswith('LATE ')]
    def both(j):
        more = dict(j[1], SIM_TEXTLOG='1')
        if any(w in k for k in j[0] for w in EXPER): more['SIM_CASHOME'] = '1'       # (CAS (Experimental) and its documents are off by default)
        return shot('../sim/build/sim', j[0], **more), shot(tmp + '/sim', j[0], LATE_LOOK='1', GLIBC_TUNABLES='glibc.malloc.tcache_count=0', **more)       # (small blocks are overwritten too when freed: not in its cache)
    trips = [((t,), {}) for t in trips] + [((t,), {'SIM_LANG': 'fr'}) for t in trips[::9]] + [((a + ' PAUSE=3000', b + ' HOME ' + a), {}) for x, y in ((A, B), (B, A)) for a in x for b in y[:3]]
    trips += [(('%s HOME %s HOME %s' % (a, b, a),), {'SIM_FONTS': '111120'}) for x, y in ((A, B), (B, A)) for a in x[:6] for b in y[:4]]      # (V210FONTS: and all of it smooth)
    for n in sciences:
        if n in MORE: trips += [((t,), e) for a in A + B for m, e in MORE[n] for t in ('%s HOME %s HOME %s' % (a, m, a), '%s HOME %s HOME %s' % (m, a, m))]
    # the subjects' notes: a list, a topic, its drawing at work, a link from it to a form, the search; with a file made here
    sys.path.insert(0, '../tools')
    import contextlib, io, notes
    # (V210NOTESLAND: this one topic alone, so that these keys get to it however many there are: with all of Physics they stopped at a list. The form is the last link: Contents, its last heading)
    os.makedirs(tmp + '/one/physics')
    shm = open('../notes/physics/3.6.1.3-shm.md', encoding='utf-8').read()      # (V210SIGNS: and a line of code in it, whose letters are a pack too)
    open(tmp + '/one/physics/3.6.1.3-shm.md', 'w', encoding='utf-8').write(re.sub(r'^(# .*\n)', lambda m: m[1] + '```code\nx ← 0\n```\n', shm, count=1, flags=re.M))
    with contextlib.redirect_stdout(io.StringIO()): notes.build(tmp + '/notes', [tmp + '/one'], False)
    O = W('PHYSICS') + ' OK OK OK'
    for k, want in ((O + ' PGDOWN', 'object'), (O + ' PLUS PGDOWN', 'object'), (O + ' TOOLS 1 UP OK OK', 'Maximum speed')):    # (V300WORTHFIX1: a long page opens with its list of sections, its text under it)
        said = shot('../sim/build/sim', (k,), SIM_NOTES=tmp + '/notes', SIM_TEXTLOG='1')[0][4]
        if k == O + ' PGDOWN': check('notes: a line of code has its pack', 'rfc' in shot(tmp + '/sim', (k,), SIM_NOTES=tmp + '/notes')[0][2])
        check('notes: %s: gets to the topic, and to its form' % k[len(O):], want in '\n'.join(said.split('\n')[-150:]), said[-300:])
    for m in [W('PHYSICS') + ' OK OK', O + ' PGDOWN RIGHT RIGHT', O + ' TOOLS 1', O + ' CATALOG', O + ' PLUS PGDOWN MINUS MINUS', O + ' TOOLS 1 UP OK OK 1 EXE', W('SHM') + ' DOWN OK', W('SHM') + ' OK 1 EXE TOOLS UP OK',
              O + ' PGDOWN PGDOWN PGUP TOOLS 2 OK OK PGDOWN', O + ' TOOLS 3 ' + W('PERIOD')[8:] + ' EXE NEXTTAB']:      # (the page's own keys, in notepage.c: Cover the Answers, Find; V210TEX: its maths in every size)
        trips += [((t,), {'SIM_NOTES': tmp + '/notes'}) for a in A[:3] + B[:3] for t in ('%s HOME %s HOME %s' % (a, m, a), '%s HOME %s HOME %s' % (m, a, m))]
    # GCSE Maths' names are indexed when it is ticked, which may be long after the start; and with it ticked, forms of every pack in turn
    if 'gcse' in sciences:
        G = [k for k, e in MORE['gcse']]
        # (Calculate's Settings, Exam Board: My Subjects; 0 A-level Maths AQA, 1 Edexcel, 2 GCSE Maths beside it; its row is the last)
        board = lambda a, b: ' HOME 1 SETTINGS UP UP UP UP UP UP UP EXE ' + ('UP OK OK ' if b == 2 else 'UP OK DOWN DOWN OK DOWN OK ' + 'DOWN ' * b + 'OK ' if a == 2 else 'OK ' + 'DOWN ' * b + 'OK ') + 'BACK HOME '
        trips += [(('%s HOME %s HOME %s' % (g, h, g),), {'SIM_BOARD': '2'}) for g in G for h in G if g != h]
        trips += [(('%s %s HOME %s' % (g, i, b),), {'SIM_BOARD': '2'}) for g in G for i in IN for b in (W('TITRATION') + ' OK', W('RESISTIVITY') + ' OK')]
        trips += [((x + board(a, b) + y + board(b, c) + x,), {'SIM_BOARD': str(a)}) for a, b, c in ((0, 2, 0), (2, 1, 2), (1, 2, 0)) for x in (W('VOLUME') + ' OK 1 EXE', W('TITRATION') + ' OK 1 EXE', W('GCSE') + ' OK HOME SQRT') for y in (G[0], W('PROJECTILE'))]
    # whose memory an address is: the object file, from the linker's map
    where_ = sorted((int(a, 16), int(n, 16), os.path.basename(o)[:-2]) for a, n, o in re.findall(r'^ (?:\.data|\.bss|COMMON)\S*\s+0x(\w+)\s+0x(\w+) (\S+\.o)$', open(tmp + '/map').read(), re.M) if int(n, 16))
    def owner(a):
        i = bisect.bisect_right(where_, (a, 1 << 60)) - 1
        return where_[i][2] if i >= 0 and a < where_[i][0] + where_[i][1] else 'somewhere'
    mine = {n: {objpath(f)[:-2] for f in SRC[n]} | {'sim', 'parts'} for n in SHARE}      # (and the simulator's own: what it notes of the text drawn, and its copies of the names, PART_KEPT)
    # the names the CAS writes for a form's own letters: each form sets them before it shows anything, and a part that is closed reads as zeros
    slots = [int(a, 16) for a in re.findall(r'^\s+0x(\w+)\s+cas_slot_name$', open(tmp + '/map').read(), re.M)]
    check('parts: the map says where the CAS keeps its names', len(slots) == 1, slots)
    # whose grid the steps of undo.c belong to: told apart by its address, which is another's in no part, and never read when the grid is not on the screen
    OWNER = {l.strip() for l in re.sub(r'/\*.*?\*/', '', open('../src/undo.c').read(), flags=re.S).split('\n') if re.search(r'\bowner\b', l)} == {'static undo_grid_t const *owner;', 'if(g != owner) { drop(0); drop(1); owner = g; }',
        'void undo_grid_drop(void) { drop(0); drop(1); owner = NULL; }', 'if(g != owner || !n[0]) return;', 'if(g != owner || !n[s]) return false;'}
    check('parts: undo.c only compares whose grid it was', OWNER)
    # the last twelve keys (elog.c), one byte each: eight codes in a row can read as an address
    keys = [int(l[0], 16) for l in nm(tmp + '/sim') if l[-1] == 'last_keys']
    check('parts: elog.c keeps its keys as bytes', len(keys) == 1 and 'static uint8_t last_keys[12], last_n;' in open('../src/elog.c').read(), keys)
    kept, turns = {}, set()
    with ThreadPoolExecutor(int(os.environ.get("SIM_JOBS", "6"))) as ex: res3 = list(ex.map(both, trips))
    for (runs, more), (A_, B_) in zip(trips, res3):
        ok = all(a[0] == b[0] == 0 and a[1] == b[1] and text(a[4]) == text(b[4]) for a, b in zip(A_, B_))
        check('parts: %s %s: the same text and screens' % (runs, more or ''), ok, [(a[0], b[0], a[1] == b[1], b[3][-90:]) for a, b in zip(A_, B_)])
        for b in B_:
            turns |= set(re.findall(r'LATE turn (\w+) (\w+)', b[4]))
            for n, at, where, to in re.findall(r'LATE pointer (\w+) (\w+) (\w+) (\w+)', b[4]):
                who = owner(int(at, 16)) if where == 'static' else 'heap'
                if who == 'undo' and OWNER: continue
                if keys and keys[0] <= int(at, 16) < keys[0] + 12: continue
                if who not in mine[n] and not slots[0] <= int(at, 16) < slots[0] + 15 * 8: kept.setdefault((n, who), runs)
    check('parts: no pointer into a pack that goes is kept outside its files', not kept, kept)
    pairs = {(a, b) for n in sciences for a, b in ((n, 'solve'), ('solve', n))} | {('pyplus', 'solve'), ('solve', 'pyplus'), ('cas', 'chem'), ('furth', 'chem')}
    # (the sciences' engine opens before the subject whose form it is: what had to go for the two is gone by then, unless the engine was still open)
    pairs = {(a, b) for a, b in pairs if (a, b) not in turns and not (b in SCI and (a, 'sci') in turns)}
    check('parts: each took the place of the others', not pairs, ('never', pairs))
    # and as on a processor that saves its registers another way (without XSAVE), bound at the first call or not
    old = shot(tmp + '/sim', ('POW NEXTTAB 2 POW 1 0 EXE BACK BACK BACK BACK HOME ' + W('TANGENT') + ' OK',), GLIBC_TUNABLES='glibc.cpu.hwcaps=-XSAVEC,-XSAVE')[0]
    check('parts: Python is closed for a form on another processor too', old[0] == 0 and 'LATE turn pyplus solve' in old[4], old[3])
    check("parts: the sciences' engine was closed too, and opened again", {'sci'} <= {a for a, b in turns} and {'sci'} <= {b for a, b in turns}, sorted(x for x in turns if 'sci' in x))
    seen = set().union(*(b[2] for A, B in res + res3 for b in B))
    check('every pack was used by some of these', seen >= {n for n in SRC if n not in SCI or n in sciences}, seen)
finally:
    if os.environ.get('LATE_KEEP'): subprocess.run(['cp', tmp + '/sim', tmp + '/hook.c', tmp + '/map', os.environ['LATE_KEEP']])       # (to look at a fault)
    shutil.rmtree(tmp, ignore_errors=True)
print('latetest: passed %d of %d' % (passed, total))
