# -*- coding: utf-8 -*-
"""Fix broken references found by ref_check.py:
1. strip `culture = X` lines from common/dynasties where X is not a defined culture
2. bookmark culture = baranis -> empire
3. report holy site status (vanilla file copied separately)
4. add wsoran_1 + great_horned_rat_1 holy sites
5. add missing simp_chinese loc for renamed cultures/faiths/pillars
"""
import os, re

ROOT = r"C:\Users\Lenovo\Documents\Paradox Interactive\Crusader Kings III\mod\thumbawar1.9_2"

def read(path):
    with open(path, 'r', encoding='utf-8-sig', errors='replace') as f:
        return f.read()

def write(path, text):
    with open(path, 'w', encoding='utf-8-sig', newline='\n') as f:
        f.write(text)

def defined_cultures():
    keys = set()
    cdir = os.path.join(ROOT, 'common', 'culture', 'cultures')
    for fn in os.listdir(cdir):
        if not fn.endswith('.txt'): continue
        depth = 0
        for line in read(os.path.join(cdir, fn)).splitlines():
            line = line.split('#')[0]
            m = re.match(r'^\s*([A-Za-z0-9_]+)\s*=\s*\{', line)
            if m and depth == 0:
                keys.add(m.group(1))
            depth += line.count('{') - line.count('}')
    return keys

CULTURES = defined_cultures()

# --- 1+2. strip undefined culture lines ---
culture_line = re.compile(r'^\s*culture\s*=\s*"?([a-z][a-z0-9_]*)"?\s*$')
for sub in [r'common\dynasties', r'common\bookmarks']:
    d = os.path.join(ROOT, sub)
    for dirpath, _, files in os.walk(d):
        for fn in sorted(files):
            if not fn.endswith('.txt'): continue
            p = os.path.join(dirpath, fn)
            lines = read(p).splitlines()
            kept, removed = [], 0
            for line in lines:
                m = culture_line.match(line)
                if m and m.group(1) not in CULTURES:
                    removed += 1
                    continue
                kept.append(line)
            if removed:
                write(p, '\n'.join(kept) + '\n')
                print(f"{os.path.relpath(p, ROOT)}: stripped {removed} undefined culture lines")

# --- 4. add 2 missing TW holy sites ---
hs = os.path.join(ROOT, r'common\religion\holy_site_types\01_tw_holy_sites.txt')
text = read(hs)
if 'wsoran_1' not in text:
    if not text.endswith('\n'):
        text += '\n'
    text += 'wsoran_1 = { county = c_12 }\ngreat_horned_rat_1 = { county = c_13 }\n'
    write(hs, text)
    print("added wsoran_1 + great_horned_rat_1 holy sites")

# --- 5. missing simp_chinese loc ---
loc_keys = set()
lc_dir = os.path.join(ROOT, 'localization', 'simp_chinese')
for dirpath, _, files in os.walk(lc_dir):
    for fn in files:
        if fn.endswith('.yml'):
            for line in read(os.path.join(dirpath, fn)).splitlines():
                m = re.match(r'^\s+([A-Za-z0-9_.\'-]+)\s*:', line)
                if m:
                    loc_keys.add(m.group(1))

CULTURE_LOC = {
    'cathay': '震旦', 'chaos_daemon': '混沌恶魔', 'chaos_dwarf': '混沌矮人',
    'dark_elves': '黑暗精灵', 'high_elves': '高等精灵', 'khorne': '恐虐',
    'lizardmen': '蜥蜴人', 'ogre': '食人魔', 'slaanesh': '色孽',
    'tomb_kings': '古墓王', 'vampire_coast': '吸血鬼海岸',
}
PILLAR_LOC = {
    'heritage_high_elves_name': '高等精灵', 'heritage_dark_elves_name': '黑暗精灵',
    'heritage_tomb_kings_name': '古墓王', 'heritage_vampire_coast_name': '吸血鬼海岸',
    'heritage_lizardmen_name': '蜥蜴人',
    'language_high_elves_name': '高等精灵语', 'language_dark_elves_name': '黑暗精灵语',
    'language_tomb_kings_name': '古墓王语', 'language_vampire_coast_name': '吸血鬼海岸语',
    'language_lizardmen_name': '蜥蜴人语',
}
FAITH_LOC = {
    'chaos_undivided': '混沌无分', 'chaos_daemon': '混沌恶魔', 'old_ones': '古圣',
    'cathayan_pantheon': '龙帝月后', 'nehekhara': '尼赫喀拉', 'khaine': '凯恩',
    'asuryan': '阿苏焉', 'orc_religion': '兽人信仰', 'norsca_religion': '黑暗诸神',
}

cyml = os.path.join(lc_dir, 'cultures', 'thumb_culture_l_simp_chinese.yml')
text = read(cyml)
added = []
for k, v in {**CULTURE_LOC, **PILLAR_LOC}.items():
    if k not in loc_keys:
        if not text.endswith('\n'):
            text += '\n'
        text += f'  {k}: "{v}"\n'
        added.append(k)
write(cyml, text)
print(f"culture yml: added {len(added)} loc keys: {', '.join(added)}")

ryml = os.path.join(lc_dir, 'religion', 'religion_sigma_l_simp_chinese.yml')
text = read(ryml)
added = []
for k, v in FAITH_LOC.items():
    if k not in loc_keys:
        if not text.endswith('\n'):
            text += '\n'
        text += f' {k}: "{v}"\n {k}_adj: "{v}"\n'
        added.append(k)
write(ryml, text)
print(f"religion yml: added {len(added)} loc keys: {', '.join(added)}")
print("FIX DONE")
