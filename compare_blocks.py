import re

ROOT = r"C:\Users\Lenovo\Documents\Paradox Interactive\Crusader Kings III\mod\thumbawar1.9_2"

def read(path):
    with open(path, 'r', encoding='utf-8-sig', errors='replace') as f:
        return f.read()

def extract(path, key, faith_level=False):
    lines = read(path).splitlines()
    depth = 0
    start = None
    target_depth = 2 if faith_level else 0
    for i, line in enumerate(lines):
        m = re.match(r'^\s*([A-Za-z0-9_]+)\s*=\s*\{', line)
        if m and depth == target_depth and m.group(1) == key and start is None:
            start = i
        depth += line.count('{') - line.count('}')
        if start is not None and depth == target_depth:
            return '\n'.join(l.strip() for l in lines[start:i+1])
    return None

pairs = [
    ('language_empire', r'common\culture\pillars\00_language.txt', r'common\culture\pillars\00_thumb_language.txt', False),
    ('sigma', r'common\religion\religion_types\00_christianity.txt', r'common\religion\religion_types\00_oder.txt', True),
    ('uric', r'common\religion\religion_types\00_christianity.txt', r'common\religion\religion_types\00_oder.txt', True),
    ('wuersong', r'common\religion\religion_types\00_christianity.txt', r'common\religion\religion_types\00_oder.txt', True),
    ('hushenxiannv', r'common\religion\religion_types\00_christianity.txt', r'common\religion\religion_types\00_oder.txt', True),
    ('aisuoluolun', r'common\religion\religion_types\00_islam.txt', r'common\religion\religion_types\00_oder.txt', True),
]
import os
for key, f1, f2, fl in pairs:
    b1 = extract(os.path.join(ROOT, f1), key, fl)
    b2 = extract(os.path.join(ROOT, f2), key, fl)
    same = (b1 == b2) and b1 is not None
    print(f"{key}: identical={same} len1={len(b1) if b1 else 0} len2={len(b2) if b2 else 0}")
