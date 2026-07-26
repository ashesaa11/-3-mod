import re, os

ROOT = r"C:\Users\Lenovo\Documents\Paradox Interactive\Crusader Kings III\mod\thumbawar1.9_2"

def read(path):
    with open(path, 'r', encoding='utf-8-sig', errors='replace') as f:
        return f.read()

# (file, key, block_depth) - block_depth 2 = faith inside faiths={}, 0 = top level
REMOVALS = [
    (r'common\religion\religion_types\00_christianity.txt', 'sigma', 2),
    (r'common\religion\religion_types\00_christianity.txt', 'uric', 2),
    (r'common\religion\religion_types\00_christianity.txt', 'wuersong', 2),
    (r'common\religion\religion_types\00_christianity.txt', 'hushenxiannv', 2),
    (r'common\religion\religion_types\00_islam.txt', 'aisuoluolun', 2),
    (r'common\culture\pillars\00_language.txt', 'language_empire', 0),
]

for rel, key, target_depth in REMOVALS:
    p = os.path.join(ROOT, rel)
    lines = read(p).splitlines()
    depth = 0
    start = end = None
    for i, line in enumerate(lines):
        m = re.match(r'^\s*([A-Za-z0-9_]+)\s*=\s*\{', line)
        if m and depth == target_depth and m.group(1) == key and start is None:
            start = i
        depth += line.count('{') - line.count('}')
        if start is not None and end is None and depth == target_depth:
            end = i
    if start is None or end is None:
        print(f"NOT FOUND: {key} in {rel}")
        continue
    out = [l for i, l in enumerate(lines) if not (start <= i <= end)]
    with open(p, 'w', encoding='utf-8-sig', newline='\n') as f:
        f.write('\n'.join(out) + '\n')
    print(f"removed {key} lines {start+1}-{end+1} from {os.path.basename(rel)}")
print("REMOVE DONE")
