"""The keys that open a type of question in Question by its place, not by its words: HOME's Question, its topic, its row (src/question.c's topics[]):
quest_keys('XS_SUVAT') = ['HOME', 'ALPHA', '7', 'DOWN', ..., 'OK']. board: 0 AQA, 1 Edexcel. again: Question was open before in the same
run, so it begins at the topic it was left at. TOPICS: [(name, its types)]; quest_topics(board): those types the board has."""
import os, re
_at = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src')
_q = open(os.path.join(_at, 'question.c'), encoding='latin1').read()
_q = _q[_q.index('} const topics[] = {'):_q.index('#define TOPICS')]
TOPICS = [(m[1], re.findall(r'XS_\w+', m[2])) for m in re.finditer(r'T_\("([^"]+)",(.*?)\)', _q, re.S)]
_e = re.search(r'enum \{ XS_STAT.*?\};', open(os.path.join(_at, 'x_solve.h'), encoding='latin1').read(), re.S)[0]
TYPES = re.findall(r'XS_\w+', re.sub(r'/\*.*?\*/', '', _e, flags=re.S))[:-1]
HID = ('XS_P3LDS', 'XS_FUNC', 'XS_DISC', 'XS_SHAPE')         # xs_hidden(): not in Edexcel's lists

def quest_has(t, board): return t not in HID if board else TYPES.index(t) < TYPES.index('XS_NAPPROX')
def quest_topics(board):
    have = [(n, [t for t in ts if quest_has(t, board)]) for n, ts in TOPICS]
    return [(n, ts) for n, ts in have if ts]
def quest_keys(t, board=0, again=False):
    for i, (n, ts) in enumerate(quest_topics(board)):
        if t in ts:         # (a topic of one type opens it at once)
            return ['HOME', 'ALPHA', '7'] + ['PGUP'] * (len(TOPICS) // 3 + 1) * again + ['DOWN'] * i + ['OK'] + (['DOWN'] * ts.index(t) + ['OK'] if len(ts) > 1 else [])
    raise KeyError(t)
