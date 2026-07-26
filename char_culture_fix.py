# -*- coding: utf-8 -*-
"""Reassign character culture from their held title's province culture.
Chain: character -> held title (history/titles) -> de jure county (landed_titles)
-> capital barony -> province (b_N ~ province N) -> province culture.
Usage: python char_culture_fix.py dry | apply
"""
import os, re, sys
from collections import defaultdict

ROOT = r"C:\Users\Lenovo\Documents\Paradox Interactive\Crusader Kings III\mod\thumbawar1.9_2"
MODE = sys.argv[1] if len(sys.argv) > 1 else 'dry'

def read(p):
    with open(p, 'r', encoding='utf-8-sig', errors='replace') as f:
        return f.read()

# ---- 1. landed_titles tree: c_->baronies, d_->counties, k_->duchies, e_->kingdoms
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

# ---- 2. province -> culture
prov_culture = {}
prov_religion = {}
pdir = os.path.join(ROOT, 'history', 'provinces')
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
            mc = re.search(r'\bculture\s*=\s*([a-z][a-z0-9_]*)\b', code)
            if mc and cur not in prov_culture:
                prov_culture[cur] = mc.group(1)
            mr = re.search(r'\breligion\s*=\s*([a-z][a-z0-9_]*)\b', code)
            if mr and cur not in prov_religion:
                prov_religion[cur] = mr.group(1)
        if code.strip() == '}':
            cur = None

# ---- 3. county -> culture (via first barony with a known province culture)
def county_culture(ckey):
    for b in c_barons.get(ckey, []):
        pid = int(b.split('_')[1]) if b.split('_')[1].isdigit() else None
        if pid and pid in prov_culture:
            return prov_culture[pid]
    return None

county_cult = {c: county_culture(c) for c in c_barons}
have = sum(1 for v in county_cult.values() if v)
print(f"counties with culture mapping: {have}/{len(c_barons)}")

# ---- 4. character -> held titles at 2696.1.1
char_titles = defaultdict(list)
tdir = os.path.join(ROOT, 'history', 'titles')
START = (2696, 1, 1)
def datele(d1, d2):
    return d1 <= d2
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
        if mh and cur_title and cur_date and datele(cur_date, START):
            char_titles[int(mh.group(1))].append((cur_date, cur_title))

def best_culture(titles):
    if not titles:
        return None
    # latest date first, county tier preferred
    titles = sorted(titles, key=lambda x: x[0], reverse=True)
    for pref in 'cdke':
        for _, t in titles:
            if t[0] != pref:
                continue
            if pref == 'c':
                c = county_cult.get(t)
                if c: return c
            elif pref == 'd':
                for cc in d_counties.get(t, []):
                    c = county_cult.get(cc)
                    if c: return c
            elif pref == 'k':
                for dd in k_duchies.get(t, []):
                    for cc in d_counties.get(dd, []):
                        c = county_cult.get(cc)
                        if c: return c
            elif pref == 'e':
                for kk in e_kingdoms.get(t, []):
                    for dd in k_duchies.get(kk, []):
                        for cc in d_counties.get(dd, []):
                            c = county_cult.get(cc)
                            if c: return c
    return None

# ---- 5. rewrite characters
cfile = os.path.join(ROOT, 'history', 'characters', 'all_character_modified.txt')
lines = read(cfile).splitlines()
out = []
cur_char = None
stats = defaultdict(int)
changes = defaultdict(int)
for line in lines:
    code = line.split('#')[0]
    m = re.match(r'^\s*(\d+)\s*=\s*\{', code)
    if m:
        cur_char = int(m.group(1))
    mc = re.match(r'^(\s*)culture\s*=\s*([a-z][a-z0-9_]*)\s*$', code)
    if mc and cur_char is not None:
        old = mc.group(2)
        new = best_culture(char_titles.get(cur_char))
        if new and new != old:
            line = f"{mc.group(1)}culture = {new}"
            stats['changed'] += 1
            changes[f"{old}->{new}"] += 1
        else:
            stats['unchanged' if new else 'no_mapping'] += 1
    out.append(line)

print(f"changed: {stats['changed']}, unchanged: {stats['unchanged']}, no_mapping: {stats['no_mapping']}")
print("top transitions:")
for k, v in sorted(changes.items(), key=lambda x: -x[1])[:15]:
    print(f"  {k}: {v}")

if MODE == 'apply':
    with open(cfile, 'w', encoding='utf-8-sig', newline='\n') as f:
        f.write('\n'.join(out) + '\n')
    print("APPLIED")
else:
    print("DRY RUN")
