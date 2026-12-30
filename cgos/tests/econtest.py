#!/usr/bin/env python3
"""E-CON5 (cgos/src/econ.c, docs/ECON5.md) in the simulator, against the sensor box's own code (econ_esp32/econ_core.h) on
made-up voltages (SIM_ECON). The expected values are worked out here from the voltages and f, not read from the app.
No screen pictures: it runs with any OS image. Prints 'passed N of M'."""
import os, re, subprocess, sys, tempfile
import scratch                       # (its temporary folders go when it ends)
HERE = os.path.dirname(os.path.abspath(__file__))
SIM = HERE + '/../sim/build/sim'
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1; passed += bool(ok)
    if not ok or '-v' in sys.argv: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, str(info)[:600] if not ok else ''))
LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0'.split()))
word = lambda w: ' '.join(LET[c] for c in w)

def run(keys, store=None, app='econ', **env):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP=app, SIM_TEXTLOG='1', SIM_MATHLOG='1', **env)
    if store: e['SIM_STORE'] = store
    p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=120, env=e)
    log = re.sub(r'\\x([0-9a-f]{2})', lambda g: chr(int(g.group(1), 16)), p.stderr.decode('latin-1'))
    texts = [l.split(' ', 3)[3] for l in log.split('\n') if re.match('(TEXT|MATH) ', l) and len(l.split(' ', 3)) == 4]
    return dict(rc=p.returncode, log=log, t=texts, all=' | '.join(texts))
# the last frame of the top screen: from its header on
def last(r):
    at = max([i for i, x in enumerate(r['t']) if x.startswith('Box: ')] or [0])
    return ' | '.join(r['t'][at:])
def store(files={}):
    d = tempfile.mkdtemp()
    for n, b in files.items(): open(os.path.join(d, n), 'wb').write(b)
    return d
def csv_rows(d):
    for root, _, names in os.walk(d):
        for n in names:
            if n.lower().endswith('.csv'):
                return [l.split(',') for l in open(os.path.join(root, n), encoding='latin-1').read().split()]
    return []
def nums(rows): return [[float(x) for x in row] for row in rows[1:]]

ONE = dict(SIM_ECON='1.65')
THREE = dict(SIM_ECON='1.2+0.1,2.5,0.5')
S = 'PAUSE=600 '                                    # the box is asked first
CH1 = S + 'DOWN DOWN OK '                           # channel 1's Tools
NEW = CH1 + '1 1 OK '                               # Sensor Menu > Custom Sensor > New: Properties
# name TEMP, quantity T, unit the first of the list, y=f(x)=100x-50, Confirm
MAKE = NEW + ('DOWN OK ' + word('TEMP') + ' EXE DOWN OK ' + word('T') + ' EXE DOWN OK 1 DOWN DOWN OK 4 '
              'DOWN OK 1 0 0 MUL XTT MINUS 5 0 EXE DOWN OK ')
METHOD = S + 'OK 1 '                                # Setup > Measurement Method
def timed(n, secs): return METHOD + 'DOWN DOWN %s EXE DOWN DOWN %s EXE BACK ' % (' '.join(secs), ' '.join(n))
START = 'DOWN OK '                                  # from the header
CSV = ' TOOLS 4 2 EXE EXE EXE '                     # Save Format > CSV
LISTS = ' TOOLS 4 1 1 OK '                          # Save Format > List > Overwrite

r = run(S)
check('nothing on the jack: it says so', 'Box disconnected' in r['all'] and 'Box: None' in r['all'] and r['rc'] == 0, r['all'])
r = run(S, **ONE)
check('a box: its header and channel 1', 'Box: ESP32' in r['all'] and 'CH1:1.65 V' in r['t'], last(r))
check('... the two tabs', 'Preparation' in r['t'] and 'Analysis' in r['t'], last(r))
r = run(S, **THREE)
check('three channels at once', 'CH2:2.5 V' in r['t'] and 'CH3:0.5 V' in r['t'], last(r))
r = run(CH1 + '2 7 EXE PAUSE=600', SIM_ECON='1,1.1,1.2,1.3,1.4,1.5,1.7')
check('any channel number: 7 is asked for and shown', 'CH7:1.7 V' in last(r), last(r))
r = run(CH1 + '2 4 0 0 EXE PAUSE=600', **ONE)
check('a channel the box has no code for: no value', 'CH400:-' in last(r), last(r))
d = store()
run(CH1 + '2 7 EXE BACK', d, **ONE)
r = run(S, d, SIM_ECON='1,1.1,1.2,1.3,1.4,1.5,1.7')
check('the channel number is kept', 'CH7:1.7 V' in r['t'], last(r))

