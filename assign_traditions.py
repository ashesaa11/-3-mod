# -*- coding: utf-8 -*-
"""Insert race tradition into each culture's traditions block (first slot), cap at 6.
v2: recompute brace depth after each splice; handles multiple cultures per file."""
import os, re

ROOT = r"C:\Users\Lenovo\Documents\Paradox Interactive\Crusader Kings III\mod\thumbawar1.9_2"
CDIR = os.path.join(ROOT, 'common', 'culture', 'cultures')

MAP = {
    'empire': 'tradition_tw_empire',
    'bretonnia': 'tradition_tw_bretonnia',
    'kislev': 'tradition_tw_kislev_ice',
    'southern_realms': 'tradition_tw_southern_mercs',
    'cathay': 'tradition_tw_cathay_harmony',
    'dwarf': 'tradition_tw_grudge',
    'high_elves': 'tradition_tw_asuryan',
    'dark_elves': 'tradition_tw_khaine',
    'woodelves': 'tradition_tw_athel_loren',
    'tomb_kings': 'tradition_tw_nehekharan',
    'vampire': 'tradition_tw_vampire_undeath',
    'vampire_coast': 'tradition_tw_vampire_coast_guns',
    'orcs': 'tradition_tw_waaagh',
    'beastman': 'tradition_tw_beastherd',
    'nurgle': 'tradition_tw_nurgle_rot',
    'tzeentch': 'tradition_tw_tzeentch_schemes',
    'khorne': 'tradition_tw_khorne_blood',
    'slaanesh': 'tradition_tw_slaanesh_pleasure',
    'chaos_dwarf': 'tradition_tw_hashut',
    'chaos_daemon': 'tradition_tw_daemon',
    'ogre': 'tradition_tw_great_maw',
    'lizardmen': 'tradition_tw_old_ones',
    'norscan': 'tradition_tw_norscan_raids',
    'norscan_troll': 'tradition_tw_norscan_raids',
    'clan_pestilens': 'tradition_tw_pestilens',
    'clan_skryre': 'tradition_tw_skryre',
}
MAX_TRAD = 6

def read(p):
    with open(p, 'r', encoding='utf-8-sig', errors='replace') as f:
        return f.read()

def strip(line):
    return line.split('#')[0]

for fn in sorted(os.listdir(CDIR)):
    if not fn.endswith('.txt'):
        continue
    p = os.path.join(CDIR, fn)
    lines = read(p).splitlines()
    changed = []
    i = 0
    while i < len(lines):
        # prefix depth before line i
        depth = sum(strip(l).count('{') - strip(l).count('}') for l in lines[:i])
        code = strip(lines[i])
        if depth == 1:  # inside a culture block
            # which culture? find nearest top-level key above
            culture = None
            for k in range(i - 1, -1, -1):
                d2 = sum(strip(l).count('{') - strip(l).count('}') for l in lines[:k])
                m2 = re.match(r'^\s*([A-Za-z0-9_]+)\s*=\s*\{', strip(lines[k]))
                if m2 and d2 == 0:
                    culture = m2.group(1)
                    break
            if culture in MAP and re.match(r'^\s*traditions\s*=\s*\{', code):
                start = i
                d = code.count('{') - code.count('}')
                entries = []
                inline = code[code.index('{')+1:].replace('}', ' ').strip()
                entries += re.findall(r'tradition_[A-Za-z0-9_]+', inline)
                j = i + 1
                while d > 0 and j < len(lines):
                    c2 = strip(lines[j])
                    d += c2.count('{') - c2.count('}')
                    if d > 0:
                        entries += re.findall(r'tradition_[A-Za-z0-9_]+', c2)
                    j += 1
                end = j
                race = MAP[culture]
                entries = [e for e in entries if e != race]
                entries = [race] + entries
                entries = entries[:MAX_TRAD]
                new_block = ['\ttraditions = {'] + [f'\t\t{e}' for e in entries] + ['\t}']
                lines[start:end] = new_block
                changed.append(culture)
                i = start + len(new_block)
                continue
        i += 1
    if changed:
        with open(p, 'w', encoding='utf-8-sig', newline='\n') as f:
            f.write('\n'.join(lines) + '\n')
        print(f"{fn}: {', '.join(changed)}")
print("ASSIGN DONE")
