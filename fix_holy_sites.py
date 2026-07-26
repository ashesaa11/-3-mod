# -*- coding: utf-8 -*-
"""Assign lore-appropriate counties to TW holy sites.
Pick first c_ under first d_ under the target k_ (or first k_ of target e_)."""
import os, re

ROOT = r"C:\Users\Lenovo\Documents\Paradox Interactive\Crusader Kings III\mod\thumbawar1.9_2"
LT = os.path.join(ROOT, 'common', 'landed_titles', '00_landed_titles.txt')
HS = os.path.join(ROOT, 'common', 'religion', 'holy_site_types', '01_tw_holy_sites.txt')

with open(LT, 'r', encoding='utf-8-sig', errors='replace') as f:
    lines = f.read().splitlines()

# build tree: first county per kingdom, first kingdom per empire
first_c_of_k = {}
first_k_of_e = {}
stack = []  # list of (tier, key)
for line in lines:
    code = line.split('#')[0]
    m = re.match(r'^\s*((?:[ekdcb])_[A-Za-z0-9_]+)\s*=\s*\{', code)
    if m:
        key = m.group(1)
        tier = key[0]
        # pop stack to correct depth
        order = {'e': 0, 'k': 1, 'd': 2, 'c': 3, 'b': 4}
        while stack and order[stack[-1][0]] >= order[tier]:
            stack.pop()
        stack.append((tier, key))
        if tier == 'c':
            path = {t: k for t, k in stack}
            kk = path.get('k')
            ee = path.get('e')
            if kk and kk not in first_c_of_k:
                first_c_of_k[kk] = key
            if ee and kk and ee not in first_k_of_e:
                first_k_of_e[ee] = kk
    # no need to handle closes explicitly due to order-pop logic on next key

def county_of_kingdom(k):
    return first_c_of_k.get(k)

def county_of_empire(e):
    k = first_k_of_e.get(e)
    return first_c_of_k.get(k) if k else None

SITE_MAP = {
    'sigmar_1':            ('k', 'k_reikland'),
    'ulric_1':             ('k', 'k_middenland'),
    'ursun_1':             ('e', 'e_kislev'),
    'lady_of_the_lake_1':  ('k', 'k_couronne'),
    'ancestor_gods_1':     ('k', 'k_of_ages'),
    'athel_loren_1':       ('k', 'k_loren'),
    'dark_gods_1':         ('e', 'e_norsca'),
    'great_horned_rat_1':  ('k', 'k_tilea'),
    'gork_mork_1':         ('k', 'k_north_badlands'),
    'southern_pantheon_1': ('k', 'k_estalia'),
    'chaos_beastman_1':    ('k', 'k_northern_forests'),
    'chaos_nurgle_1':      ('k', 'k_northern_wastes'),
    'wsoran_1':            ('k', 'k_sylvania'),
}

assign = {}
for site, (tier, key) in SITE_MAP.items():
    c = county_of_kingdom(key) if tier == 'k' else county_of_empire(key)
    assign[site] = c
    print(f"{site:22s} <- {key} -> {c}")

with open(HS, 'r', encoding='utf-8-sig', errors='replace') as f:
    hs_lines = f.read().splitlines()
out = []
for line in hs_lines:
    m = re.match(r'^([a-z_0-9]+)\s*=\s*\{\s*county\s*=\s*(c_\d+)\s*\}', line)
    if m and m.group(1) in assign and assign[m.group(1)]:
        out.append(f'{m.group(1)} = {{ county = {assign[m.group(1)]} }}')
    else:
        out.append(line)
with open(HS, 'w', encoding='utf-8-sig', newline='\n') as f:
    f.write('\n'.join(out) + '\n')
print("HOLY SITES UPDATED")
