# -*- coding: utf-8 -*-
"""Phase 3 traits: rename pinyin trait keys, fix invalid modifier,
add 11 new race traits, extend copy_race_effect, update loc."""
import os, re

ROOT = r"C:\Users\Lenovo\Documents\Paradox Interactive\Crusader Kings III\mod\thumbawar1.9_2"

RENAMES = [
    ('creature_nuosikahuman', 'creature_norscan'),
    ('creature_nuosikajumo', 'creature_norscan_troll'),
    ('creature_nanfangwangguo', 'creature_southern_realms'),
    ('creature_bloodsucker', 'creature_vampire'),
    ('creature_jisilifu', 'creature_kislev'),
    ('creature_batuoniya', 'creature_bretonnia'),
    ('creature_airen', 'creature_dwarf'),
    ('creature_shuren', 'creature_skaven'),
]
EXTS = ['.txt', '.yml']
total = {}
for dirpath, dirs, files in os.walk(ROOT):
    if '.git' in dirpath:
        continue
    for fn in files:
        if not any(fn.endswith(e) for e in EXTS) or fn.endswith('.info'):
            continue
        p = os.path.join(dirpath, fn)
        with open(p, 'r', encoding='utf-8-sig', errors='replace') as f:
            text = f.read()
        changed = False
        for old, new in RENAMES:
            rx = re.compile(r'(?<![a-z0-9_])' + re.escape(old) + r'(?![a-z0-9])')
            text, n = rx.subn(new, text)
            if n:
                total[old] = total.get(old, 0) + n
                changed = True
        if changed:
            with open(p, 'w', encoding='utf-8-sig', newline='\n') as f:
                f.write(text)
print("renames:", total)

# fix invalid modifier in creature_skaven (was creature_shuren)
tp = os.path.join(ROOT, 'common', 'traits', '00_race_traits.txt')
with open(tp, 'r', encoding='utf-8-sig', errors='replace') as f:
    t = f.read()
t2 = t.replace('inheritance = 2', 'stewardship = 2')
assert t2 != t
with open(tp, 'w', encoding='utf-8-sig', newline='\n') as f:
    f.write(t2)
print("fixed inheritance=2 -> stewardship=2")
