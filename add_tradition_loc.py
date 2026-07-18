# -*- coding: utf-8 -*-
import os

ROOT = r"C:\Users\Lenovo\Documents\Paradox Interactive\Crusader Kings III\mod\thumbawar1.9_2"
YML = os.path.join(ROOT, 'localization', 'simp_chinese', 'cultures', 'thumb_culture_l_simp_chinese.yml')

LOC = {
    'tradition_tw_empire': ('帝国军团', '帝国常备军与工程学院的传统，解锁蒸汽坦克与帝国剑士。'),
    'tradition_tw_bretonnia': ('骑士道', '巴托尼亚的骑士精神，解锁圣杯骑士。'),
    'tradition_tw_waaagh': ('Waaagh!', '绿皮部落集结的战争狂潮，解锁兽人小子。'),
    'tradition_tw_grudge': ('仇恨之书', '矮人铭记每一笔血债，解锁矮人勇士。'),
    'tradition_tw_pestilens': ('腐坏瘟疫', '腐坏氏族散播的疫病恩赐，解锁瘟疫僧。'),
    'tradition_tw_skryre': ('次元科技', '史库里氏族的次元石武器，解锁次元火焰喷射器。'),
    'tradition_tw_nurgle_rot': ('纳垢赐福', '慈父纳垢的腐败祝福，解锁瘟疫携带者。'),
    'tradition_tw_tzeentch_schemes': ('奸奇诡计', '万变之主的诡秘学识，解锁惧妖。'),
    'tradition_tw_khorne_blood': ('血祭血神', '颅献颅座，解锁放血魔。'),
    'tradition_tw_slaanesh_pleasure': ('色孽欢愉', '欢愉王子的极致诱惑，解锁女魔。'),
    'tradition_tw_hashut': ('哈苏特崇拜', '混沌矮人的黑暗锻造与奴役传统，解锁混沌矮人勇士。'),
    'tradition_tw_daemon': ('恶魔真名', '召唤混沌魔军，解锁恶魔子嗣。'),
    'tradition_tw_beastherd': ('兽群奔袭', '野兽人的兽群战术，解锁角兽。'),
    'tradition_tw_vampire_undeath': ('亡灵复苏', '死灵法术唤醒的军团，解锁荒坟守卫。'),
    'tradition_tw_vampire_coast_guns': ('黑帆火器', '吸血鬼海盗的火药与诅咒，解锁甲板枪手。'),
    'tradition_tw_nehekharan': ('尼赫喀拉仪典', '古墓诸王的永恒仪典，解锁古墓守卫。'),
    'tradition_tw_asuryan': ('阿苏焉圣火', '高等精灵的凤凰王庭武艺，解锁精灵矛兵。'),
    'tradition_tw_khaine': ('凯恩血祭', '黑暗精灵献给凯恩的血腥祭典，解锁阴影刺客。'),
    'tradition_tw_athel_loren': ('艾索洛伦巡林', '木精灵的林地游击传统，解锁林地守卫。'),
    'tradition_tw_old_ones': ('古圣遗训', '蜥蜴人守护的古圣大计划，解锁蜥人战士。'),
    'tradition_tw_great_maw': ('大胃神盛宴', '食人魔为大胃神献上的盛宴，解锁食人魔公牛。'),
    'tradition_tw_norscan_raids': ('北方劫掠', '诺斯卡部落的劫掠传统，解锁诺斯卡掠夺者。'),
    'tradition_tw_cathay_harmony': ('阴阳调和', '震旦天朝的和谐之道，解锁玉勇。'),
    'tradition_tw_kislev_ice': ('冰雪淬炼', '基斯里夫严酷寒冬的磨炼，解锁克萨勇士。'),
    'tradition_tw_southern_mercs': ('佣兵传统', '南方诸国的佣兵文化，解锁雇佣长枪兵。'),
}

with open(YML, 'r', encoding='utf-8-sig', errors='replace') as f:
    text = f.read()
existing = set()
for line in text.splitlines():
    s = line.strip()
    if ':' in s:
        existing.add(s.split(':', 1)[0].strip())

out = text if text.endswith('\n') else text + '\n'
out += '\n  ##############################战锤种族传统\n'
added = 0
for k, (name, desc) in LOC.items():
    if k not in existing:
        out += f'  {k}: "{name}"\n'
        added += 1
    if k + '_desc' not in existing:
        out += f'  {k}_desc: "{desc}"\n'
with open(YML, 'w', encoding='utf-8-sig', newline='\n') as f:
    f.write(out)
print(f"added {added} tradition names + descs")
