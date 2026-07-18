# -*- coding: utf-8 -*-
"""End Times alignment fixes:
A. k_ship_graveyard: Alith Anar -> hero at Finubar's court; Luthor Harkon rules (vampire_coast)
B. k_troll_country provinces -> norscan_troll culture
C. beastmen: d_loren_forest counties (Drakwald) -> beastman, Khazrak One-Eye rules
D. Cathay dragons: Yin-Yin (k_eastmark), Li Dao (k_southmark)
E. Lizardmen: Gor-Rok promoted to k_south_lush_kingdom, Tiktaq'to to k_north_lush_kingdom
"""
import os, re, io

ROOT = r"C:\Users\Lenovo\Documents\Paradox Interactive\Crusader Kings III\mod\thumbawar1.9_2"

def read(p):
    with io.open(p, 'r', encoding='utf-8-sig', errors='replace') as f:
        return f.read()

def write(p, t):
    with io.open(p, 'w', encoding='utf-8-sig', newline='\n') as f:
        f.write(t)

# ---- county -> provinces map
order = {'e':0,'k':1,'d':2,'c':3,'b':4}
stack = []
c_provs = {}
k_counties = {}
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
            c_provs.setdefault(path['c'], []).append(int(key.split('_')[1]))
        elif tier == 'c':
            k_counties.setdefault(path.get('k'), []).append((path.get('d'), key))

# ---- A/B/C: province conversions
CONV = {}
for pid in [p for c in k_counties.get('k_ship_graveyard', []) for p in c_provs.get(c[1], [])]:
    CONV[pid] = ('vampire_coast', 'wsoran')
for pid in [p for c in k_counties.get('k_troll_country', []) for p in c_provs.get(c[1], [])]:
    CONV[pid] = ('norscan_troll', None)  # keep religion
for c in ['c_1376', 'c_1377', 'c_1378']:
    for pid in c_provs.get(c, []):
        CONV[pid] = ('beastman', 'chaos_undivided')

n = 0
pdir = os.path.join(ROOT, 'history', 'provinces')
for fn in os.listdir(pdir):
    if not fn.endswith('.txt'):
        continue
    p = os.path.join(pdir, fn)
    lines = read(p).splitlines()
    cur = None
    changed = False
    for i, line in enumerate(lines):
        code = line.split('#')[0]
        m = re.match(r'^\s*(\d+)\s*=\s*\{', code)
        if m:
            cur = int(m.group(1))
        if cur in CONV:
            cult, rel = CONV[cur]
            mc = re.match(r'^(\s*)culture\s*=\s*[a-z_0-9]+\s*$', code)
            if mc:
                lines[i] = f'{mc.group(1)}culture = {cult}'
                n += 1; changed = True; continue
            if rel:
                mr = re.match(r'^(\s*)religion\s*=\s*[a-z_0-9]+\s*$', code)
                if mr:
                    lines[i] = f'{mr.group(1)}religion = {rel}'
                    changed = True
    if changed:
        write(p, '\n'.join(lines) + '\n')
print(f"provinces converted: {n}")

# ---- characters: new 5 + alith_anar demote + gor_rok promote
chars_p = os.path.join(ROOT, 'history', 'characters', 'zzz_lore_characters.txt')
t = read(chars_p)
# alith_anar (3000018): add employer = finubar (3000015)
t = t.replace('''3000018 = {
	name = alith_anar''', '''3000018 = {
	name = alith_anar''')
m = re.search(r'(3000018 = \{.*?)(\n\})', t, re.S)
assert m
t = t[:m.start(2)] + '\n\t2696.1.1 = {\n\t\temployer = 3000015\n\t}' + t[m.end(2):]
# gor_rok (3000059): remove employer block (promoted to ruler)
t = re.sub(r'\n\t2696\.1\.1 = \{\n\t\temployer = 3000038\n\t\}', '', t)
new_chars = '''
3000064 = {
	name = luthor_harkon
	dynasty = 2300064
	religion = wsoran
	culture = vampire_coast
	martial = 12
	diplomacy = 6
	intrigue = 9
	stewardship = 6
	learning = 7
	prowess = 12
	trait = creature_vampire_coast
	trait = cruel2
	trait = sadistic
	trait = arrogant
	1800.1.1 = {
		birth = yes
	}
}

3000065 = {
	name = khazrak
	dynasty = 2300065
	religion = chaos_undivided
	culture = beastman
	martial = 13
	diplomacy = 3
	intrigue = 8
	stewardship = 3
	learning = 4
	prowess = 13
	trait = creature_beastman
	trait = wrathful
	trait = deceitful
	2650.1.1 = {
		birth = yes
	}
}

3000066 = {
	name = yin_yin
	dynasty = 2300003
	religion = cathayan_pantheon
	culture = cathay
	martial = 9
	diplomacy = 11
	intrigue = 8
	stewardship = 9
	learning = 9
	prowess = 8
	trait = creature_cathay
	trait = calm
	trait = diligent
	1800.1.1 = {
		birth = yes
	}
}

3000067 = {
	name = li_dao
	dynasty = 2300003
	religion = cathayan_pantheon
	culture = cathay
	martial = 10
	diplomacy = 7
	intrigue = 6
	stewardship = 8
	learning = 8
	prowess = 10
	trait = creature_cathay
	trait = wrathful
	trait = brave
	1800.1.1 = {
		birth = yes
	}
}

3000068 = {
	name = tiktaqto
	dynasty = 2300068
	religion = old_ones
	culture = lizardmen
	martial = 11
	diplomacy = 5
	intrigue = 7
	stewardship = 4
	learning = 6
	prowess = 12
	trait = creature_lizardmen
	trait = brave
	trait = diligent
	900.1.1 = {
		birth = yes
	}
}
'''
t = t.rstrip('\n') + '\n' + new_chars
t = t.replace('trait = cruel2\n', '')
write(chars_p, t)

