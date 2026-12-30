"""What a Working says, whatever its layout: Said(text) is a str whose "in" also finds words that only differ in how they are set. The Working is
typeset since V210WORKING: "Quotient rule" is a name on a line of its own with a table under it, fractions are fractions and spaces are no characters.
The simulator writes each row once more whole ("TEXT 900 0 Quotient rule: u=sin(x), v=cos(x)", workview.c say_row); here spaces don't count, (1)/(2) is 1/2
and a title "Working: diff" is the first line "Differentiate:". What it looks like is v210workingtest's, and the frames'."""
import functools, re
VERB = {'diff': 'Differentiate', 'integrate': 'Integrate', 'solve': 'Solve'}
SIGNS = [('\x90', 'x'), ('\x87', '-'), ('\x99', '-'), ('\xb9', '/'), ('\xf7', '/'), ('\x86', '\u221a'), ('\xa9', '\xd7'), ('\x9c', '\xb0'), ('\xe6G', '\u03b8'),
         ('\xe6@', '\u03b1'), ('\xe6O', '\u03c0')] + [('\xe5' + chr(0xc0 + i), c) for i, c in enumerate('\u2070\xb9\xb2\xb3\u2074\u2075\u2076\u2077\u2078\u2079')]
@functools.lru_cache(20000)
def plain(s):
    s = re.sub(r'\\x([0-9a-f]{2})', lambda m: chr(int(m.group(1), 16)), s)
    s = re.sub(r'\b([Hu])\((\d)\)', r'\1\2', s.replace('\u207b\xb9', '\xe5\xca'))              # (a small 0 under H)
    for a, b in SIGNS: s = s.replace(a, b)
    s = re.sub(r'Working: ([\w(),.]+)', lambda m: VERB.get(m.group(1), m.group(1)), s)
    s = s.replace(' ', '').replace('\xe5\xca', '\u207b\xb9').replace('\xe5Q', '\u03a3')
    s = re.sub(r'\^(?:\((-?\d+)\)|(-?\d+)(?![\w.)]))', lambda m: ''.join('\u207b' if c == '-' else '\u2070\xb9\xb2\xb3\u2074\u2075\u2076\u2077\u2078\u2079'[int(c)] for c in m.group(1) or m.group(2)), s)     # 5^(2) is 5²
    s = re.sub(r'\^\(([\w+-]+)\)', r'^\1', s)
    s = re.sub(r'\u221a\(([\w.]+)\)', '\u221a\\1', s)
    k = 0
    while True:                                                   # sin(x)² is drawn sin²(x)
        m = re.compile(r'(sinh?|cosh?|tanh?|sech?|cosech?|coth?)\(').search(s, k)
        if not m: break
        k, d = m.end(), 1
        while k < len(s) and d: d += (s[k] == '(') - (s[k] == ')'); k += 1
        if k < len(s) and s[k] in '\xb2\xb3\u2074\u2075\u2076\u2077\u2078\u2079': s = s[:m.end() - 1] + s[k] + s[m.end() - 1:k] + s[k + 1:]
        k = m.end()
    return re.sub(r'\(([\w\xb2\xb3]+)\)/\(([\w\xb2\xb3]+)\)', r'\1/\2', s)
class Said(str):
    def __contains__(self, w): return str.__contains__(self, w) or (len(w) > 1 and plain(w) in plain(str(self)))
    def find(self, w, at=0):        # (where; found by its words alone: from there on)
        i = str.find(self, w, at)
        return i if i >= 0 or w not in self else at
LET = re.compile(r'(u|v|y|du/dx|dv/dx|dy/du|dv/d.|du/d.)=')
def tabled(have):                   # u, v and their derivatives are rows of their own, the cells of a table: also as a sentence, two and two, "Quotient rule: u=1, v=cos(x)"
    more, k = [], 0
    while k < len(have):
        j = k
        while j < len(have) and LET.match(plain(have[j])): j += 1
        for i in range(k, j - 1): more.append((have[k - 1].rstrip(': ') + ': ' if i == k and k else '') + have[i] + ', ' + have[i + 1])
        if j == k + 1 and k: more.append(have[k - 1].rstrip(': ') + ': ' + have[k])
        k = max(j, k + 1)
    return more
def ordered(have, want):            # which of want aren't in the rows have, in this order (one that is there by its words alone may stand anywhere)
    at, miss, all_ = 0, [], None
    for w in want:
        i = next((i for i in range(at, len(have)) if w in have[i]), None)
        if i is not None: at = i + 1
        else:
            all_ = all_ or [Said(h) for h in list(have) + tabled(have)]
            if not any(w in h for h in all_): miss.append(w)
    return miss
def no_grid(s): return re.sub(r'\[\[[^{}]*?\]\]', '', s)         # without its matrices and columns (nCr, a vector): those are drawn, not typed
