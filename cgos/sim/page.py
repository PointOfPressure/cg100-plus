#!/usr/bin/env python3
"""The simulator in a browser: a page with the screen and the keys. For a GitHub Codespace, and for any PC.
    cgos/sim/page.py [--port 8100]
Builds the simulator if there is none yet. Without CG100_OS it draws with the stand-in for CASIO's image (standin.py), and the page says so.
Every press runs the simulator again from HOME with all the keys so far (some 50 ms), in an empty storage. So after an edit and
cgos/sim/build.sh, Run again shows the same keys in the new code, and the keys under the screen are what a test or a report wants.
SIM_ variables count here too: SIM_THEME=dark cgos/sim/page.py. Only this machine is listened to; a Codespace's own link to it is private."""
import argparse, html, http.server, os, re, struct, subprocess, sys, tempfile, urllib.parse, zlib
HERE = os.path.dirname(os.path.abspath(__file__))
SIM = HERE + '/build/sim'
# (name in sim.c, what is printed on it, after SHIFT, after ALPHA), a row of the calculator each
ROWS = [[tuple((k.split('|') + ['', '', ''])[:4]) for k in r.split()] for r in '''
ON|ON HOME|HOME PREVTAB|⇤ UP|▲ NEXTTAB|⇥ PGUP|PG▲
SETTINGS|SETTINGS BACK|BACK LEFT|◀ OK|OK RIGHT|▶ PGDOWN|PG▼
SHIFT|SHIFT ALPHA|ALPHA VARIABLE|VARIABLE DOWN|▼ CATALOG|CATALOG TOOLS|TOOLS
XTT|x|→|A FRAC|a/b|a_b/c|B SQRT|√|ⁿ√|C POW|xⁿ|logₐ|D SQUARE|x²|log|E EXP|eⁿ|ln|F
COMMA|,|:|G SIN|sin|sin⁻¹|H COS|cos|cos⁻¹|I TAN|tan|tan⁻¹|J LPAR|(|=|K RPAR|)||L
7|7|π|M 8|8|∠|N 9|9|i|O DEL|DEL|INS AC|AC|OFF
4|4|[|P 5|5|]|Q 6|6||R MUL|×||S DIV|÷||T
1|1|r|U 2|2|θ|V 3|3||W PLUS|+|°|X MINUS|−|(−)|Y
0|0|CLIP|Z DOT|.|PASTE|space EXP10|×10ⁿ||" FORMAT|FORMAT||Ans EXE|EXE'''.strip().split('\n')]
NAMES = {k[0] for r in ROWS for k in r}
# as sim.c takes them: a key, or a key held down for some ms (RIGHT:800)
KEY = re.compile('(%s)(:[0-9]{1,5})?' % '|'.join(sorted(NAMES, key=len, reverse=True)))


