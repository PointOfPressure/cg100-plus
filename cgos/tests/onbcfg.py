"""V1ONB: a CG100P.CFG for the emulator suites (v1giactest, v1hwtest): the factory settings with the welcome
tour counted as shown, as CG100+ on the calculator (SH-4, big-endian) writes it. Those suites start CG100+ from
an empty storage, where a real first start opens the tour (src/onboard.c); with this file in the storage they
start at HOME, as before the tour. The values are the simulator's own after a first start left with BACK
(factory settings, Degree, Lowercase Letters On), with every subject ticked but GCSE Maths, as the
simulator has them for the suites (sim.c): the header and sum packed big-endian.

    from onbcfg import seen_cfg; path = seen_cfg()      (written once into out/onb_seen.cfg)"""
import os, re, struct, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))


def settings():
    """the settings' names (settings.h), each at its number: the block of the subjects is SI_SUBJ, SI_SUBJ1 ... """
    s = re.sub(r'/\*.*?\*/', '', open(os.path.join(HERE, '..', 'src', 'settings.h')).read(), flags=re.S)
    n = int(re.search(r'NSJ_MAX (\d+)', s)[1])
    s = s.replace('SI_SUBJ_LAST = SI_SUBJ + NSJ_MAX - 1', ', '.join('SI_SUBJ%d' % i for i in range(1, n)))
    return re.findall(r'\bSI_\w+', s[s.index('SI_ANGLE'):s.index('SI_COUNT')])


def seen_cfg(**also):
    """also: other settings by name, SI_LINES=1 (Graph Lines Casio)"""
    path = os.path.join(HERE, 'out', 'onb_seen%s.cfg' % ''.join('_%s%d' % kv for kv in sorted(also.items())))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with tempfile.TemporaryDirectory() as st:
        env = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
        env.update(SIM_APP='os', SIM_STORE=st, SIM_ONBOARD='1', SIM_SUBJ='maths,further=all,biology,chemistry,physics,computing')
        subprocess.run([os.path.join(HERE, '..', 'sim', 'build', 'sim'), 'BACK'], env=env, capture_output=True, timeout=120)
        le = open(os.path.join(st, 'CG100P.CFG'), 'rb').read()
    magic, version, count, full, backlight, grid = struct.unpack('<IBBBBi', le[:12])
    si = settings()
    v = bytearray(le[12:92])
    v[si.index('SI_REGION')] = 0            # V200COUNTRY: the United Kingdom, whatever the emulator's OS has
    more = bytearray(le[96:124])            # V200CARET: the values past the 80th (settings.c, cfg2_t)
    last = bytearray(33)                    # V210KEYS: and past the 107th, then how many (cfg3_t): only once one is chosen
    last[si.index('SI_SEARCHES') - 107] = 3     # V210FINDIT: HOME's "[CATALOG]: Search" has gone
    for k, x in also.items():
        i = si.index(k)
        if i < 80: v[i] = x
        elif i < 107: more[i - 80] = x
        else: last[i - 107] = x
    head = struct.pack('>IBBBBi', magic, version, count, full, backlight, grid) + v
    s = 0x5a
    for x in head:
        s = (s * 31 + x) & 0xffffffff
    data = head + struct.pack('>I', s)
    if len(le) == 128:
        s = 0x5a
        for x in more:
            s = (s * 31 + x) & 0xffffffff
        data += more + struct.pack('>I', s)
    if any(last):
        last[32] = len(si) - 107
        s = 0x5b
        for x in last:
            s = (s * 31 + x) & 0xffffffff
        data += last + bytes(3) + struct.pack('>I', s)
    assert count == min(80, len(si)) and data[12 + si.index('SI_WELCOME')] >= 1, 'onbcfg: the flag is not set'
    if not os.path.exists(path) or open(path, 'rb').read() != data:
        open(path, 'wb').write(data)
    return path
