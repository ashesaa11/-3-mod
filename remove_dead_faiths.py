import re, os

ROOT = r"C:\Users\Lenovo\Documents\Paradox Interactive\Crusader Kings III\mod\thumbawar1.9_2"
path = os.path.join(ROOT, r'common\religion\religion_types\00_chaos.txt')

DEAD = ['zhendanr','najialuosir','hundunhuangyuanr','nihekalar','nanmeidiguor',
        'zhongbushirenmowangguor','jiashikadelakekr','empirer','edier','aosuanr',
        'nuosikar','nanbuhundunhuangyuanr','heiseshanmaier','jisilifur',
        'leimandiguor','huishanr','xinshijiezhiminlingr']

with open(path, 'r', encoding='utf-8-sig', errors='replace') as f:
    lines = f.read().splitlines()

depth = 0
drop = set()
cur_key, cur_start = None, 0
removed = []
for i, line in enumerate(lines):
    code = line.split('#')[0]
    m = re.match(r'^\s*([A-Za-z0-9_]+)\s*=\s*\{', code)
    if m and depth == 2 and m.group(1) in DEAD:
        cur_key, cur_start = m.group(1), i
    depth += code.count('{') - code.count('}')
    if cur_key is not None and depth == 2:
        drop.update(range(cur_start, i + 1))
        removed.append(cur_key)
        cur_key = None

out = [l for i, l in enumerate(lines) if i not in drop]
with open(path, 'w', encoding='utf-8-sig', newline='\n') as f:
    f.write('\n'.join(out) + '\n')
print(f"removed {len(removed)}: {', '.join(removed)}")
