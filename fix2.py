import os, re

ROOT = r"C:\Users\Lenovo\Documents\Paradox Interactive\Crusader Kings III\mod\thumbawar1.9_2"
path = os.path.join(ROOT, 'common', 'dynasties', '00_dynasties.txt')
with open(path, 'r', encoding='utf-8-sig', errors='replace') as f:
    lines = f.read().splitlines()
pat = re.compile(r'^\s*culture\s*=\s*"?(butr|turkish|persian)"?\s*(#.*)?$')
out = [l for l in lines if not pat.match(l)]
removed = len(lines) - len(out)
with open(path, 'w', encoding='utf-8-sig', newline='\n') as f:
    f.write('\n'.join(out) + '\n')
print(f"removed {removed} trailing-comment culture lines")

# bretonnia distribution check
def count(pat2, sub):
    n = 0
    rgx = re.compile(pat2)
    for dirpath, _, files in os.walk(os.path.join(ROOT, sub)):
        for fn in files:
            if not fn.endswith('.txt'): continue
            with open(os.path.join(dirpath, fn), 'r', encoding='utf-8-sig', errors='replace') as f:
                for line in f:
                    if rgx.search(line):
                        n += 1
    return n

print(f"bretonnia in history/characters: {count(r'culture\s*=\s*bretonnia\b', 'history/characters')}")
print(f"bretonnia in history/provinces: {count(r'culture\s*=\s*bretonnia\b', 'history/provinces')}")
print(f"empire in history/characters: {count(r'culture\s*=\s*empire\b', 'history/characters')}")
print(f"empire in history/provinces: {count(r'culture\s*=\s*empire\b', 'history/provinces')}")
