# -*- coding: utf-8 -*-
"""Generate English localization for TW core gameplay content
(cultures, faiths, pillars, traditions, MAA, traits, holy sites).
Also backfill simp_chinese holy site names."""
import os

ROOT = r"C:\Users\Lenovo\Documents\Paradox Interactive\Crusader Kings III\mod\thumbawar1.9_2"

CULTURES = {
 'empire': 'The Empire', 'bretonnia': 'Bretonnia', 'kislev': 'Kislev',
 'southern_realms': 'Southern Realms', 'cathay': 'Grand Cathay', 'dwarf': 'Dwarf',
 'high_elves': 'High Elves', 'dark_elves': 'Dark Elves', 'woodelves': 'Wood Elves',
 'tomb_kings': 'Tomb Kings', 'vampire': 'Vampire', 'vampire_coast': 'Vampire Coast',
 'orcs': 'Greenskin', 'beastman': 'Beastmen', 'nurgle': 'Nurgle', 'tzeentch': 'Tzeentch',
 'khorne': 'Khorne', 'slaanesh': 'Slaanesh', 'chaos_dwarf': 'Chaos Dwarf',
 'chaos_daemon': 'Chaos Daemon', 'ogre': 'Ogre', 'lizardmen': 'Lizardmen',
 'norscan': 'Norscan', 'norscan_troll': 'Norscan Troll',
 'clan_pestilens': 'Clan Pestilens', 'clan_skryre': 'Clan Skryre',
}

FAITHS = {
 'sigmar': 'Sigmarite Church', 'ulric': 'Ulric', 'ursun': 'Ursun',
 'lady_of_the_lake': 'Lady of the Lake', 'ancestor_gods': 'Ancestor Gods',
 'athel_loren': 'Athel Loren', 'southern_pantheon': 'Southern Pantheon',
 'dark_gods': 'Dark Gods', 'great_horned_rat': 'Great Horned Rat',
 'gork_mork': 'Gork and Mork', 'wsoran': "W'soran", 'chaos_undivided': 'Chaos Undivided',
 'chaos_daemon': 'Chaos Daemon', 'old_ones': 'Old Ones',
 'cathayan_pantheon': 'Cathayan Pantheon', 'nehekhara': 'Nehekhara',
 'khaine': 'Khaine', 'asuryan': 'Asuryan', 'chaos_nurgle': 'Nurgle',
 'chaos_tzeentch': 'Tzeentch', 'chaos_beastman': 'Chaos Beastmen',
 'order_religion': 'Order', 'chaos_religion': 'Chaos', 'dark_religion': 'Dark',
 'orc_religion': 'Greenskin Faith', 'norsca_religion': 'Norscan Faith',
}

PILLARS = {
 'heritage_human_name': 'Human', 'heritage_orcs_name': 'Orcish',
 'heritage_vampire_name': 'Vampiric', 'heritage_nurgle_name': 'Nurgle',
 'heritage_beastman_name': 'Beastmen', 'heritage_woodelves_name': 'Wood Elven',
 'heritage_tzeentch_name': 'Tzeentch', 'heritage_dwarf_name': 'Dwarfish',
 'heritage_skaven_name': 'Skaven', 'heritage_norscan_name': 'Norscan',
 'heritage_empire_name': 'Imperial', 'heritage_high_elves_name': 'High Elven',
 'heritage_dark_elves_name': 'Dark Elven', 'heritage_tomb_kings_name': 'Nehekharan',
 'heritage_vampire_coast_name': 'Vampire Coast', 'heritage_lizardmen_name': 'Lizardmen',
 'language_human_name': 'Human Tongue', 'language_empire_name': 'Reikspiel',
 'language_kislev_name': 'Kislevarin', 'language_southern_realms_name': 'Tilean',
 'language_bretonnia_name': 'Bretonnian', 'language_dwarf_name': 'Khazalid',
 'language_orcs_name': 'Orcish', 'language_vampire_name': 'Vampiric',
 'language_nurgle_name': 'Nurglish', 'language_beastman_name': 'Beast-Tongue',
 'language_woodelves_name': 'Fan-Eltharin', 'language_tzeentch_name': 'Tzeentchian',
 'language_skaven_name': 'Queekish', 'language_norscan_name': 'Norscan',
 'language_high_elves_name': 'Tar-Eltharin', 'language_dark_elves_name': 'Druhir',
 'language_tomb_kings_name': 'Nehekharan', 'language_vampire_coast_name': 'Vampire Coast Cant',
 'language_lizardmen_name': 'Saurian',
}

