# -*- coding: utf-8 -*-
"""Cross-reference integrity checker: defined keys vs referenced keys
for replace_path-covered categories."""
import os, re, sys

ROOT = r"C:\Users\Lenovo\Documents\Paradox Interactive\Crusader Kings III\mod\thumbawar1.9_2"

def read(path):
    with open(path, 'r', encoding='utf-8-sig', errors='replace') as f:
        return f.read()

def code_lines(path):
    out = []
    for line in read(path).splitlines():
        i = line.find('#')
        out.append(line[:i] if i >= 0 else line)
    return out

def walk_txt(subdir):
    for dirpath, _, files in os.walk(os.path.join(ROOT, subdir)):
        for fn in sorted(files):
            if fn.endswith('.txt'):
                yield os.path.join(dirpath, fn)

def top_keys_in(subdir, prefix_filter=None):
    keys = set()
    for p in walk_txt(subdir):
        depth = 0
        for line in code_lines(p):
            m = re.match(r'^\s*([A-Za-z0-9_]+)\s*=\s*\{', line)
            if m and depth == 0:
                k = m.group(1)
                if prefix_filter is None or k.startswith(prefix_filter):
                    keys.add(k)
            depth += line.count('{') - line.count('}')
    return keys

def faith_keys_defined():
    keys = set()
    for p in walk_txt(r'common\religion\religion_types'):
        depth, in_f, fd = 0, False, -1
        for line in code_lines(p):
            m = re.match(r'^\s*([A-Za-z0-9_]+)\s*=\s*\{', line)
            if m:
                if m.group(1) == 'faiths' and depth == 1:
                    in_f, fd = True, 2
                elif in_f and depth == 2:
                    keys.add(m.group(1))
            depth += line.count('{') - line.count('}')
            if in_f and depth < 2:
                in_f = False
    return keys

def scan_refs(patterns):
    """patterns: list of (category, regex-with-1-group). Search all .txt in mod."""
    refs = {cat: {} for cat, _ in patterns}
    for sub in ['common', 'history', 'events']:
        for p in walk_txt(sub):
            for line in code_lines(p):
                for cat, rx in patterns:
                    for m in rx.finditer(line):
                        k = m.group(1)
                        refs[cat][k] = refs[cat].get(k, 0) + 1
    return refs

DEFINED = {
    'culture': top_keys_in(r'common\culture\cultures'),
    'faith': faith_keys_defined(),
    'tradition': top_keys_in(r'common\culture\traditions'),
    'name_list': top_keys_in(r'common\culture\name_lists'),
    'heritage': top_keys_in(r'common\culture\pillars', 'heritage_'),
    'language': top_keys_in(r'common\culture\pillars', 'language_'),
    'ethos': top_keys_in(r'common\culture\pillars', 'ethos_'),
    'martial_custom': top_keys_in(r'common\culture\pillars', 'martial_custom_'),
    'head_determination': top_keys_in(r'common\culture\pillars', 'head_determination_'),
    'holy_site': top_keys_in(r'common\religion\holy_site_types'),
    'doctrine': top_keys_in(r'common\religion\doctrine_types'),
    'religion_family': top_keys_in(r'common\religion\religion_family_types'),
}

PATTERNS = [
    ('culture',   re.compile(r'\bculture\s*=\s*([a-z][a-z0-9_]*)\b')),
    ('faith',     re.compile(r'\breligion\s*=\s*([a-z][a-z0-9_]*)\b')),
    ('tradition', re.compile(r'\b(tradition_[a-z0-9_]+)\b')),
    ('name_list', re.compile(r'\bname_list\s*=\s*(name_list_[a-z0-9_]+)\b')),
    ('heritage',  re.compile(r'\b(heritage_[a-z0-9_]+)\b')),
    ('language',  re.compile(r'\b(language_[a-z0-9_]+)\b')),
    ('ethos',     re.compile(r'\bethos\s*=\s*(ethos_[a-z0-9_]+)\b')),
    ('martial_custom', re.compile(r'\bmartial_custom\s*=\s*(martial_custom_[a-z0-9_]+)\b')),
    ('head_determination', re.compile(r'\bhead_determination\s*=\s*(head_determination_[a-z0-9_]+)\b')),
    ('holy_site', re.compile(r'\bholy_site\s*=\s*([a-z][a-z0-9_]*)\b')),
    ('doctrine',  re.compile(r'\bdoctrine\s*=\s*([a-z][a-z0-9_]*)\b')),
    ('religion_family', re.compile(r'\bfamily\s*=\s*(rf_[a-z0-9_]+)\b')),
]

refs = scan_refs(PATTERNS)
problems = 0
for cat, rx in PATTERNS:
    defined = DEFINED[cat]
    missing = {k: v for k, v in refs[cat].items() if k not in defined}
    if missing:
        problems += len(missing)
        print(f"--- {cat}: {len(missing)} undefined referenced keys")
        for k, v in sorted(missing.items(), key=lambda x: -x[1]):
            print(f"    {k} ({v}x)")
print(f"\nTOTAL undefined refs: {problems}")

# localization coverage for cultures & faiths (simp_chinese)
loc_keys = set()
for dirpath, _, files in os.walk(os.path.join(ROOT, 'localization', 'simp_chinese')):
    for fn in files:
        if fn.endswith('.yml'):
            for line in read(os.path.join(dirpath, fn)).splitlines():
                m = re.match(r'^\s+([A-Za-z0-9_.\'-]+)\s*:', line)
                if m:
                    loc_keys.add(m.group(1))
missing_loc_c = sorted(k for k in DEFINED['culture'] if k not in loc_keys)
missing_loc_f = sorted(k for k in DEFINED['faith'] if k not in loc_keys and not k.endswith('r'))
print(f"\ncultures missing simp_chinese loc ({len(missing_loc_c)}): {', '.join(missing_loc_c)}")
print(f"faiths missing simp_chinese loc ({len(missing_loc_f)}): {', '.join(missing_loc_f[:60])}")
print("REFCHECK DONE")
