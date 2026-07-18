import os, re

ROOT = r"C:\Users\Lenovo\Documents\Paradox Interactive\Crusader Kings III\mod\thumbawar1.9_2"

def read(path):
    with open(path, 'r', encoding='utf-8-sig', errors='replace') as f:
        return f.read()

def strip_comments(text):
    out = []
    for line in text.splitlines():
        i = line.find('#')
        out.append(line[:i] if i >= 0 else line)
    return out

def top_keys(path):
    """keys at brace depth 0"""
    depth = 0
    keys = []
    for line in strip_comments(read(path)):
        m = re.match(r'^\s*([A-Za-z0-9_]+)\s*=\s*\{', line)
        if m and depth == 0:
            keys.append(m.group(1))
        depth += line.count('{') - line.count('}')
    return keys

def faith_keys(path):
    """religion groups (depth 0) and faith keys (inside faiths={} at depth 2)"""
    depth = 0
    in_faiths = False
    faiths_depth = -1
    groups, faiths = [], []
    for line in strip_comments(read(path)):
        m = re.match(r'^\s*([A-Za-z0-9_]+)\s*=\s*\{', line)
        if m:
            k = m.group(1)
            if depth == 0:
                groups.append(k)
            elif in_faiths and depth == faiths_depth:
                faiths.append(k)
            if k == 'faiths' and not in_faiths:
                in_faiths = True
                faiths_depth = depth + 1
        depth += line.count('{') - line.count('}')
        if in_faiths and depth < faiths_depth:
            in_faiths = False
    return groups, faiths

# 1. culture keys
print("=== CULTURE KEYS ===")
cultures = []
cdir = os.path.join(ROOT, 'common', 'culture', 'cultures')
for fn in sorted(os.listdir(cdir)):
    if fn.endswith('.txt'):
        for k in top_keys(os.path.join(cdir, fn)):
            cultures.append((k, fn))
for k, fn in cultures:
    print(f"  {k:30s} {fn}")
print(f"  TOTAL: {len(cultures)}")

# 2. religion groups + faiths
print("\n=== RELIGION GROUPS & FAITHS (TW files only) ===")
rdir = os.path.join(ROOT, 'common', 'religion', 'religion_types')
tw_files = ['00_chaos.txt','00_dark.txt','00_orc.txt','00_nuosikar.txt','00_gaomao.txt','00_oder.txt']
all_groups, all_faiths = [], []
for fn in sorted(os.listdir(rdir)):
    if not fn.endswith('.txt'):
        continue
    g, f = faith_keys(os.path.join(rdir, fn))
    all_groups += [(x, fn) for x in g]
    all_faiths += [(x, fn) for x in f]
    if fn in tw_files or any('chaos' in x or 'dark' in x or 'orc' in x for x in g):
        print(f"--- {fn}")
        for x in g: print(f"  GROUP: {x}")
        for x in f: print(f"  FAITH: {x}")
print(f"\n  ALL GROUPS ({len(all_groups)}): " + ', '.join(sorted(set(x for x,_ in all_groups))))
print(f"\n  ALL FAITHS ({len(all_faiths)}):")
for x, fn in sorted(all_faiths):
    print(f"    {x:30s} {fn}")

# 3. defined pillars
print("\n=== DEFINED PILLARS (heritage/language) ===")
pdir = os.path.join(ROOT, 'common', 'culture', 'pillars')
defined_h, defined_l = set(), set()
for fn in sorted(os.listdir(pdir)):
    if not fn.endswith('.txt'):
        continue
    for k in top_keys(os.path.join(pdir, fn)):
        if k.startswith('heritage_'): defined_h.add(k)
        if k.startswith('language_'): defined_l.add(k)
print(f"  heritage ({len(defined_h)}): " + ', '.join(sorted(defined_h)))
print(f"  language ({len(defined_l)}): " + ', '.join(sorted(defined_l)))

# 4. vanilla leftover refs in history
print("\n=== VANILLA LEFTOVER REFS IN MOD ===")
leftovers = ['anglo_saxon','swedish','norse','polish','french','saxon','scottish','norwegian',
             'lithuanian','italian','irish','franconian','finnish','ethiopian',
             'catholic','norse_pagan','west_african_pagan','insular_celtic','haymanot',
             'finnish_pagan','bogomilist','baltic_pagan','ashari','orthodox','sunni']
pat = re.compile(r'\b(culture|religion)\s*=\s*(' + '|'.join(leftovers) + r')\b')
hits = {}
for dirpath, _, files in os.walk(ROOT):
    if '.git' in dirpath: continue
    for fn in files:
        if not fn.endswith('.txt'): continue
        p = os.path.join(dirpath, fn)
        for i, line in enumerate(strip_comments(read(p)), 1):
            for m in pat.finditer(line):
                key = f"{m.group(2)}"
                hits.setdefault(key, []).append(f"{os.path.relpath(p, ROOT)}:{i}")
for k in sorted(hits):
    locs = hits[k]
    print(f"  {k}: {len(locs)}x -> {locs[0]}" + (f" (+{len(locs)-1} more)" if len(locs)>1 else ""))
print("ENUM DONE")