d = store()
r = run(MAKE + 'PAUSE=600 BACK', d, **ONE)
f = open(d + '/TEMP.g4c', 'rb').read() if os.path.exists(d + '/TEMP.g4c') else b''
check('a new sensor is a file: quantity, unit and f', f.startswith(b'G4C1\nq=T\nunit=\xc2\xb0C\n') and b'\nf=100*x-50\n' in f, f)
check('... its value on the channel (100x1.65-50)', 'CH1:115 \x9cC' in last(r), last(r))
r = run(S, d, **ONE)
check('... and after a new start', 'CH1:115 \x9cC' in r['t'], r['all'])

d = store({'LIGHT.g4c': b'G4C1\nunit=lux\nf=200*x/2+1\n'})
r = run(CH1 + '1 1 DOWN OK PAUSE=600', d, **ONE)
check('a file written on a computer is picked and worked out', 'CH1:166 lux' in last(r), last(r))
d = store({'LIN.g4c': b'G4C1\nq=m\nunit=g\ndigits=1\nconv=0\na=10\nb=3\n'})
r = run(CH1 + '1 1 DOWN OK PAUSE=600', d, **ONE)
check('y=ax+b from a file', 'CH1:19.5 g' in last(r), last(r))
d = store({'SQ.g4c': b'G4C1\nunit=N\nconv=1\na=2\nb=1\nc=1\n'})
r = run(CH1 + '1 1 DOWN OK PAUSE=600', d, **ONE)
check('a quadratic from a file', 'CH1:8.1 N' in last(r) or 'CH1:8.09 N' in last(r) or 'CH1:8.1 N' in r['all'], last(r))
d = store({'OLD.g4c': b'not a sensor'})
r = run(CH1 + '1 1 DOWN OK PAUSE=600', d, **ONE)
check('a file that is no sensor: the voltage', 'CH1:1.65 V' in last(r) and r['rc'] == 0, last(r))

# two-point calibration against a rising voltage: the saved line must pass through both points
d = store()
r = run(NEW + 'DOWN OK ' + word('CAL') + ' EXE UP OK OK 1 0 EXE PAUSE=1500 OK 2 0 EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN OK ',
        d, SIM_ECON='0.5+0.1')
f = open(d + '/CAL.g4c', encoding='utf-8').read() if os.path.exists(d + '/CAL.g4c') else ''
kv = dict(l.split('=', 1) for l in f.split('\n') if '=' in l)
xs = [float(x[:-2]) for x in r['t'] if re.fullmatch(r'[\d.]+ V', x)]
a, b = float(kv.get('a', 'nan')), float(kv.get('b', 'nan'))
check('calibration: y=ax+b goes through 10 and 20 at the two readings',
      a > 0 and any(abs(a * x + b - 10) < 0.05 for x in xs) and any(abs(a * x + b - 20) < 0.05 for x in xs), (a, b, xs[:3], xs[-3:]))

r = run(CH1 + '4 2 PAUSE=600', **ONE)
check('Edit Value > Reset to Zero', 'CH1:0 V' in last(r), last(r))
r = run(CH1 + '4 1 2 EXE PAUSE=600', **ONE)
check('Edit Value > New Value', 'CH1:2 V' in last(r), last(r))

# Measurement Method
r = run(METHOD, **ONE)
check('Measurement Method starts as CASIO\'s: 10 s, 1 /s, 11 samples',
      all(x in r['t'] for x in ('10 s', '1 /s', '11', 'None')), r['all'])
r = run(METHOD + 'DOWN DOWN DOWN DOWN 2 1 EXE', **ONE)
check('21 samples in 10 s: 2 /s', '2 /s' in r['t'], r['all'][-200:])

# 5 samples in 2 s of a voltage rising 0.1 V a second
d = store()
r = run(timed('5', '2') + START + 'PAUSE=5000' + CSV, d, SIM_ECON='1.2+0.1')
rows = csv_rows(d)
data = nums(rows)
check('5 samples in 2 s: both ends', [x[0] for x in data] == [0, 0.5, 1, 1.5, 2], rows)
check('... rising 0.05 V each', len(data) == 5 and all(abs(b[1] - a[1] - 0.05) < 0.0015 for a, b in zip(data, data[1:])), rows)
check('... CSV header', rows[:1] == [['"t(s)"', '"V(V)"']], rows[:1])
d = store()
run(timed('5', '2') + START + 'PAUSE=5000' + LISTS + 'BACK BACK', d, SIM_ECON='1.2+0.1')
r = run('', d, app='stat')
check('... Save Format > List: List 1 (time), List 2 (value)', all(x in r['t'] for x in ('t(s)', 'V(V)', '0.5', '1.5')), r['all'])
d = store()
run(timed('5', '2') + START + 'PAUSE=5000' + CSV, d, SIM_ECON='1.2+0.1', SIM_ECONBAD='4')
check('every 4th line damaged: all samples all the same', len(csv_rows(d)) == 6, csv_rows(d))
r = run(timed('5', '2') + START + 'PAUSE=5000 TOOLS 1', SIM_ECON='1.2+0.1')
check('Display Table', 't(s)' in r['t'] and '1.5' in r['t'], r['all'][-300:])
r = run(timed('5', '2') + START + 'PAUSE=5000 TOOLS 2 1 RIGHT', SIM_ECON='1.2+0.1')
check('Trace moves along the samples', 't(s)=0.5' in r['t'], r['all'][-300:])