TRADITIONS = {
 'tradition_tw_empire': ('Imperial Muster', 'The standing armies and engineering colleges of the Empire. Unlocks the Steam Tank and Empire Swordsmen.'),
 'tradition_tw_bretonnia': ('Chivalric Code', 'The chivalric ideal of Bretonnia. Unlocks Grail Knights.'),
 'tradition_tw_waaagh': ('Waaagh!', 'The war-frenzy of the greenskin tribes. Unlocks Orc Boyz.'),
 'tradition_tw_grudge': ('Book of Grudges', 'Dwarfs never forget a debt of blood. Unlocks Dwarf Warriors.'),
 'tradition_tw_pestilens': ('Pestilent Blessing', 'The plague gifts of Clan Pestilens. Unlocks Plague Monks.'),
 'tradition_tw_skryre': ('Warptech', 'The warpstone weaponry of Clan Skryre. Unlocks Warpfire Throwers.'),
 'tradition_tw_nurgle_rot': ("Nurgle's Rot", 'The corrupting blessings of Grandfather Nurgle. Unlocks Plaguebearers.'),
 'tradition_tw_tzeentch_schemes': ('Schemes of Tzeentch', 'The ever-changing plots of the Changer of Ways. Unlocks Horrors.'),
 'tradition_tw_khorne_blood': ('Blood for the Blood God', 'Skulls for the Skull Throne. Unlocks Bloodletters.'),
 'tradition_tw_slaanesh_pleasure': ('Pleasures of Slaanesh', 'The exquisite excess of the Dark Prince. Unlocks Daemonettes.'),
 'tradition_tw_hashut': ('Cult of Hashut', 'The dark forges and slavery of the Chaos Dwarfs. Unlocks Chaos Dwarf Warriors.'),
 'tradition_tw_daemon': ('Daemonic Names', 'The summoning of daemonic hosts. Unlocks Daemonspawn.'),
 'tradition_tw_beastherd': ('Beastherd Ambush', 'The ambush tactics of the beastherds. Unlocks Gors.'),
 'tradition_tw_vampire_undeath': ('Undeath', 'Legions raised by necromancy. Unlocks Grave Guard.'),
 'tradition_tw_vampire_coast_guns': ('Black Sail Gunnery', 'Powder and curse of the vampire pirates. Unlocks Deck Gunners.'),
 'tradition_tw_nehekharan': ('Nehekharan Rites', 'The eternal rites of the Tomb Kings. Unlocks Tomb Guard.'),
 'tradition_tw_asuryan': ('Flame of Asuryan', 'The martial discipline of the Phoenix Court. Unlocks Elven Spearmen.'),
 'tradition_tw_khaine': ("Khaine's Sacrifice", 'Bloody sacrifice to the Lord of Murder. Unlocks Shades.'),
 'tradition_tw_athel_loren': ('Wardens of Athel Loren', 'The woodland skirmish tradition. Unlocks Glade Guard.'),
 'tradition_tw_old_ones': ('Teachings of the Old Ones', 'The Great Plan of the Old Ones. Unlocks Saurus Warriors.'),
 'tradition_tw_great_maw': ('Feast of the Great Maw', 'The endless hunger of the Great Maw. Unlocks Ogre Bulls.'),
 'tradition_tw_norscan_raids': ('Northern Raids', 'The raiding tradition of the Norscan tribes. Unlocks Norscan Marauders.'),
 'tradition_tw_cathay_harmony': ('Harmony of Yin and Yang', 'The harmonious way of Grand Cathay. Unlocks Jade Warriors.'),
 'tradition_tw_kislev_ice': ('Ice Forged', 'Tempered by the cruel winters of Kislev. Unlocks Kossars.'),
 'tradition_tw_southern_mercs': ('Mercenary Tradition', 'The mercenary companies of the Southern Realms. Unlocks Mercenary Pikemen.'),
}

MAA = {
 'tank': 'Steam Tank', 'swordsmen': 'Empire Swordsmen', 'grailknight': 'Grail Knights',
 'bloodknights': 'Blood Knights', 'chaoswarriors': 'Chaos Warriors',
 'nurglelords': 'Great Unclean Ones', 'norscan_warriors': 'Norscan Warriors',
 'graveguard': 'Grave Guard', 'blackorc': 'Black Orcs', 'ironbreakers': 'Ironbreakers',
 'skavenslaver': 'Skavenslaves', 'bigbeastman': 'Minotaurs', 'gesa': 'Armoured Kossars',
 'tw_orc_boyz': 'Orc Boyz', 'tw_dwarf_warriors': 'Dwarf Warriors',
 'tw_plague_monks': 'Plague Monks', 'tw_warpfire_throwers': 'Warpfire Throwers',
 'tw_plaguebearers': 'Plaguebearers', 'tw_horrors': 'Horrors of Tzeentch',
 'tw_bloodletters': 'Bloodletters', 'tw_daemonettes': 'Daemonettes',
 'tw_chaos_dwarf_warriors': 'Chaos Dwarf Warriors', 'tw_daemonspawn': 'Daemonspawn',
 'tw_gors': 'Gors', 'tw_deck_gunners': 'Deck Gunners', 'tw_tomb_guard': 'Tomb Guard',
 'tw_spearelves': 'Elven Spearmen', 'tw_shades': 'Shades', 'tw_glade_guard': 'Glade Guard',
 'tw_saurus': 'Saurus Warriors', 'tw_ogre_bulls': 'Ogre Bulls',
 'tw_jade_warriors': 'Jade Warriors', 'tw_kossars': 'Kossars',
 'tw_pikemen': 'Mercenary Pikemen',
}

