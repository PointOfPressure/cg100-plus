#!/usr/bin/env python3
"""Compare Search results and frames for on-screen and physical typing."""
import os
import searchlist as SL
import subprocess
from pathlib import Path

sim = os.getenv("COST_SIM", str(Path(__file__).resolve().parents[1] / "sim/build/sim"))
env = {k: v for k, v in os.environ.items() if not k.startswith("SIM_")}
env.update(SIM_APP="os", SIM_SEARCHLOG="1", SIM_TEXTLOG="1")


KEYS = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ ", ("XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 "
                                                "MUL DIV 1 2 3 PLUS MINUS 0 DOT").split()))
def typed_as(words):
    return " ".join(KEYS[c] for c in words)


def run(keys):
    p = subprocess.run([sim, *keys.split()], env=env, capture_output=True,
                       timeout=30, check=True)
    rows = [line for line in p.stderr.splitlines() if line.startswith(b"SEARCH ")]
    return rows[-1], p.stdout


sin = "DOWN RIGHT OK UP LEFT LEFT LEFT LEFT OK DOWN DOWN LEFT OK"
count = 0
for start in ("HOME CATALOG ", "HOME OK SHIFT CATALOG "):
    for direct, keyboard in (
        ("MUL COS 8 DOWN EXE", sin + " PGDOWN EXE"),
        ("MUL COS 8", sin + " BACK"),
        ("MUL COS 8", sin + " TOOLS"),
        ("MUL COS 8 EXE", sin + " EXE"),
        ("3", "OK DEL RIGHT OK BACK"),  # Q, DEL, W
        ("XTT", "DOWN OK RIGHT OK DEL BACK"),
        ("XTT DOT XTT", "DOWN OK DOT DOT XTT BACK"),
        ("4", "LEFT OK BACK"),
        ("MUL COS 8 DOWN", sin + " PGDOWN BACK"),
    ):
        expected = run(start + direct)
        actual = run(start + "TOOLS " + keyboard)
        assert expected == actual, (start, keyboard, expected[0][:32], actual[0][:32])
        count += 1
    # The top three matches stay visible as focus moves across the letters.
    def preview(keys):
        _, ppm = run(start + keys)
        pixels = ppm.split(b"\n", 3)[3]
        assert len(pixels) == 384 * 216 * 3
        return pixels[(SL.Y0-4)*384*3:(SL.Y0-4+3*SL.PITCH)*384*3]

    first = preview("TOOLS DOWN RIGHT OK")
    assert first == preview("TOOLS DOWN RIGHT OK LEFT")
    assert first != preview("TOOLS " + sin)
    assert first == preview("MUL TOOLS")
    count += 3
    assert first != preview("TOOLS DOWN RIGHT OK PGDOWN")
    assert first == preview("TOOLS DOWN RIGHT OK PGDOWN PGUP")
    assert run(start + "MUL " + "DOWN " * 7 + "EXE") == run(start + "TOOLS DOWN RIGHT OK " + "PGDOWN " * 7 + "EXE")
    count += 3
    # Walk the keyboard vertically at every column, including the clipped edges.
    for col, letter in enumerate("qwertyuiop"):
        middle = "asdfghjkl"[min(col, 8)]
        bottom = "zxcvbnm"[max(0, min(col-1, 6))]
        walk = "UP OK DOWN OK DOWN OK DOWN OK UP OK UP OK"
        log, _ = run(start + "TOOLS " + "RIGHT " * col + walk)
        word = letter + middle + bottom * 2 + middle + letter
        assert log.startswith(("SEARCH " + word + "|").encode()), (col, log[:30])
        count += 1

    # Returning to the keyboard and back must preserve a scrolled selection.
    scrolled = start + "TOOLS DOWN RIGHT OK BACK " + "DOWN " * 7
    assert run(scrolled) == run(scrolled + "TOOLS BACK")
    count += 1
# With one match, EXE opens it without another confirmation. With no match
# the keyboard stays open, so a typo can be corrected immediately.
start = "HOME CATALOG "
one = "RPAR 9 3 SQUARE 6 SQRT XTT MUL SQUARE EXE"  # LOWERCASE
assert run(start + one) == run(start + "TOOLS " + one)
empty = start + "TOOLS OK OK OK OK"
assert run(empty) == run(empty + " EXE")
count += 2

# Compare the partial panel updates to a full redraw. Include horizontal
# wrap, a clipped column, navigation after typing, and returning from results.
def render(path, first="HOME CATALOG TOOLS", **settings):
    return subprocess.run([sim, *first.split(), *path.split()],
                          env={**env, **settings}, capture_output=True,
                          timeout=30, check=True)


