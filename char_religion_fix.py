# -*- coding: utf-8 -*-
"""Fix province religion (ogre->great_maw, chaos_dwarf->chaos_undivided),
then reassign character religion from held title's province religion."""
import os, re
from collections import defaultdict, Counter

ROOT = r"C:\Users\Lenovo\Documents\Paradox Interactive\Crusader Kings III\mod\thumbawar1.9_2"

def read(p):
    with open(p, 'r', encoding='utf-8-sig', errors='replace') as f:
        return f.read()

# ---- 1. province religion fixes
FIX = {('ogre', 'sigmar'): 'great_maw', ('chaos_dwarf', 'sigmar'): 'chaos_undivided'}
n_fix = 0
pdir = os.path.join(ROOT, 'history', 'provinces')
for fn in os.listdir(pdir):
    if not fn.endswith('.txt'):
        continue
    p = os.path.join(pdir, fn)
    lines = read(p).splitlines()
    cur_culture = None
    changed = False
    for i, line in enumerate(lines):
        code = line.split('#')[0]
        mc = re.search(r'\bculture\s*=\s*([a-z_0-9]+)', code)
        if mc:
            cur_culture = mc.group(1)
        mr = re.match(r'^(\s*)religion\s*=\s*([a-z_0-9]+)\s*$', code)
        if mr and (cur_culture, mr.group(2)) in FIX:
            lines[i] = f"{mr.group(1)}religion = {FIX[(cur_culture, mr.group(2))]}"
            n_fix += 1
            changed = True
    if changed:
        with open(p, 'w', encoding='utf-8-sig', newline='\n') as f:
            f.write('\n'.join(lines) + '\n')
print(f"province religion fixed: {n_fix}")

# ---- 2. build chain: county -> province religion
order = {'e': 0, 'k': 1, 'd': 2, 'c': 3, 'b': 4}
c_barons = defaultdict(list)
d_counties = defaultdict(list)
k_duchies = defaultdict(list)
e_kingdoms = defaultdict(list)
stack = []
for line in read(os.path.join(ROOT, 'common', 'landed_titles', '00_landed_titles.txt')).splitlines():
    code = line.split('#')[0]
    m = re.match(r'^\s*((?:[ekdcb])_[A-Za-z0-9_]+)\s*=\s*\{', code)
    if m:
        key, tier = m.group(1), m.group(1)[0]
        while stack and order[stack[-1][0]] >= order[tier]:
            stack.pop()
        stack.append((tier, key))
        path = {t: k for t, k in stack}
        if tier == 'b':
            c_barons[path['c']].append(key)
        elif tier == 'c' and 'd' in path:
            d_counties[path['d']].append(key)
        elif tier == 'd' and 'k' in path:
            k_duchies[path['k']].append(key)
        elif tier == 'k' and 'e' in path:
            e_kingdoms[path['e']].append(key)

prov_rel = {}
for fn in os.listdir(pdir):
    if not fn.endswith('.txt'):
        continue
    cur = None
    for line in read(os.path.join(pdir, fn)).splitlines():
        code = line.split('#')[0]
        m = re.match(r'^\s*(\d+)\s*=\s*\{', code)
        if m:
            cur = int(m.group(1))
        if cur is not None:
            mr = re.search(r'\breligion\s*=\s*([a-z_0-9]+)', code)
            if mr and cur not in prov_rel:
                prov_rel[cur] = mr.group(1)
        if code.strip() == '}':
            cur = None

def county_religion(ckey):
    for b in c_barons.get(ckey, []):
        pid = int(b.split('_')[1]) if b.split('_')[1].isdigit() else None
        if pid and pid in prov_rel:
            return prov_rel[pid]
    return None
county_rel = {c: county_religion(c) for c in c_barons}

# ---- 3. character -> held titles
char_titles = defaultdict(list)
tdir = os.path.join(ROOT, 'history', 'titles')
START = (2696, 1, 1)
for fn in os.listdir(tdir):
    if not fn.endswith('.txt'):
        continue
    cur_title = None
    cur_date = None
    for line in read(os.path.join(tdir, fn)).splitlines():
        code = line.split('#')[0]
        mt = re.match(r'^\s*((?:[ekdcb])_[A-Za-z0-9_]+)\s*=\s*\{', code)
        if mt:
            cur_title = mt.group(1)
            continue
        md = re.match(r'^\s*(\d+)\.(\d+)\.(\d+)\s*=\s*\{', code)
        if md and cur_title:
            cur_date = tuple(map(int, md.groups()))
            continue
        mh = re.search(r'\bholder\s*=\s*(\d+)', code)
        if mh and cur_title and cur_date and cur_date <= START:
            char_titles[int(mh.group(1))].append((cur_date, cur_title))

def best_religion(titles):
    if not titles:
        return None
    titles = sorted(titles, key=lambda x: x[0], reverse=True)
    for pref in 'cdke':
        for _, t in titles:
            if t[0] != pref:
                continue
            if pref == 'c':
                r = county_rel.get(t)
                if r: return r
            elif pref == 'd':
                for cc in d_counties.get(t, []):
                    r = county_rel.get(cc)
                    if r: return r
            elif pref == 'k':
                for dd in k_duchies.get(t, []):
                    for cc in d_counties.get(dd, []):
                        r = county_rel.get(cc)
                        if r: return r
            elif pref == 'e':
                for kk in e_kingdoms.get(t, []):
                    for dd in k_duchies.get(kk, []):
                        for cc in d_counties.get(dd, []):
                            r = county_rel.get(cc)
                            if r: return r
    return None

# ---- 4. rewrite character religion
cfile = os.path.join(ROOT, 'history', 'characters', 'all_character_modified.txt')
lines = read(cfile).splitlines()
cur_char = None
stats = Counter()
changes = Counter()
for i, line in enumerate(lines):
    code = line.split('#')[0]
    m = re.match(r'^\s*(\d+)\s*=\s*\{', code)
    if m:
        cur_char = int(m.group(1))
    mr = re.match(r'^(\s*)religion\s*=\s*([a-z_0-9]+)\s*$', code)
    if mr and cur_char is not None:
        old = mr.group(2)
        new = best_religion(char_titles.get(cur_char))
        if new and new != old:
            lines[i] = f"{mr.group(1)}religion = {new}"
            stats['changed'] += 1
            changes[f"{old}->{new}"] += 1
        else:
            stats['unchanged' if new else 'no_mapping'] += 1
with open(cfile, 'w', encoding='utf-8-sig', newline='\n') as f:
    f.write('\n'.join(lines) + '\n')
print(f"char religion: changed={stats['changed']}, unchanged={stats['unchanged']}, no_mapping={stats['no_mapping']}")
for k, v in changes.most_common(12):
    print(f"  {k}: {v}")
