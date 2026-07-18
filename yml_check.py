import os, re, sys

ROOT = r"C:\Users\Lenovo\Documents\Paradox Interactive\Crusader Kings III\mod\thumbawar1.9_2\localization"

HEADER_RE = re.compile(r'^\s*l_(simp_chinese|english|french|german|spanish|russian|korean)\s*:')
KEY_RE = re.compile(r'^\s+([A-Za-z0-9_.\'\-]+)\s*:')

for dirpath, _, files in os.walk(ROOT):
    for fn in sorted(files):
        if not fn.endswith('.yml'):
            continue
        path = os.path.join(dirpath, fn)
        with open(path, 'rb') as f:
            raw = f.read()
        rel = os.path.relpath(path, ROOT)
        has_bom = raw.startswith(b'\xef\xbb\xbf')
        text = raw.decode('utf-8-sig', errors='replace')
        lines = text.splitlines()
        issues = []
        if not has_bom:
            issues.append('NO_BOM')
        # first non-empty line must be header at col 0
        first = next((l for l in lines if l.strip()), '')
        if not HEADER_RE.match(first) or first != first.lstrip():
            issues.append(f'BAD_FIRST_HEADER: {first!r}')
        # mid-file headers
        seen_keys = {}
        dup_keys = []
        bad_chars = []
        for i, line in enumerate(lines[1:], start=2):
            if HEADER_RE.match(line):
                issues.append(f'MID_HEADER line {i}: {line!r}')
            m = KEY_RE.match(line)
            if m:
                k = m.group(1)
                if k in seen_keys:
                    dup_keys.append(f'{k} (lines {seen_keys[k]},{i})')
                else:
                    seen_keys[k] = i
            for ch in line:
                o = ord(ch)
                if o < 32 and ch not in '\t':
                    bad_chars.append(f'line {i} char U+{o:04X}')
        if dup_keys:
            issues.append(f'DUP_KEYS[{len(dup_keys)}]: ' + '; '.join(dup_keys[:10]))
        if bad_chars:
            issues.append(f'BAD_CHARS: ' + '; '.join(bad_chars[:5]))
        if issues:
            print(f'--- {rel}')
            for it in issues:
                print(f'    {it}')
print('SCAN DONE')
