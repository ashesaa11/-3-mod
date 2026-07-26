# -*- coding: utf-8 -*-
"""Generate End Times lore rulers & heroes:
- new characters (3000001+) with culture/religion/race trait/personality/stats
- new dynasties (2300000+, ASCII names)
- zz_lore_kings.txt title history: k_/e_ holders + liege chains,
  capital d_/c_ transferred to the king
- heroes as unlanded courtiers (employer = liege)
- zh/en localization
"""
import os, re, io

ROOT = r"C:\Users\Lenovo\Documents\Paradox Interactive\Crusader Kings III\mod\thumbawar1.9_2"

def read(p):
    with io.open(p, 'r', encoding='utf-8-sig', errors='replace') as f:
        return f.read()

# ---------- parse landed_titles: k_ -> [d_], d_ -> [c_] ----------
order = {'e': 0, 'k': 1, 'd': 2, 'c': 3, 'b': 4}
k_duchies, d_counties = {}, {}
stack = []
for line in read(os.path.join(ROOT, 'common', 'landed_titles', '00_landed_titles.txt')).splitlines():
    code = line.split('#')[0]
    m = re.match(r'^\s*((?:[ekdc])_[A-Za-z0-9_]+)\s*=\s*\{', code)
    if m:
        key, tier = m.group(1), m.group(1)[0]
        while stack and order[stack[-1][0]] >= order[tier]:
            stack.pop()
        stack.append((tier, key))
        path = {t: k for t, k in stack}
        if tier == 'd':
            k_duchies.setdefault(path.get('k'), []).append(key)
        elif tier == 'c':
            d_counties.setdefault(path.get('d'), []).append(key)

# ---------- parse existing title holders ----------
title_holder = {}
tdir = os.path.join(ROOT, 'history', 'titles')
for fn in os.listdir(tdir):
    if not fn.endswith('.txt'):
        continue
    cur_title = None
    for line in read(os.path.join(tdir, fn)).splitlines():
        code = line.split('#')[0]
        mt = re.match(r'^\s*((?:[ekdcb])_[A-Za-z0-9_]+)\s*=\s*\{', code)
        if mt:
            cur_title = mt.group(1)
            continue
        mh = re.search(r'\bholder\s*=\s*(\d+)', code)
        if mh and cur_title:
            title_holder[cur_title] = int(mh.group(1))

# ---------- roster ----------
# (key, zh, en, titles, culture, religion, race_trait, persona, stats, birth, employer_key)
RACE = {
 'empire': 'creature_empirehuman', 'bretonnia': 'creature_bretonnia',
 'kislev': 'creature_kislev', 'cathay': 'creature_cathay',
 'high_elves': 'creature_high_elves', 'dark_elves': 'creature_dark_elves',
 'woodelves': 'creature_woodelves', 'dwarf': 'creature_dwarf',
 'orcs': 'creature_orcs', 'tomb_kings': 'creature_tomb_kings',
 'norscan': 'creature_norscan', 'norscan_troll': 'creature_norscan_troll',
 'ogre': 'creature_ogre', 'lizardmen': 'creature_lizardmen',
 'vampire': 'creature_vampire', 'chaos_daemon': 'creature_chaos_daemon',
 'chaos_dwarf': 'creature_chaos_dwarf', 'nurgle': 'creature_nurgle',
 'southern_realms': 'creature_southern_realms',
}