moves = "LEFT DOWN DOWN UP UP RIGHT DOWN RIGHT OK RIGHT"
for theme in ("Light", "Dark", "Ocean", "Mint", "Lavender"):
    for motion in ("0", "1"):
        opts = dict(SIM_THEME=theme, SIM_MENUANIM=motion, SIM_SELANIM=motion,
                    SIM_CARET="2" if motion == "1" else "0", SIM_ANIMLOG="1")
        for path in (moves, moves + " OK", moves + " PGDOWN PGUP BACK DOWN TOOLS UP LEFT"):
            fast = render(path, **opts)
            slow = render(path, SIM_SLOW="1", **opts)
            assert fast.stdout == slow.stdout, (theme, motion, path)
            assert (b"ANIM sel " in fast.stderr) == (motion == "1")
            if path == moves + " OK":
                assert (b"CARET " in fast.stderr) == (motion == "1")
            count += 1
report = render(moves, SIM_ROWCHECK="1", SIM_COST="1").stderr
assert b"ROWS MISSED" not in report
last = [l for l in report.splitlines() if l.startswith(b"COST RIGHT ")][-1]
assert int(last.split()[5]) == 2, last  # only the old and new letters
count += 1
SEARCH = "HOME CATALOG"
# Open or closed, the top line has the whole width, as it always had: the same words at the same place.
def top(path):
    last = render(path, SEARCH).stderr.split(b"KEY ")[-1]
    return [l for l in last.splitlines() if l.startswith(b"TEXT ") and l.split(maxsplit=3)[2] == b"%d" % SL.TITLE_Y]


long = typed_as("STATIONARY POINTS OF A CURVE")
for typed in ("", "MUL", long):
    closed, opened = top(typed), top(typed + " TOOLS")
    assert len(closed) == 1 and closed == opened, (closed, opened)
    count += 1
assert b"A CURVE" in top(long)[0] and b"POINTS" in top(long)[0], top(long)
count += 1
# TOOLS twice, and TOOLS then BACK, leave the search exactly as it was (the first key's caret too).
for typed in ("", "MUL", "MUL DIV XTT DOWN"):
    assert render(typed, SEARCH).stdout == render(typed + " TOOLS TOOLS", SEARCH).stdout == render(typed + " TOOLS BACK", SEARCH).stdout, typed
    count += 1
# The question picker has it too, and the plain Casio HOME has nothing.
picker = "HOME CATALOG " + typed_as("QUESTION") + " OK "
assert run(picker + typed_as("AREA")) == run(picker + "TOOLS DOWN OK UP RIGHT RIGHT RIGHT OK LEFT OK DOWN LEFT LEFT OK BACK")
assert render("", SIM_VANILLA="1").stdout == subprocess.run([sim, "HOME", "TOOLS"], env={**env, "SIM_VANILLA": "1"}, capture_output=True).stdout
count += 2
# Its own words find it.
for word in ("QWERTY", "KEYBOARD"):
    said = render(typed_as(word), SEARCH).stderr.split(b"KEY ")[-1]
    assert b"QWERTY Keyboard" in said, (word, said)
    count += 1
# SHIFT+OK alone is the system Redo shortcut. Move before picking a letter.
assert run("HOME CATALOG TOOLS SHIFT RIGHT OK") == run("HOME CATALOG TOOLS RIGHT OK")
count += 1
# SHIFT is for one key: an arrow uses it up.
assert run("HOME CATALOG TOOLS SHIFT RIGHT BACK") == run("HOME CATALOG TOOLS RIGHT BACK")
count += 1
# Only the keyboard moves. Its downward offset shrinks on entry and grows on exit.
for close in ("TOOLS", "BACK"):
    log = render(close, SIM_MENUANIM="1", SIM_ANIMLOG="1").stderr
    for frame, direction in zip(log.split(b"FRAME ")[-3:-1], (-1, 1)):
        steps = [line.split() for line in frame.splitlines() if line.startswith(b"ANIM ")]
        assert len(steps) >= 2 and all(step[1:3] == [b"push", b"0"] for step in steps), steps
        assert direction * (int(steps[-1][3]) - int(steps[0][3])) > 0, steps
    count += 1
assert b"ANIM push" not in render("BACK", SIM_MENUANIM="0", SIM_ANIMLOG="1").stderr
count += 1
# PG keys scroll results with the selector setting, independently of opening animations.
for theme in ("Light", "Dark"):
    for motion in ("0", "1"):
        args = dict(SIM_THEME=theme, SIM_SELANIM=motion, SIM_MENUANIM="0", SIM_ANIMLOG="1")
        pair = render("PGDOWN PGUP", **args)
        assert pair.stdout == render("", **args).stdout
        for frame, direction in zip(pair.stderr.split(b"FRAME ")[-3:-1], (1, -1)):
            steps = [line.split() for line in frame.splitlines() if line.startswith(b"ANIM ")]
            if motion == "1":
                assert len(steps) >= 2 and all(step[1:3] == [b"scroll", b"0"] for step in steps), steps
                assert direction * int(steps[0][3]) > direction * int(steps[-1][3]) > 0, steps
            else:
                assert not steps, steps
        count += 1
print(f"passed {count} of {count}")
