# -*- coding: utf-8 -*-
"""TW pinyin key -> English Warhammer key bulk rename.
Rules:
- left boundary: preceding char must NOT be [a-z0-9_]
- right boundary: following char must NOT be [a-z0-9]  ('_' allowed -> catches _adj/_name/_1 suffixes)
- pairs applied longest-source-first
Usage: python rename_keys.py dry | apply
"""
import os, re, sys

ROOT = r"C:\Users\Lenovo\Documents\Paradox Interactive\Crusader Kings III\mod\thumbawar1.9_2"

PAIRS = [
    # ---- composite / long keys first ----
    ('heritage_xixueguihaiang', 'heritage_vampire_coast'),
    ('language_xixueguihaiang', 'language_vampire_coast'),
    ('heritage_gaodengjinglin', 'heritage_high_elves'),
    ('language_gaodengjinglin', 'language_high_elves'),
    ('heritage_heianjinglin',   'heritage_dark_elves'),
    ('language_heianjinglin',   'language_dark_elves'),
    ('chaos_hundunairen',       'chaos_undivided'),
    ('gumuwang_nihekala',       'nehekhara'),
    ('tradition_tw_empireman',  'tradition_tw_empire'),
    ('tradition_tw_batuoniya',  'tradition_tw_bretonnia'),
    ('nuosikar_religion',       'norsca_religion'),
    ('nanfangwangguo',          'southern_realms'),
    ('nanfangzhuguo',           'southern_pantheon'),
    ('airenxianzhu',            'ancestor_gods'),
    ('hushenxiannv',            'lady_of_the_lake'),
    ('aisuoluolun',             'athel_loren'),
    ('longdiyuehou',            'cathayan_pantheon'),
    ('nuosikahuman',            'norscan'),
    ('nuosikajumo',             'norscan_troll'),
    ('xixueguihaiang',          'vampire_coast'),
    ('gaodengjinglin',          'high_elves'),
    ('heianjinglin',            'dark_elves'),
    ('hundunairen',             'chaos_dwarf'),
    ('hundunemo',               'chaos_daemon'),
    ('heritage_bloodsucker',    'heritage_vampire'),
    ('language_bloodsucker',    'language_vampire'),
    ('heritage_airen',          'heritage_dwarf'),
    ('language_airen',          'language_dwarf'),
    ('heritage_shuren',         'heritage_skaven'),
    ('language_shuren',         'language_skaven'),
    ('heritage_nuosika',        'heritage_norscan'),
    ('language_nuosika',        'language_norscan'),
    ('heritage_gumuwang',       'heritage_tomb_kings'),
    ('language_gumuwang',       'language_tomb_kings'),
    ('heritage_xiyiren',        'heritage_lizardmen'),
    ('language_xiyiren',        'language_lizardmen'),
    ('language_batuoniya',      'language_bretonnia'),
    ('language_jisilifu',       'language_kislev'),
    ('language_nanfangwangguo', 'language_southern_realms'),
    # ---- faiths ----
    ('sigma',        'sigmar'),
    ('uric',         'ulric'),
    ('wuersong',     'ursun'),
    ('dajiaoshu',    'great_horned_rat'),
    ('gaomao',       'gork_mork'),
    ('washaneishi',  'wsoran'),
    ('chaos_emo',    'chaos_daemon'),
    ('gusheng',      'old_ones'),
    ('kaien',        'khaine'),
    ('asuyan',       'asuryan'),
    ('nuosika',      'dark_gods'),
    # ---- cultures ----
    ('empireman',    'empire'),
    ('batuoniya',    'bretonnia'),
    ('jisilifu',     'kislev'),
    ('zhendan',      'cathay'),
    ('airen',        'dwarf'),
    ('gumuwang',     'tomb_kings'),
    ('bloodsucker',  'vampire'),
    ('kongnue',      'khorne'),
    ('senie',        'slaanesh'),
    ('shirenmo',     'ogre'),
    ('xiyiren',      'lizardmen'),
    ('fuhuai',       'clan_pestilens'),
    ('shikuli',      'clan_skryre'),
    # ---- holy sites (explicit) ----
    ('airenxianzhu_1',   'ancestor_gods_1'),
    ('aisuoluolun_1',    'athel_loren_1'),
    ('gaomao_1',         'gork_mork_1'),
    ('hushenxiannv_1',   'lady_of_the_lake_1'),
    ('nanfangzhuguo_1',  'southern_pantheon_1'),
    ('nuosika_1',        'dark_gods_1'),
    ('sigma_1',          'sigmar_1'),
    ('uric_1',           'ulric_1'),
    ('wuersong_1',       'ursun_1'),
]

# vanilla leftover culture refs in common/dynasties (line-based, safe context)
DYNASTY_LEFTOVERS = ['anglo_saxon','franconian','french','irish','italian','norse',
                     'norwegian','polish','saxon','scottish','swedish']

def build_regex(old):
    return re.compile(r'(?<![a-z0-9_])' + re.escape(old) + r'(?![a-z0-9])')

PAIRS_SORTED = sorted(PAIRS, key=lambda p: -len(p[0]))
REGEXES = [(old, new, build_regex(old)) for old, new in PAIRS_SORTED]

def process_file(path, apply):
    with open(path, 'r', encoding='utf-8-sig', errors='replace') as f:
        text = f.read()
    counts = {}
    for old, new, rx in REGEXES:
        text, n = rx.subn(new, text)
        if n:
            counts[old] = n
    # dynasty leftover line-based fix
    if apply or True:
        lines = text.split('\n')
        n2 = 0
        for i, line in enumerate(lines):
            m = re.match(r'^(\s*culture\s*=\s*)(' + '|'.join(DYNASTY_LEFTOVERS) + r')\s*$', line)
            if m:
                lines[i] = m.group(1) + 'empire'
                n2 += 1
        if n2:
            text = '\n'.join(lines)
            counts['(dynasty leftover->empire)'] = n2
    if counts and apply:
        with open(path, 'w', encoding='utf-8-sig', newline='\n') as f:
            f.write(text)
    return counts

def main():
    apply = len(sys.argv) > 1 and sys.argv[1] == 'apply'
    total = {}
    files_changed = 0
    for dirpath, dirs, files in os.walk(ROOT):
        if '.git' in dirpath:
            continue
        for fn in sorted(files):
            if not (fn.endswith('.txt') or fn.endswith('.yml')):
                continue
            if fn.endswith('.info'):
                continue
            p = os.path.join(dirpath, fn)
            counts = process_file(p, apply)
            if counts:
                files_changed += 1
                rel = os.path.relpath(p, ROOT)
                print(f"{rel}: " + ', '.join(f'{k}x{v}' for k, v in sorted(counts.items())))
                for k, v in counts.items():
                    total[k] = total.get(k, 0) + v
    print('\n=== TOTALS ===')
    for k, v in sorted(total.items()):
        print(f"  {k}: {v}")
    print(f"files changed: {files_changed}")
    print('APPLIED' if apply else 'DRY RUN (no writes)')

main()