RULERS = [
 # key, zh, en, [(tier,key)...], culture, religion, [persona], (m,d,i,s,l,p), birth, dynasty
 ('karl_franz', '卡尔·弗兰茨', 'Karl Franz', [('e','e_the_empire'),('k','k_reikland')], 'empire', 'sigmar', ['brave','ambitious','just'], (12,11,6,8,7,9), 2650, 'Franz'),
 ('boris_todbringer', '鲍里斯·托德布林格', 'Boris Todbringer', [('k','k_middenland')], 'empire', 'ulric', ['brave','stubborn','wrathful'], (11,6,5,5,4,10), 2652, 'Todbringer'),
 ('helmut_feuerbach', '赫尔穆特·费尔巴赫', 'Helmut Feuerbach', [('k','k_talabecland')], 'empire', 'sigmar', ['brave','honest'], (8,8,5,7,6,7), 2655, 'Feuerbach'),
 ('emmanuelle_liebwitz', '埃曼努尔·冯·利布维茨', 'Emmanuelle von Liebwitz', [('k','k_wissenland')], 'empire', 'sigmar', ['gregarious','arbitrary'], (4,11,9,8,7,3), 2660, 'von Liebwitz'),
 ('theoderic_gausser', '西奥多里克·高瑟', 'Theoderic Gausser', [('k','k_western_marches')], 'empire', 'sigmar', ['wrathful','brave'], (9,5,4,4,3,8), 2658, 'Gausser'),
 ('mannfred_carstein', '曼弗雷德·冯·卡斯坦因', 'Mannfred von Carstein', [('k','k_sylvania')], 'vampire', 'wsoran', ['deceitful','ambitious','callous'], (11,9,12,7,10,11), 2050, 'von Carstein'),
 ('louen_leoncoeur', '劳恩·列奥康沃尔', 'Louen Leoncoeur', [('e','e_bretonnia'),('k','k_couronne')], 'bretonnia', 'lady_of_the_lake', ['brave','just','zealous'], (12,9,5,6,5,11), 2648, 'Leoncoeur'),
 ('huebald', '休巴尔德', 'Huebald', [('k','k_carcassonne')], 'bretonnia', 'lady_of_the_lake', ['brave','honest'], (8,7,4,6,4,8), 2656, 'Huebald'),
 ('orion', '奥莱恩', 'Orion', [('k','k_loren')], 'woodelves', 'athel_loren', ['wrathful','brave'], (14,3,4,2,3,14), 1000, 'Orion'),
 ('katarin', '卡塔琳', 'Katarin', [('e','e_kislev'),('k','k_northern_provinces')], 'kislev', 'ursun', ['calm','diligent','ambitious'], (8,10,9,9,10,7), 2665, 'Bokha'),
 ('pavel', '帕维尔', 'Pavel', [('k','k_southern_provinces')], 'kislev', 'ursun', ['brave','honest'], (7,7,5,7,5,6), 2660, 'Pavlov'),
 ('xen_yang', '玄阳', 'Xen Yang', [('e','e_cathay'),('k','k_yue')], 'cathay', 'cathayan_pantheon', ['calm','patient','diligent'], (12,12,10,12,12,10), 1500, 'Dragon'),
 ('miao_ying', '妙影', 'Miao Ying', [('k','k_westmark')], 'cathay', 'cathayan_pantheon', ['brave','diligent'], (10,9,7,9,8,9), 1800, 'Dragon'),
 ('zhao_ming', '赵明', 'Zhao Ming', [('k','k_western_protectorate')], 'cathay', 'cathayan_pantheon', ['gregarious','diligent'], (8,10,7,10,8,8), 1800, 'Dragon'),
 ('finubar', '芬努巴', 'Finubar', [('e','e_ulthuan'),('k','k_central_kingdom')], 'high_elves', 'asuryan', ['calm','cynical'], (7,10,9,8,9,7), 2100, 'Seafarer'),
 ('tyrion', '泰瑞昂', 'Tyrion', [('k','k_eastern_kingdom')], 'high_elves', 'asuryan', ['brave','arrogant'], (14,7,5,5,6,14), 2250, 'Aenarion'),
 ('alarielle', '艾拉瑞丽', 'Alarielle', [('k','k_beibuwangguo')], 'high_elves', 'asuryan', ['compassionate','diligent'], (5,11,8,9,12,4), 2200, 'Avelorn'),
 ('alith_anar', '阿里斯·安纳尔', 'Alith Anar', [('k','k_ship_graveyard')], 'high_elves', 'asuryan', ['deceitful','vengeful'], (11,6,11,4,5,11), 2300, 'Anar'),
 ('malekith', '马雷基斯', 'Malekith', [('e','e_naggaroth'),('k','k_wastelands')], 'dark_elves', 'khaine', ['ambitious','wrathful','deceitful'], (13,9,12,8,10,13), 1600, 'Aenarion'),
 ('morathi', '莫拉西', 'Morathi', [('k','k_realms_of_terror')], 'dark_elves', 'khaine', ['deceitful','lustful','ambitious'], (8,10,14,7,12,6), 1900, 'Aenarion'),
 ('hellebron', '赫列本', 'Hellebron', [('k','k_western_desert')], 'dark_elves', 'khaine', ['wrathful','zealous'], (11,5,7,4,6,11), 2100, 'Hellebron'),
 ('thorgrim', '索格瑞姆·怨仇者', 'Thorgrim Grudgebearer', [('e','e_worlds_edge_mts'),('k','k_nanbuheiseshanmai')], 'dwarf', 'ancestor_gods', ['just','stubborn','vengeful'], (11,8,6,9,7,10), 2400, 'Grudgebearer'),
 ('ungrim', '昂格瑞姆·铁拳', 'Ungrim Ironfist', [('k','k_north_gray_mts')], 'dwarf', 'ancestor_gods', ['brave','wrathful'], (13,4,3,4,3,13), 2450, 'Ironfist'),
 ('grimgor', '格里姆格·铁皮', 'Grimgor Ironhide', [('e','e_badlands'),('k','k_north_badlands')], 'orcs', 'gork_mork', ['wrathful','brave','impatient'], (15,2,3,2,2,15), 2650, 'Ironhide'),
 ('skarsnik', '斯卡斯尼克', 'Skarsnik', [('k','k_edict')], 'orcs', 'gork_mork', ['deceitful','sadistic'], (10,5,11,6,5,9), 2655, 'Skarsnik'),
 ('wurrzag', '乌尔扎格', 'Wurrzag', [('k','k_nordland')], 'orcs', 'gork_mork', ['zealous','eccentric'], (9,4,5,3,11,10), 2660, 'Wurrzag'),
 ('settra', '塞特拉', 'Settra', [('e','e_nehekhara'),('k','k_northern_realms')], 'tomb_kings', 'nehekhara', ['ambitious','arrogant','wrathful'], (13,9,8,9,8,12), 400, 'Settra'),
 ('khalida', '卡莉达', 'Khalida', [('k','k_southern_realms')], 'tomb_kings', 'nehekhara', ['brave','just'], (12,7,5,5,6,12), 400, 'Khalida'),
 ('wulfrik', '乌弗瑞克', 'Wulfrik the Wanderer', [('e','e_norsca'),('k','k_northern_kingdom')], 'norscan', 'dark_gods', ['wrathful','brave'], (13,4,5,3,3,13), 2655, 'Wulfrik'),
 ('throgg', '斯洛格', 'Throgg', [('k','k_troll_country')], 'norscan_troll', 'dark_gods', ['sadistic','gluttonous'], (12,3,2,2,3,14), 2400, 'Throgg'),
 ('greasus', '格雷瑟斯·金牙', 'Greasus Goldtooth', [('e','e_ogre_kingdoms'),('k','k_ogre_kingdoms')], 'ogre', 'great_maw', ['gluttonous','greedy','wrathful'], (12,6,5,7,3,13), 2650, 'Goldtooth'),
 ('nagash', '纳加什', 'Nagash', [('k','k_nagash_izar')], 'tomb_kings', 'nehekhara', ['callous','ambitious','deceitful'], (14,7,12,8,15,9), 300, 'Nagash'),
 ('archaon', '阿克恩', 'Archaon', [('e','e_chaos_wastes'),('k','k_central_wastes')], 'chaos_daemon', 'chaos_undivided', ['ambitious','wrathful','zealous'], (15,8,9,6,8,15), 2645, 'Archaon'),
 ('sigvald', '西格瓦尔德', 'Sigvald', [('k','k_western_wastes')], 'chaos_daemon', 'chaos_undivided', ['arrogant','lustful','sadistic'], (12,6,7,4,5,13), 2650, 'Sigvald'),
 ('valkia', '瓦尔基娅', 'Valkia', [('k','k_eastern_wastes')], 'chaos_daemon', 'chaos_undivided', ['wrathful','brave'], (13,3,4,2,3,14), 2000, 'Valkia'),
 ('zhatan', '泽坦', 'Zhatan the Black', [('e','e_gash_kadarak'),('k','k_northern_wastes')], 'chaos_dwarf', 'chaos_undivided', ['sadistic','diligent'], (11,6,8,10,7,10), 2500, 'Zhatan'),
 ('drazhoath', '德拉佐斯', 'Drazhoath the Ashen', [('k','k_south_chaos_kingdom')], 'chaos_dwarf', 'chaos_undivided', ['cynical','diligent'], (9,5,7,9,12,7), 2500, 'Drazhoath'),
 ('mazdamundi', '马兹达蒙迪', 'Mazdamundi', [('e','e_lustria'),('k','k_central_lush_kingdom')], 'lizardmen', 'old_ones', ['calm','diligent'], (12,6,5,8,14,8), 1000, 'Mazdamundi'),
 ('kroq_gar', '克罗克加', 'Kroq-Gar', [('k','k_south_forest_kingdom')], 'lizardmen', 'old_ones', ['brave','wrathful'], (14,4,3,4,4,14), 900, 'Kroq-Gar'),
 ('tehenhauin', '特恩哈温', 'Tehenhauin', [('k','k_northern_forests')], 'lizardmen', 'old_ones', ['zealous','diligent'], (9,6,6,6,11,8), 1000, 'Tehenhauin'),
 ('nakai', '纳凯', 'Nakai', [('k','k_lost_kingdom')], 'lizardmen', 'old_ones', ['brave','calm'], (13,3,2,2,3,14), 800, 'Nakai'),
]