TRAITS = {
 'trait_creature_empirehuman': 'Human', 'trait_creature_nurgle': 'Nurgle Chosen',
 'trait_creature_tzeentch': 'Tzeentch Chosen', 'trait_creature_vampire': 'Vampire',
 'trait_creature_woodelves': 'Wood Elf', 'trait_creature_beastman': 'Beastman',
 'trait_creature_orcs': 'Orc', 'trait_creature_skaven': 'Skaven',
 'trait_creature_dwarf': 'Dwarf', 'trait_creature_kislev': 'Kislevite',
 'trait_creature_norscan': 'Norscan', 'trait_creature_norscan_troll': 'Norscan Troll',
 'trait_creature_bretonnia': 'Bretonnian', 'trait_creature_southern_realms': 'Southern Realmsman',
 'trait_creature_cathay': 'Cathayan', 'trait_creature_high_elves': 'High Elf',
 'trait_creature_dark_elves': 'Dark Elf', 'trait_creature_tomb_kings': 'Tomb King',
 'trait_creature_vampire_coast': 'Vampire Coast', 'trait_creature_khorne': 'Khorne Chosen',
 'trait_creature_slaanesh': 'Slaanesh Chosen', 'trait_creature_chaos_dwarf': 'Chaos Dwarf',
 'trait_creature_chaos_daemon': 'Chaos Daemon', 'trait_creature_ogre': 'Ogre',
 'trait_creature_lizardmen': 'Lizardmen',
}

SITES_EN = {
 'sigmar_1': 'Altdorf', 'ulric_1': 'Middenheim', 'ursun_1': 'Kislev',
 'lady_of_the_lake_1': "The Lady's Lake", 'ancestor_gods_1': 'Karaz-a-Karak',
 'athel_loren_1': "King's Glade", 'dark_gods_1': 'The Chaos Wastes',
 'great_horned_rat_1': 'Skavenblight', 'gork_mork_1': 'Black Crag',
 'southern_pantheon_1': 'Tobaro', 'chaos_beastman_1': 'The Drakwald',
 'chaos_nurgle_1': 'The Garden of Nurgle', 'wsoran_1': 'Castle Drakenhof',
}
SITES_ZH = {
 'sigmar_1': '阿尔道夫', 'ulric_1': '米登海姆', 'ursun_1': '基斯里夫城',
 'lady_of_the_lake_1': '湖神之湖', 'ancestor_gods_1': '卡拉兹-卡拉克',
 'athel_loren_1': '王之林地', 'dark_gods_1': '混沌荒原',
 'great_horned_rat_1': '斯卡文魔都', 'gork_mork_1': '黑岩堡',
 'southern_pantheon_1': '托巴罗', 'chaos_beastman_1': '德拉克瓦尔德森林',
 'chaos_nurgle_1': '纳垢花园', 'wsoran_1': '德拉肯霍夫城堡',
}

def emit(f, key, value):
    f.write(f' {key}: "{value}"\n')

out_path = os.path.join(ROOT, 'localization', 'english', 'tw_core_l_english.yml')
with open(out_path, 'w', encoding='utf-8-sig', newline='\n') as f:
    f.write('l_english:\n')
    f.write(' # Cultures\n')
    for k, v in CULTURES.items():
        emit(f, k, v)
        emit(f, k + '_adj', v)
    f.write(' # Faiths & religion groups\n')
    for k, v in FAITHS.items():
        emit(f, k, v)
        emit(f, k + '_adj', v)
    f.write(' # Culture pillars\n')
    for k, v in PILLARS.items():
        emit(f, k, v)
    f.write(' # Traditions\n')
    for k, (name, desc) in TRADITIONS.items():
        emit(f, k, name)
        emit(f, k + '_desc', desc)
    f.write(' # Men-at-Arms\n')
    for k, v in MAA.items():
        emit(f, k, v)
        emit(f, k + '_flavor', v)
    f.write(' # Race traits\n')
    for k, v in TRAITS.items():
        emit(f, k, v)
        emit(f, k + '_desc', v)
    f.write(' # Holy sites\n')
    for k, v in SITES_EN.items():
        emit(f, k, v)
print("english loc written:", out_path)

# backfill simp_chinese holy site names
zh_path = os.path.join(ROOT, 'localization', 'simp_chinese', 'religion', 'religion_sigma_l_simp_chinese.yml')
with open(zh_path, 'r', encoding='utf-8-sig', errors='replace') as f:
    text = f.read()
existing = set()
for line in text.splitlines():
    s = line.strip()
    if ':' in s:
        existing.add(s.split(':', 1)[0].strip())
out = text if text.endswith('\n') else text + '\n'
out += '\n # 圣地\n'
n = 0
for k, v in SITES_ZH.items():
    if k not in existing:
        out += f' {k}: "{v}"\n'
        n += 1
with open(zh_path, 'w', encoding='utf-8-sig', newline='\n') as f:
    f.write(out)
print(f"simp_chinese holy sites added: {n}")