d = store()
run(MAKE + 'BACK', d, **ONE)
r = run(timed('5', '2') + START + 'PAUSE=5000' + CSV, d, **ONE)
rows = csv_rows(d)
check('captured through the sensor', [row[1] for row in rows[1:]] == ['115'] * 5 and rows[0][1] == '"T(\x9cC)"', rows)

d = store()
run(timed('3', '1') + START + 'PAUSE=3000' + CSV, d, **THREE)
rows = csv_rows(d)
check('three channels: a column each', len(rows) == 4 and len(rows[0]) == 4 and [row[2] for row in rows[1:]] == ['2.5'] * 3, rows)

# trigger: CH1 rises to 1.5 V, from 1.2 V at 0.1 V a second
TRIG = METHOD + 'DOWN DOWN 1 EXE DOWN DOWN 3 EXE DOWN OK 2 DOWN 1 DOT 5 EXE BACK '
r = run(TRIG + START + 'PAUSE=1000', SIM_ECON='1.2+0.1')
check('trigger: waiting below the level', 'Waiting for trigger...' in r['t'], r['all'][-300:])
d = store()
run(TRIG + START + 'PAUSE=6000' + CSV, d, SIM_ECON='1.2+0.1')
rows = csv_rows(d)
check('... then it starts at the level', len(rows) == 4 and abs(float(rows[1][1]) - 1.5) < 0.005, rows)
r = run(METHOD + 'DOWN DOWN DOWN DOWN DOWN OK 5 BACK ' + START, **ONE)
check('[OK] trigger waits for the key', 'Press [OK]' in r['t'], r['all'][-200:])
r = run(METHOD + 'DOWN DOWN DOWN DOWN DOWN OK 6 BACK ' + START + 'PAUSE=2000', **ONE)
check('countdown trigger', 'Counting down...' in r['t'] and '8 s' in r['t'], r['all'][-200:])

d = store()
r = run(START + 'PAUSE=3000 BACK OK' + CSV, d, **ONE)
n = len(csv_rows(d)) - 1
check('BACK stops: asks, Yes keeps what came', 'Save measurement data?' in r['all'] and 0 < n < 11, (n, r['all'][-300:]))
r = run(START + 'PAUSE=3000 BACK 2 DOWN DOWN DOWN DOWN OK', **ONE)
check('... No drops it', 'No Data' in r['t'], r['all'][-300:])

r = run(timed(['9', '9', '9'], ['0', 'DOT', '1']) + START, **ONE)
check('faster than the box can: said', 'Too fast for the box' in r['all'], r['all'][-200:])

d = store()
r = run(METHOD + 'OK 2 DOWN 2 EXE BACK ' + START + 'PAUSE=600 OK PAUSE=300 OK PAUSE=600' + CSV, d, **ONE)
rows = csv_rows(d)
check('manual type: a sample at each OK', rows[:1] == [['"n"', '"V(V)"']] and [x[0] for x in nums(rows)] == [1, 2], rows)

r = run(S + 'DOWN DOWN DOWN DOWN DOWN OK', **ONE)
check('Last Sampled Data with none: No Data', 'No Data' in r['all'], r['all'][-200:])
r = run(S + 'OK 2', **ONE)
check('Sensor Information', 'CH1 :Voltage (V)' in r['all'], r['all'][-300:])
r = run(S + 'OK 4', **ONE)
check('wiring help warns about 3.3 V', 'TX first: 3.3 V at most.' in r['all'], r['all'][-300:])

# a long measurement is not idle time: 60 s with the backlight at 5 s and Auto Power Off at 20 s
LONG = dict(SIM_ECON='1.65', SIM_PAUSELOG='1', SIM_DIM_S='5', SIM_OFF_S='20')
r = run(timed('7', ['6', '0']) + START + 'PAUSE=55000', **LONG)
during = r['log'].split('KEY PAUSE=55000')[-1]
check('measuring 60 s: no dimming, no Auto Power Off', 'Measuring:' in during and not re.search('^(DIM|POWER OFF) at', during, re.M), during[-600:])

r = run('BACK', **ONE)
check('BACK leaves', r['rc'] == 0)

r = run('', app='os', SIM_NOPART='econ')
check('without its part HOME still draws', r['rc'] == 0)
r = run('HOME CATALOG ' + word('ECON') + ' EXE PAUSE=600', app='os', **ONE)
check('HOME search for ECON opens it', 'Start Measurement' in r['all'], r['all'][-300:])
r = run('HOME CATALOG ' + word('ECON') + ' EXE PAUSE=600', app='os', SIM_VANILLA='1', **ONE)
check('+ off: as before, not ours', 'Start Measurement' not in r['all'], r['all'][-300:])

print('passed %d of %d' % (passed, total))
