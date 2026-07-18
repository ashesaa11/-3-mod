# -*- coding: utf-8 -*-
"""Deploy Skaven: Clan Skryre (Skavenblight, Tilea) + Clan Pestilens (Lustria).
- convert provinces of chosen counties to skaven culture + great_horned_rat
- new characters: Ikit Claw, Lord Skrolk, Thanquol (hero)
- title override zz_skaven.txt: skaven rulers hold their counties independent
- loc: rename c_2888 to Skavenblight / 斯卡文魔都
"""
import os, re, io

ROOT = r"C:\Users\Lenovo\Documents\Paradox Interactive\Crusader Kings III\mod\thumbawar1.9_2"

SKAVEN = {
    'c_2888': ('clan_skryre', '斯卡文魔都', 'Skavenblight'),
    'c_2890': ('clan_skryre', '枯萎沼泽', 'Blighted Marshes'),
    'c_3588': ('clan_pestilens', '奎特扎', 'Quetza'),
}

def read(p):
    with io.open(p, 'r', encoding='utf-8-sig', errors='replace') as f:
        return f.read()

# 1. counties -> provinces (b_N ~ province N)
order = {'e':0,'k':1,'d':2,'c':3,'b':4}
stack = []
c_provs = {c: [] for c in SKAVEN}
for line in read(os.path.join(ROOT, 'common', 'landed_titles', '00_landed_titles.txt')).splitlines():
    code = line.split('#')[0]
    m = re.match(r'^\s*((?:[ekdcb])_[A-Za-z0-9_]+)\s*=\s*\{', code)
    if m:
        key, tier = m.group(1), m.group(1)[0]
        while stack and order[stack[-1][0]] >= order[tier]:
            stack.pop()
        stack.append((tier, key))
        path = {t: k for t, k in stack}
        if tier == 'b' and path.get('c') in SKAVEN:
            c_provs[path['c']].append(int(key.split('_')[1]))

target_provs = {}
for c, provs in c_provs.items():
    cult = SKAVEN[c][0]
    for pid in provs:
        target_provs[pid] = cult
print("province targets:", {c: len(v) for c, v in c_provs.items()})

# 2. rewrite province culture/religion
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
        if cur in target_provs:
            cult = target_provs[cur]
            mc = re.match(r'^(\s*)culture\s*=\s*[a-z_0-9]+\s*$', code)
            if mc:
                lines[i] = f'{mc.group(1)}culture = {cult}'
                n += 1; changed = True; continue
            mr = re.match(r'^(\s*)religion\s*=\s*[a-z_0-9]+\s*$', code)
            if mr:
                lines[i] = f'{mr.group(1)}religion = great_horned_rat'
                changed = True
    if changed:
        with io.open(p, 'w', encoding='utf-8-sig', newline='\n') as f:
            f.write('\n'.join(lines) + '\n')
print(f"provinces converted: {n}")

# 3. characters
chars = '''# Skaven characters
3000061 = {
	name = ikit_claw
	dynasty = 2300061
	religion = great_horned_rat
	culture = clan_skryre
	martial = 10
	diplomacy = 6
	intrigue = 12
	stewardship = 9
	learning = 13
	prowess = 7
	trait = creature_skaven
	trait = deceitful
	trait = diligent
	2660.1.1 = {
		birth = yes
	}
}

3000062 = {
	name = lord_skrolk
	dynasty = 2300062
	religion = great_horned_rat
	culture = clan_pestilens
	martial = 11
	diplomacy = 4
	intrigue = 9
	stewardship = 5
	learning = 10
	prowess = 10
	trait = creature_skaven
	trait = zealous
	trait = callous
	2655.1.1 = {
		birth = yes
	}
}

3000063 = {
	name = thanquol
	dynasty = 2300063
	religion = great_horned_rat
	culture = clan_skryre
	martial = 7
	diplomacy = 9
	intrigue = 14
	stewardship = 6
	learning = 12
	prowess = 6
	trait = creature_skaven
	trait = deceitful
	trait = cynical
	2665.1.1 = {
		birth = yes
	}
	2696.1.1 = {
		employer = 3000061
	}
}
'''
with io.open(os.path.join(ROOT, 'history', 'characters', 'zzz_skaven.txt'), 'w', encoding='utf-8-sig', newline='\n') as f:
    f.write(chars)

dyn = '''2300061 = {
	name = "Clan Skryre"
	culture = clan_skryre
}
2300062 = {
	name = "Clan Pestilens"
	culture = clan_pestilens
}
2300063 = {
	name = "Grey Seers"
	culture = clan_skryre
}
'''
with io.open(os.path.join(ROOT, 'common', 'dynasties', '03_skaven_dynasties.txt'), 'w', encoding='utf-8-sig', newline='\n') as f:
    f.write(dyn)

# 4. titles override
titles = '''# Skaven territories (Under-Empire cells, independent)
c_2888 = {
	2696.1.1 = {
		holder = 3000061
		liege = 0
	}
}
c_2890 = {
	2696.1.1 = {
		holder = 3000061
		liege = c_2888
	}
}
c_3588 = {
	2696.1.1 = {
		holder = 3000062
		liege = 0
	}
}
'''
with io.open(os.path.join(ROOT, 'history', 'titles', 'zz_skaven.txt'), 'w', encoding='utf-8-sig', newline='\n') as f:
    f.write(titles)

# 5. loc
zh = os.path.join(ROOT, 'localization', 'simp_chinese', 'thumb_titles_l_simp_chinese.yml')
t = read(zh)
for c, (cult, zhn, enn) in SKAVEN.items():
    t = re.sub(rf'({c}: ")[^"]*(")', rf'\g<1>{zhn}\g<2>', t)
names_zh = '''
  # Skaven
  ikit_claw: "伊基特·克劳"
  lord_skrolk: "斯克罗克领主"
  thanquol: "川奎罗"
'''
namezh = os.path.join(ROOT, 'localization', 'simp_chinese', 'thumb_name_l_simp_chinese.yml')
t2 = read(namezh)
if 'ikit_claw:' not in t2:
    if not t2.endswith('\n'): t2 += '\n'
    t2 += names_zh
with io.open(namezh, 'w', encoding='utf-8-sig', newline='\n') as f:
    f.write(t2)
with io.open(zh, 'w', encoding='utf-8-sig', newline='\n') as f:
    f.write(t)

en = os.path.join(ROOT, 'localization', 'english', 'tw_core_l_english.yml')
t3 = read(en)
add = ''
for c, (cult, zhn, enn) in SKAVEN.items():
    if f' {c}:' in t3:
        t3 = re.sub(rf'({c}: ")[^"]*(")', rf'\g<1>{enn}\g<2>', t3)
    else:
        add += f' {c}: "{enn}"\n'
for k, v in [('ikit_claw','Ikit Claw'), ('lord_skrolk','Lord Skrolk'), ('thanquol','Thanquol')]:
    if f' {k}:' not in t3:
        add += f' {k}: "{v}"\n'
if add:
    if not t3.endswith('\n'): t3 += '\n'
    t3 += '\n # Skaven\n' + add
with io.open(en, 'w', encoding='utf-8-sig', newline='\n') as f:
    f.write(t3)
print("SKAVEN DEPLOYED")