def screen(keys, image):
    """The screen after these keys as a PNG, or what went wrong as a text"""
    bad = [k for k in keys if not KEY.fullmatch(k)]
    if bad: return 'There is no key ' + bad[0]
    with tempfile.TemporaryDirectory() as store:
        env = {'SIM_PANEL': '1', 'SIM_FULLDEF': '1', **os.environ, 'SIM_APP': 'os', 'SIM_STORE': store, 'CG100_OS': image}
        try: r = subprocess.run([SIM] + keys, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
        except subprocess.TimeoutExpired: return 'The simulator was still busy after 60 s'
        except OSError as e: return 'The simulator does not start (%s). Build it: cgos/sim/build.sh' % e.strerror
    m = re.match(rb'P6\s(\d+) (\d+)\s255\s', r.stdout)
    if r.returncode or not m:
        return ('The simulator crashed (signal %d)\n' % -r.returncode if r.returncode < 0 else 'The simulator stopped (exit %d)\n' % r.returncode) + r.stderr.decode('utf-8', 'replace')[-2000:]
    w, h = int(m[1]), int(m[2])
    px = r.stdout[m.end():]
    rows = b''.join(b'\0' + px[3 * w * y:3 * w * (y + 1)] for y in range(h))
    part = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    return b'\x89PNG\r\n\x1a\n' + part(b'IHDR', struct.pack('>2I5B', w, h, 8, 2, 0, 0, 0)) + part(b'IDAT', zlib.compress(rows, 1)) + part(b'IEND', b'')


def page(standin):
    pad = ''.join('<div class="row n%d">%s</div>' % (len(r), ''.join(
        '<button data-k="%s" title="%s"><small><i>%s</i><b>%s</b></small>%s</button>' % tuple(html.escape(t) for t in (k[0], k[0], k[2], k[3], k[1])) for k in r)) for r in ROWS)
    note = '''<p class="note"><strong>Not the calculator's own letters.</strong> This runs without CASIO's OS image, which can't be published, so some letters
and pictures look different from the calculator, and some are small boxes. What the keys do and the answers are the same.</p>''' if standin else ''
    return PAGE.replace('<!--NOTE-->', note).replace('<!--PAD-->', pad)


PAGE = '''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>CG100+ simulator</title><link rel="icon" href="data:,">
<style>
body { margin: 0 auto; padding: 12px; max-width: 594px; font: 15px/1.4 system-ui, sans-serif; background: #f3f3f3; color: #111 }
#lcd { display: block; width: 100%; aspect-ratio: 396 / 224; image-rendering: pixelated; background: #000; border-radius: 4px }
#error { white-space: pre-wrap; color: #a00; margin: 8px 0 } #error:empty { display: none }
.row { display: grid; gap: 6px; margin-top: 6px } .n6 { grid-template-columns: repeat(6, 1fr) } .n5 { grid-template-columns: repeat(5, 1fr) }
.row button { height: 42px; padding: 0 2px; border: 0; border-radius: 6px; background: #26282b; color: #fff; font: 600 14px system-ui, sans-serif; overflow: hidden }
.n6 button { font-size: 12px } button:active { background: #555 } button:focus-visible { outline: 3px solid #1a66d6; outline-offset: 1px }
small { display: flex; justify-content: space-between; padding: 0 6px; min-height: 15px; font-size: 11px; font-weight: 400 }
i { color: #7fe0b8; font-style: normal } small b { color: #ff9d9d; font-weight: 400 }
#bar { display: flex; gap: 6px; margin: 8px 0 } #keys { flex: 1; min-width: 0; font: 13px monospace; padding: 6px } #bar button { padding: 6px 10px }
.note { background: #fff3c4; padding: 8px 10px; border-radius: 4px; margin: 0 0 8px } p { margin: 8px 0 }
@media (min-width: 900px) { body { max-width: 1200px } main { display: grid; grid-template-columns: 1fr 1fr; gap: 12px } .row:first-child { margin-top: 0 } }
</style>
<!--NOTE-->
<main><div>
<img id="lcd" alt="The calculator's screen"><div id="error" role="alert"></div>
<form id="bar"><input id="keys" aria-label="Keys pressed since HOME" placeholder="Keys pressed since HOME" spellcheck="false" autocomplete="off">
<button>Run again</button><button type="button" id="undo">Undo key</button><button type="button" id="clear">Start again</button></form>
<p>On your keyboard: digits, + - * / ( ) . , and the arrows; Enter is EXE, Esc is BACK, Backspace is DEL. For a letter press ALPHA, then the key with the red letter.</p>
</div><div>
<!--PAD-->
</div></main>
<script>
const $ = id => document.getElementById(id), box = $('keys')
let n = 0, url
const list = () => box.value.trim().split(/\\s+/).filter(Boolean)
async function run() {
    const mine = ++n, q = list().join(' ')
    history.replaceState(null, '', '#' + encodeURIComponent(q))
    let pic, text = ''
    try {
        const r = await fetch('screen', { method: 'POST', body: q })
        if(r.ok) pic = await r.blob(); else text = await r.text()
    } catch(e) { text = 'No answer: is cgos/sim/page.py still running?' }
    if(mine != n) return                    // a later key was pressed meanwhile
    $('error').textContent = text
    if(pic) { const old = url; $('lcd').src = url = URL.createObjectURL(pic); if(old) URL.revokeObjectURL(old) }
}
function press(k) { box.value = list().concat(k).join(' '); box.scrollLeft = box.scrollWidth; run() }
document.querySelectorAll('[data-k]').forEach(b => b.onclick = () => press(b.dataset.k))
$('bar').onsubmit = e => { e.preventDefault(); run() }
$('undo').onclick = () => { box.value = list().slice(0, -1).join(' '); run() }
$('clear').onclick = () => { box.value = ''; run() }
const typed = { '+': 'PLUS', '-': 'MINUS', '*': 'MUL', '/': 'DIV', '(': 'LPAR', ')': 'RPAR', '.': 'DOT', ',': 'COMMA', Enter: 'EXE', Escape: 'BACK', Backspace: 'DEL',
    ArrowUp: 'UP', ArrowDown: 'DOWN', ArrowLeft: 'LEFT', ArrowRight: 'RIGHT' }
document.onkeydown = e => {
    if(e.target == box || e.ctrlKey || e.metaKey || e.altKey) return
    const k = /^[0-9]$/.test(e.key) ? e.key : typed[e.key]
    if(k) { e.preventDefault(); press(k) }
}
try { box.value = decodeURIComponent(location.hash.slice(1)) } catch(e) {}
run()
</script></html>'''


class Handler(http.server.BaseHTTPRequestHandler):
    def send(self, code, kind, body):
        self.send_response(code)
        for h in ('Content-Type', kind), ('Content-Length', str(len(body))), ('Cache-Control', 'no-store'): self.send_header(*h)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if urllib.parse.urlsplit(self.path).path == '/': self.send(200, 'text/html; charset=utf-8', page(self.server.standin).encode())
        else: self.send(404, 'text/plain', b'not here')

    def do_POST(self):
        n = int(self.headers.get('Content-Length') or 0)
        if self.path != '/screen' or not 0 <= n <= 100000: return self.send(404, 'text/plain', b'not here')
        r = screen(self.rfile.read(n).decode('utf-8', 'replace').split(), self.server.image)
        if isinstance(r, bytes): self.send(200, 'image/png', r)
        else: self.send(422, 'text/plain; charset=utf-8', r.encode())

    def log_message(self, *a): pass


def main():
    a = argparse.ArgumentParser(description='The simulator in a browser')
    a.add_argument('--port', type=int, default=8100)
    port = a.parse_args().port
    if not os.path.exists(SIM):
        print('Building the simulator, once: some minutes on a small machine', flush=True)
        if subprocess.run([HERE + '/build.sh']).returncode: sys.exit('The simulator does not build: the messages are above')
    image = os.environ.get('CG100_OS')
    standin = not image
    if standin:
        image = HERE + '/build/standin.bin'
        subprocess.run([sys.executable, HERE + '/standin.py', image], check=True)
    elif not os.path.isfile(image): sys.exit('CG100_OS: there is no file ' + image)
    try: s = http.server.ThreadingHTTPServer(('127.0.0.1', port), Handler)
    except OSError as e: sys.exit('Port %d: %s. Is the page running already? Else: --port 8101' % (port, e.strerror))
    s.image, s.standin = os.path.abspath(image), standin
    if standin: print("Without CASIO's OS image: some letters and pictures look different from the calculator.", flush=True)
    print('The simulator: http://127.0.0.1:%d/   (Ctrl+C stops it)' % s.server_port, flush=True)
    try: s.serve_forever()
    except KeyboardInterrupt: pass


if __name__ == '__main__': main()
