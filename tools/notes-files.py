#!/usr/bin/env python3
"""V210NOTESLAND: the subjects' notes for the calculator, as a part of the ordinary build: build.sh runs it after the add-in is compiled.

    tools/notes-files.py cgos OUTDIR        writes CGNMATHS.CGP, CGNFURTH.CGP ... of cgos/notes/ (cgos/tools/notes.py build)

A link in a note names a form as the calculator does, so the names come out of a simulator of this very source, never out of one that lies
about from yesterday: a name it doesn't know is a link left out. It is the self-test's own (cgos/sim/build-st), and what it said is kept
in ~/.cache/cg100-selftest under the hash of all that goes in, as the self-test's checksums are (selftest-sums.py). Without CASIO's OS
image it runs with the stand-in for it: the names are the same."""
import fcntl, importlib.util, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('selftest_sums', os.path.join(HERE, 'selftest-sums.py'))
st = importlib.util.module_from_spec(spec)
spec.loader.exec_module(st)


def names(app):
    os.makedirs(st.CACHE, exist_ok=True)
    os.makedirs(os.path.join(app, 'sim/build-st'), exist_ok=True)
    kept = os.path.join(st.CACHE, 'names-' + st.sources(app))
    with open(os.path.join(app, 'sim/build-st/.lock'), 'w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if not os.path.exists(kept):
            sim, image = st.simulator(app), st.OS_IMAGE
            if not os.path.exists(image):
                image = os.path.join(app, 'sim/build-st/standin.bin')
                subprocess.run([sys.executable, os.path.join(app, 'sim/standin.py'), image], check=True)
            r = subprocess.run([sim], env=st.env(CG100_OS=image, SIM_APP='note', SIM_NOTE='-names'), capture_output=True, timeout=60)
            if r.returncode or r.stdout.count(b'\n') < 100:
                sys.exit('notes-files.py: the simulator does not say the names of the forms: ' + r.stderr.decode(errors='replace')[-300:])
            with open(kept + f'.{os.getpid()}', 'wb') as f:
                f.write(r.stdout)
            os.replace(kept + f'.{os.getpid()}', kept)
        return open(kept, 'rb').read()


def main():
    app, out = os.path.join(st.ROOT, sys.argv[1]), sys.argv[2]
    sys.path.insert(0, os.path.join(app, 'tools'))
    import notes
    notes.build(out, [os.path.join(app, 'notes')], False, names(app))


if __name__ == '__main__':
    main()