dyn_p = os.path.join(ROOT, 'common', 'dynasties', '02_lore_dynasties.txt')
t = read(dyn_p)
t = t.rstrip('\n') + '''
2300064 = {
	name = "Harkon"
	culture = vampire_coast
}
2300065 = {
	name = "One-Eye"
	culture = beastman
}
2300068 = {
	name = "Tiktaq'to"
	culture = lizardmen
}
'''
write(dyn_p, t)

# ---- titles: fix k_ship_graveyard + append new k_ blocks
titles_p = os.path.join(ROOT, 'history', 'titles', 'zz_lore_kings.txt')
t = read(titles_p)
# remove Alith Anar's k_ship_graveyard block (holder 3000018 + its d_/c_ entries under that kingdom)
sg_duchies = [d for d, c in k_counties.get('k_ship_graveyard', [])]
sg_counties = [c for d, c in k_counties.get('k_ship_graveyard', [])]
blocks_to_strip = ['k_ship_graveyard'] + sg_duchies + sg_counties
for tb in blocks_to_strip:
    t = re.sub(r'\n?' + re.escape(tb) + r' = \{\n\t2696\.1\.1 = \{[^}]*\}\n\}', '', t, count=1)
# re-add with Luthor Harkon (3000064)
cap_d = sg_duchies[0] if sg_duchies else None
cap_c = sg_counties[0] if sg_counties else None
t = t.rstrip('\n') + f'''
k_ship_graveyard = {{
	2696.1.1 = {{
		holder = 3000064
		liege = 0
	}}
}}
'''
if cap_d:
    t += f'''{cap_d} = {{
	2696.1.1 = {{
		holder = 3000064
		liege = k_ship_graveyard
	}}
}}
'''
    for d in sg_duchies[1:]:
        t += f'''{d} = {{
	2696.1.1 = {{
		liege = k_ship_graveyard
	}}
}}
'''
if cap_c:
    t += f'''{cap_c} = {{
	2696.1.1 = {{
		holder = 3000064
		liege = {cap_d}
	}}
}}
'''

def add_kingdom(t, kkey, cid, liege):
    duchies = []
    seen = set()
    for d, c in k_counties.get(kkey, []):
        if d not in seen:
            duchies.append(d)
            seen.add(d)
    counties = [c for d, c in k_counties.get(kkey, [])]
    out = f'''
{kkey} = {{
	2696.1.1 = {{
		holder = {cid}
		liege = {liege}
	}}
}}
'''
    if duchies:
        out += f'''{duchies[0]} = {{
	2696.1.1 = {{
		holder = {cid}
		liege = {kkey}
	}}
}}
'''
        for d in duchies[1:]:
            out += f'''{d} = {{
	2696.1.1 = {{
		liege = {kkey}
	}}
}}
'''
    if counties:
        out += f'''{counties[0]} = {{
	2696.1.1 = {{
		holder = {cid}
		liege = {duchies[0] if duchies else kkey}
	}}
}}
'''
    return out + '\n'

t = add_kingdom(t, 'k_eastmark', 3000066, 'e_cathay')
t = add_kingdom(t, 'k_southmark', 3000067, 'e_cathay')
t = add_kingdom(t, 'k_south_lush_kingdom', 3000059, 'e_lustria')
t = add_kingdom(t, 'k_north_lush_kingdom', 3000068, 'e_lustria')
# Khazrak: 3 beastman counties independent
for c in ['c_1376', 'c_1377', 'c_1378']:
    t += f'''{c} = {{
	2696.1.1 = {{
		holder = 3000065
		liege = 0
	}}
}}
'''
write(titles_p, t)

# ---- loc
LOC_ZH = {
 'luthor_harkon': '卢瑟·哈肯', 'khazrak': '卡兹拉克·独眼', 'yin_yin': '胤隐',
 'li_dao': '黎导', 'tiktaqto': '提克塔克托',
}
LOC_EN = {
 'luthor_harkon': 'Luthor Harkon', 'khazrak': 'Khazrak One-Eye', 'yin_yin': 'Yin-Yin',
 'li_dao': 'Li Dao', 'tiktaqto': "Tiktaq'to",
}
zh_p = os.path.join(ROOT, 'localization', 'simp_chinese', 'thumb_name_l_simp_chinese.yml')
t = read(zh_p)
add = ''
for k, v in LOC_ZH.items():
    if f' {k}:' not in t:
        add += f'  {k}: "{v}"\n'
if add:
    if not t.endswith('\n'): t += '\n'
    t += '\n  # ET alignment\n' + add
write(zh_p, t)
en_p = os.path.join(ROOT, 'localization', 'english', 'tw_core_l_english.yml')
t = read(en_p)
add = ''
for k, v in LOC_EN.items():
    if f' {k}:' not in t:
        add += f' {k}: "{v}"\n'
if add:
    if not t.endswith('\n'): t += '\n'
    t += '\n # ET alignment\n' + add
write(en_p, t)
print("ET ALIGNMENT DONE")
