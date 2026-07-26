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

def blocks(path):
    """yield (key, depth0_block_text) for top-level blocks"""
    depth = 0
    cur_key, cur_lines = None, []
    for line in strip_comments(read(path)):
        m = re.match(r'^\s*([A-Za-z0-9_]+)\s*=\s*\{', line)
        if m and depth == 0:
            if cur_key: yield cur_key, '\n'.join(cur_lines)
            cur_key, cur_lines = m.group(1), [line]
        elif cur_key is not None:
            cur_lines.append(line)
        depth += line.count('{') - line.count('}')
        if depth == 0 and cur_key is not None:
            yield cur_key, '\n'.join(cur_lines)
            cur_key, cur_lines = None, []

# 1. duplicate pillar definitions across pillar files
print("=== DUPLICATE PILLAR DEFS ===")
pdir = os.path.join(ROOT, 'common', 'culture', 'pillars')
seen = {}
for fn in sorted(os.listdir(pdir)):
    if not fn.endswith('.txt'): continue
    for line in strip_comments(read(os.path.join(pdir, fn))):
        m = re.match(r'^\s*(heritage_[A-Za-z0-9_]+|language_[A-Za-z0-9_]+)\s*=\s*\{', line)
        if m:
            seen.setdefault(m.group(1), []).append(fn)
for k, fns in sorted(seen.items()):
    if len(fns) > 1:
        print(f"  {k}: {fns}")

# 2. easteregg character usage
print("\n=== EASTEREGG CHAR IDS USED OUTSIDE eastereggs? ===")
ids = set()
ec = os.path.join(ROOT, 'history', 'characters', 'eastereggs.txt')
for line in strip_comments(read(ec)):
    m = re.match(r'^\s*(\d+)\s*=\s*\{', line)
    if m: ids.add(m.group(1))
print(f"  eastereggs.txt defines {len(ids)} characters")
used = []
pat = re.compile(r'\bholder\s*=\s*(\d+)')
tdir = os.path.join(ROOT, 'history', 'titles')
for fn in sorted(os.listdir(tdir)):
    if not fn.endswith('.txt'): continue
    for line in strip_comments(read(os.path.join(tdir, fn))):
        for m in pat.finditer(line):
            if m.group(1) in ids:
                used.append((m.group(1), fn))
print(f"  referenced as title holders: {len(used)}")
for u in used[:10]: print(f"    {u}")

# 3. localization for unknown *r faith keys
print("\n=== LOC FOR *r FAITH KEYS ===")
keys = ['zhendanr','najialuosir','hundunhuangyuanr','nihekalar','nanmeidiguor',
        'zhongbushirenmowangguor','jiashikadelakekr','empirer','edier','aosuanr',
        'nuosikar','nanbuhundunhuangyuanr','heiseshanmaier','jisilifur','leimandiguor',
        'huishanr','xinshijiezhiminlingr']
locdir = os.path.join(ROOT, 'localization')
found = {}
for dirpath, _, files in os.walk(locdir):
    for fn in files:
        if not fn.endswith('.yml'): continue
        for line in read(os.path.join(dirpath, fn)).splitlines():
            for k in keys:
                if re.match(r'^\s*' + re.escape(k) + r'\s*:', line):
                    found.setdefault(k, line.strip())
for k in keys:
    print(f"  {k:28s} {found.get(k, '(no loc)')}")

# 4. duplicated TW faiths in vanilla files vs TW files - content compare
print("\n=== DUPLICATED FAITH DEFS (same key in 2 files) ===")
rdir = os.path.join(ROOT, 'common', 'religion', 'religion_types')
faith_files = {}
for fn in sorted(os.listdir(rdir)):
    if not fn.endswith('.txt'): continue
    # reuse faith parsing: track depth, faiths block at depth1->2
    depth, in_faiths, fd = 0, False, -1
    cur, cur_lines = None, []
    for line in strip_comments(read(os.path.join(rdir, fn))):
        m = re.match(r'^\s*([A-Za-z0-9_]+)\s*=\s*\{', line)
        if m:
            k = m.group(1)
            if k == 'faiths' and depth == 1:
                in_faiths, fd = True, 2
            elif in_faiths and depth == 2:
                cur, cur_lines = k, [line]
                faith_files.setdefault(k, []).append((fn, None))
        depth += line.count('{') - line.count('}')
        if in_faiths and depth < 2:
            in_faiths = False
for k, fns in sorted(faith_files.items()):
    if len(fns) > 1:
        print(f"  {k}: {[f for f,_ in fns]}")
print("CHECK DONE")