HEROES = [
 ('balthasar_gelt', '拜尔沙泽·盖尔特', 'Balthasar Gelt', 'karl_franz', 'empire', 'sigmar', ['diligent','cynical'], (4,7,9,8,13,5), 2660, 'Gelt'),
 ('volkmar', '沃克玛', 'Volkmar', 'karl_franz', 'empire', 'sigmar', ['zealous','brave'], (9,8,5,5,11,9), 2650, 'Volkmar'),
 ('elspeth', '埃尔斯佩思·冯·德拉肯', 'Elspeth von Draken', 'karl_franz', 'empire', 'sigmar', ['callous','diligent'], (6,7,9,6,12,7), 2660, 'von Draken'),
 ('markus_wulfhart', '马库斯·沃法特', 'Markus Wulfhart', 'karl_franz', 'empire', 'sigmar', ['brave','honest'], (11,6,7,4,5,11), 2662, 'Wulfhart'),
 ('vlad_carstein', '弗拉德·冯·卡斯坦因', 'Vlad von Carstein', 'mannfred_carstein', 'vampire', 'wsoran', ['sadistic','arrogant','brave'], (13,8,9,6,7,13), 1800, 'von Carstein'),
 ('teclis', '泰格里斯', 'Teclis', 'finubar', 'high_elves', 'asuryan', ['diligent','calm'], (5,8,10,6,15,4), 2250, 'Aenarion'),
 ('ariel', '艾瑞尔', 'Ariel', 'orion', 'woodelves', 'athel_loren', ['calm','diligent'], (6,9,8,7,13,5), 1000, 'Ariel'),
 ('grombrindal', '格罗姆布林登', 'Grombrindal', 'thorgrim', 'dwarf', 'ancestor_gods', ['brave','just'], (14,6,4,5,5,14), 500, 'Grombrindal'),
 ('belegar', '贝勒加·铁锤', 'Belegar Ironhammer', 'thorgrim', 'dwarf', 'ancestor_gods', ['brave','vengeful'], (11,7,6,7,6,11), 2500, 'Ironhammer'),
 ('thorek', '索瑞克·铁眉', 'Thorek Ironbrow', 'thorgrim', 'dwarf', 'ancestor_gods', ['diligent','stubborn'], (8,5,4,8,11,6), 2500, 'Ironbrow'),
 ('arkhan', '阿克汉', 'Arkhan the Black', 'settra', 'tomb_kings', 'nehekhara', ['deceitful','diligent'], (11,6,9,7,13,10), 500, 'Arkhan'),
 ('khatep', '卡特普', 'Khatep', 'settra', 'tomb_kings', 'nehekhara', ['cynical','diligent'], (6,8,9,8,12,5), 500, 'Khatep'),
 ('skrag', '斯克拉格·屠杀者', 'Skrag the Slaughterer', 'greasus', 'ogre', 'great_maw', ['gluttonous','zealous'], (11,4,3,3,8,12), 2650, 'Skrag'),
 ('kholek', '柯烈克·食日者', 'Kholek Suneater', 'archaon', 'chaos_daemon', 'chaos_undivided', ['wrathful','sadistic'], (14,3,3,2,3,15), 1500, 'Kholek'),
 ('festus', '费斯图斯', 'Festus', 'archaon', 'nurgle', 'chaos_nurgle', ['callous','diligent'], (7,5,8,6,11,7), 2660, 'Festus'),
 ('glottkin', '格洛特金', 'The Glottkin', 'archaon', 'nurgle', 'chaos_nurgle', ['sadistic','zealous'], (12,5,6,5,8,12), 2640, 'Glottkin'),
 ('kroak', '克罗卡', 'Lord Kroak', 'mazdamundi', 'lizardmen', 'old_ones', ['calm','diligent'], (10,4,3,5,15,9), 200, 'Kroak'),
 ('gor_rok', '哥罗克', 'Gor-Rok', 'mazdamundi', 'lizardmen', 'old_ones', ['brave','stubborn'], (13,4,2,3,3,13), 900, 'Gor-Rok'),
 ('oxyotl', '奥克西欧特', 'Oxyotl', 'mazdamundi', 'lizardmen', 'old_ones', ['deceitful','diligent'], (11,4,9,3,7,11), 900, 'Oxyotl'),
]

