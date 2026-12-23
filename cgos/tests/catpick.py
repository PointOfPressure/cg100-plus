"""The keys that pick CG100+'s own commands (not sec, cosec, cot: functions, with no command help) from the Catalog, read from tools/mkcatalog.py's ALG_GROUPS and
CALC_GROUPS: PICK['solve'] = 'CATALOG COMMA OK DOWN DOWN DOWN OK' (Algebra > its group > its row)."""
import re
_src = open('../tools/mkcatalog.py', encoding='latin1').read()

def groups(name):
    ns = {}
    exec(re.search(r'\n(' + name + r' = \[\n.*?\n\])', _src, re.S).group(1), ns)
    return [(title, cmds.split()) for title, cmds in ns[name]]

PICK = {}
for _key, _name in (('COMMA', 'ALG_GROUPS'), ('SIN', 'CALC_GROUPS')):      # the rows badged G and H (Sci Constants is A, Formulae B)
    for _g, (_title, _cmds) in enumerate(groups(_name)):
        for _k, _c in enumerate(_cmds):
            if _c not in ('sec', 'cosec', 'cot'): PICK[_c] = 'CATALOG %s %sOK %sOK' % (_key, 'DOWN ' * _g, 'DOWN ' * _k)
