import os, re, sys

ROOT = r"C:\Users\Lenovo\Documents\Paradox Interactive\Crusader Kings III\mod\thumbawar1.9_2"

def read(path):
    with open(path, 'r', encoding='utf-8-sig', errors='replace') as f:
        return f.read()

def strip_comments_keep(text):
    out = []
    for line in text.splitlines():
        i = line.find('#')
        out.append(line[:i] if i >= 0 else line)
    return out

def top_blocks(lines):
    """yield (key, start_line_idx, end_line_idx, text) for depth-0 blocks"""
    depth = 0
    cur_key, start = None, 0
    for i, line in enumerate(lines):
        m = re.match(r'^\s*([A-Za-z0-9_]+)\s*=\s*\{', line)
        if m and depth == 0:
            cur_key, start = m.group(1), i
        depth += line.count('{') - line.count('}')
        if depth == 0 and cur_key is not None:
            yield cur_key, start, i, '\n'.join(lines[start:i+1])
            cur_key = None

# scan-only mode: report duplicate top-level keys per file under common/
MODE = sys.argv[1] if len(sys.argv) > 1 else 'scan'

if MODE == 'scan':
    for sub in ['common']:
        for dirpath, _, files in os.walk(os.path.join(ROOT, sub)):
            for fn in sorted(files):
                if not fn.endswith('.txt'): continue
                p = os.path.join(dirpath, fn)
                lines = strip_comments_keep(read(p))
                seen = {}
                for key, s, e, _ in top_blocks(lines):
                    seen.setdefault(key, []).append(s + 1)
                dups = {k: v for k, v in seen.items() if len(v) > 1}
                if dups:
                    rel = os.path.relpath(p, ROOT)
                    print(f"{rel}")
                    for k, v in sorted(dups.items()):
                        print(f"   {k} x{len(v)} (lines {','.join(map(str,v))})")
    print("SCAN DONE")

elif MODE == 'dedup':
    # within-file dedup: keep FIRST occurrence, remove later duplicate blocks.
    # pass A: top-level blocks (pillars). pass B: faith blocks inside faiths={} (religion_types).
    targets = [os.path.join(ROOT, 'common', 'religion', 'religion_types'),
               os.path.join(ROOT, 'common', 'culture', 'pillars')]
    for tdir in targets:
        for fn in sorted(os.listdir(tdir)):
            if not fn.endswith('.txt'): continue
            p = os.path.join(tdir, fn)
            raw_lines = read(p).splitlines()
            code_lines = strip_comments_keep(read(p))
            blocks = list(top_blocks(code_lines))
            seen = set()
            drop_ranges = []
            for key, s, e, _ in blocks:
                if key in seen:
                    drop_ranges.append((s, e, key))
                else:
                    seen.add(key)
            # pass B: faiths nested dedup
            depth = 0
            in_faiths = False
            faith_seen = set()
            cur_key, cur_start = None, 0
            for i, line in enumerate(code_lines):
                m = re.match(r'^\s*([A-Za-z0-9_]+)\s*=\s*\{', line)
                if m:
                    k = m.group(1)
                    if depth == 1 and k == 'faiths':
                        in_faiths = True
                    elif in_faiths and depth == 2:
                        cur_key, cur_start = k, i
                depth += line.count('{') - line.count('}')
                if in_faiths and cur_key is not None and depth == 2:
                    if cur_key in faith_seen:
                        drop_ranges.append((cur_start, i, cur_key))
                    else:
                        faith_seen.add(cur_key)
                    cur_key = None
                if in_faiths and depth < 2:
                    in_faiths = False
                    faith_seen = set()
            if not drop_ranges:
                continue
            drop_set = set()
            for s, e, k in drop_ranges:
                drop_set.update(range(s, e + 1))
            out = [l for i, l in enumerate(raw_lines) if i not in drop_set]
            with open(p, 'w', encoding='utf-8-sig', newline='\n') as f:
                f.write('\n'.join(out) + '\n')
            print(f"{fn}: removed {len(drop_ranges)} dup blocks: " +
                  ', '.join(f'{k}@{s+1}' for s, e, k in drop_ranges[:25]))
    print("DEDUP DONE")
