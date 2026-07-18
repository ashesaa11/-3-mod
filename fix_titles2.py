# -*- coding: utf-8 -*-
"""Robust title rewrite: ship_graveyard -> Luthor Harkon, append new kingdoms + Khazrak."""
import re, io, os

ROOT = r"C:\Users\Lenovo\Documents\Paradox Interactive\Crusader Kings III\mod\thumbawar1.9_2"
TP = os.path.join(ROOT, 'history', 'titles', 'zz_lore_kings.txt')

with io.open(TP, 'r', encoding='utf-8-sig') as f:
    lines = f.read().splitlines()

# --- parse landed structure for append targets
def read(p):
    with io.open(p, 'r', encoding='utf-8-sig', errors='replace') as f:
        return f.read()
order = {'e':0,'k':1,'d':2,'c':3,'b':4}
stack = []
k_struct = {}
for line in read(os.path.join(ROOT, 'common', 'landed_titles', '00_landed_titles.txt')).splitlines():
    code = line.split('#')[0]
    m = re.match(r'^\s*((?:[ekdc])_[A-Za-z0-9_]+)\s*=\s*\{', code)
    if m:
        key, tier = m.group(1), m.group(1)[0]
        while stack and order[stack[-1][0]] >= order[tier]:
            stack.pop()
        stack.append((tier, key))
        path = {t: k for t, k in stack}
        if tier == 'c':
            k_struct.setdefault(path.get('k'), []).append((path.get('d'), key))

def top_block_spans(lines):
    """(key, start, end_inclusive) for depth-0 blocks"""
    depth = 0
    spans = []
    cur, start = None, 0
    for i, line in enumerate(lines):
        code = line.split('#')[0]
        m = re.match(r'^\s*([A-Za-z0-9_]+)\s*=\s*\{', code)
        if m and depth == 0:
            cur, start = m.group(1), i
        depth += code.count('{') - code.count('}')
        if depth == 0 and cur is not None:
            spans.append((cur, start, i))
            cur = None
    return spans

# --- original holders per title
title_holder = {}
tdir = os.path.join(ROOT, 'history', 'titles')
for fn in os.listdir(tdir):
    if not fn.endswith('.txt') or fn == 'zz_lore_kings.txt':
        continue
    cur_t = None
    for line in read(os.path.join(tdir, fn)).splitlines():
        code = line.split('#')[0]
        mt = re.match(r'^\s*((?:[ekdcb])_[A-Za-z0-9_]+)\s*=\s*\{', code)
        if mt:
            cur_t = mt.group(1)
            continue
        mh = re.search(r'\bholder\s*=\s*(\d+)', code)
        if mh and cur_t:
            title_holder[cur_t] = int(mh.group(1))

# --- 1. ship_graveyard: swap holder 3000018 -> 3000064, liege e_ulthuan -> 0
spans = top_block_spans(lines)
sg_related = {'k_ship_graveyard'} | {d for d, c in k_struct.get('k_ship_graveyard', [])} | {c for d, c in k_struct.get('k_ship_graveyard', [])}
out = []
for i, line in enumerate(lines):
    in_span = any(s <= i <= e for k2, s, e in spans if k2 in sg_related)
    if in_span:
        line = line.replace('holder = 3000018', 'holder = 3000064')
        line = re.sub(r'(\s*)liege = e_ulthuan\s*$', r'\g<1>liege = 0', line)
    out.append(line)
lines = out

# --- 2. append blocks
def kingdom_block(kkey, cid, liege):
    pairs = k_struct.get(kkey, [])
    duchies = []
    for d, c in pairs:
        if d not in duchies:
            duchies.append(d)
    counties = [c for d, c in pairs]
    b = [f'{kkey} = {{', '\t2696.1.1 = {', f'\t\tholder = {cid}', f'\t\tliege = {liege}', '\t}', '}']
    if duchies:
        b += [f'{duchies[0]} = {{', '\t2696.1.1 = {', f'\t\tholder = {cid}', f'\t\tliege = {kkey}', '\t}', '}']
        for d in duchies[1:]:
            orig = title_holder.get(d)
            hb = [f'\t\tholder = {orig}'] if orig else []
            b += [f'{d} = {{', '\t2696.1.1 = {'] + hb + [f'\t\tliege = {kkey}', '\t}', '}']
        if counties:
            b += [f'{counties[0]} = {{', '\t2696.1.1 = {', f'\t\tholder = {cid}', f'\t\tliege = {duchies[0]}', '\t}', '}']
    return b

lines += kingdom_block('k_eastmark', 3000066, 'e_cathay')
lines += kingdom_block('k_southmark', 3000067, 'e_cathay')
lines += kingdom_block('k_south_lush_kingdom', 3000059, 'e_lustria')
lines += kingdom_block('k_north_lush_kingdom', 3000068, 'e_lustria')
for c in ['c_1376', 'c_1377', 'c_1378']:
    lines += [f'{c} = {{', '\t2696.1.1 = {', '\t\tholder = 3000065', '\t\tliege = 0', '\t}', '}']

with io.open(TP, 'w', encoding='utf-8-sig', newline='\n') as f:
    f.write('\n'.join(lines) + '\n')
print("titles rewritten:", len(lines), "lines")