CHAR_BASE = 3000000
DYN_BASE = 2300000
ids = {}
for i, r in enumerate(RULERS + HEROES):
    ids[r[0]] = CHAR_BASE + 1 + i

# empire of each king (top e_ liege) and whether independent
KING_EMPIRE = {
 'boris_todbringer': 'e_the_empire', 'helmut_feuerbach': 'e_the_empire',
 'emmanuelle_liebwitz': 'e_the_empire', 'theoderic_gausser': 'e_the_empire',
 'huebald': 'e_bretonnia', 'pavel': 'e_kislev',
 'miao_ying': 'e_cathay', 'zhao_ming': 'e_cathay',
 'tyrion': 'e_ulthuan', 'alarielle': 'e_ulthuan', 'alith_anar': 'e_ulthuan',
 'morathi': 'e_naggaroth', 'hellebron': 'e_naggaroth',
 'ungrim': 'e_worlds_edge_mts', 'skarsnik': 'e_badlands', 'wurrzag': 'e_badlands',
 'khalida': 'e_nehekhara', 'throgg': 'e_norsca',
 'drazhoath': 'e_gash_kadarak', 'kroq_gar': 'e_lustria',
 'tehenhauin': 'e_lustria', 'nakai': 'e_lustria',
 'sigvald': 'e_chaos_wastes', 'valkia': 'e_chaos_wastes',
}
# independent kings: mannfred(k_sylvania), orion(k_loren), nagash(k_nagash_izar)

# ---------- characters file ----------
def persona_traits(lst):
    return ''.join(f'\n\ttrait = {t}' for t in lst)

chars_out = ['# End Times lore characters (rulers + heroes), generated']
dyn_out = ['# lore dynasties']
for i, r in enumerate(RULERS + HEROES):
    key, zh, en, = r[0], r[1], r[2]
    is_ruler = i < len(RULERS)
    culture, religion, persona, stats, birth, dyn = r[4], r[5], r[6], r[7], r[8], r[9]
    employer = None if is_ruler else r[3]
    cid = ids[key]
    did = DYN_BASE + 1 + i
    dyn_out.append(f'{did} = {{\n\tname = "{dyn}"\n\tculture = {culture}\n}}')
    b = ['%d = {' % cid,
         f'\tname = {key}',
         f'\tdynasty = {did}',
         f'\treligion = {religion}',
         f'\tculture = {culture}',
         f'\tmartial = {stats[0]}',
         f'\tdiplomacy = {stats[1]}',
         f'\tintrigue = {stats[2]}',
         f'\tstewardship = {stats[3]}',
         f'\tlearning = {stats[4]}',
         f'\tprowess = {stats[5]}',
         f'\ttrait = {RACE[culture]}' + persona_traits(persona),
         f'\t{birth}.1.1 = {{',
         '\t\tbirth = yes',
         '\t}']
    if employer:
        b += ['\t2696.1.1 = {', f'\t\temployer = {ids[employer]}', '\t}']
    b.append('}')
    chars_out.append('\n'.join(b))

with io.open(os.path.join(ROOT, 'history', 'characters', 'zzz_lore_characters.txt'), 'w', encoding='utf-8-sig', newline='\n') as f:
    f.write('\n\n'.join(chars_out) + '\n')
with io.open(os.path.join(ROOT, 'common', 'dynasties', '02_lore_dynasties.txt'), 'w', encoding='utf-8-sig', newline='\n') as f:
    f.write('\n'.join(dyn_out) + '\n')

# ---------- title history ----------
lines = ['# End Times lore ruler title history (overrides generated holders via load order)']
for i, r in enumerate(RULERS):
    key, zh, en, titles = r[0], r[1], r[2], r[3]
    cid = ids[key]
    emp = KING_EMPIRE.get(key)
    e_keys = [k for t, k in titles if t == 'e']
    k_keys = [k for t, k in titles if t == 'k']
    for ek in e_keys:
        lines.append(f'{ek} = {{\n\t2696.1.1 = {{\n\t\tholder = {cid}\n\t}}\n}}')
    for kk in k_keys:
        duchies = k_duchies.get(kk, [])
        cap_d = duchies[0] if duchies else None
        cap_cs = d_counties.get(cap_d, []) if cap_d else []
        cap_c = cap_cs[0] if cap_cs else None
        liege = emp if emp else '0'
        lines.append(f'{kk} = {{\n\t2696.1.1 = {{\n\t\tholder = {cid}\n\t\tliege = {liege}\n\t}}\n}}')
        for d in duchies:
            if d == cap_d:
                lines.append(f'{d} = {{\n\t2696.1.1 = {{\n\t\tholder = {cid}\n\t\tliege = {kk}\n\t}}\n}}')
            else:
                orig = title_holder.get(d)
                holder_line = f'\n\t\tholder = {orig}' if orig else ''
                lines.append(f'{d} = {{\n\t2696.1.1 = {{{holder_line}\n\t\tliege = {kk}\n\t}}\n}}')
        if cap_c:
            lines.append(f'{cap_c} = {{\n\t2696.1.1 = {{\n\t\tholder = {cid}\n\t\tliege = {cap_d}\n\t}}\n}}')

with io.open(os.path.join(ROOT, 'history', 'titles', 'zz_lore_kings.txt'), 'w', encoding='utf-8-sig', newline='\n') as f:
    f.write('\n'.join(lines) + '\n')

# ---------- localization ----------
zh_path = os.path.join(ROOT, 'localization', 'simp_chinese', 'thumb_name_l_simp_chinese.yml')
en_path = os.path.join(ROOT, 'localization', 'english', 'tw_core_l_english.yml')
zh_add, en_add = [], []
existing = set()
for p in (zh_path, en_path):
    for line in read(p).splitlines():
        m = re.match(r'^\s+([A-Za-z0-9_]+)\s*:', line)
        if m:
            existing.add(m.group(1))
for r in RULERS + HEROES:
    key, zh, en = r[0], r[1], r[2]
    if key not in existing:
        zh_add.append(f'  {key}: "{zh}"')
        en_add.append(f' {key}: "{en}"')

for p, adds, ind in ((zh_path, zh_add, '  '), (en_path, en_add, ' ')):
    t = read(p)
    if not t.endswith('\n'):
        t += '\n'
    t += '\n' + ind + '# End Times lore characters\n' + '\n'.join(adds) + '\n'
    with io.open(p, 'w', encoding='utf-8-sig', newline='\n') as f:
        f.write(t)

print(f"characters: {len(RULERS)+len(HEROES)}, dynasties: {len(dyn_out)}")
print(f"k_ titles written: {sum(len([k for t,k in r[3] if t=='k']) for r in RULERS)}")
print(f"loc keys added: zh={len(zh_add)} en={len(en_add)}")
print("GEN DONE")
