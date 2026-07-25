"""
CK3 领地编辑器 - 公国liege修正工具
功能：显示哪些公国没有liege或liege错误，点击修正。
"""
import re
from pathlib import Path
from flask import Flask, jsonify, request, send_file, send_from_directory
from flask_cors import CORS

MOD_DIR = Path(__file__).resolve().parent.parent
TOOLS_DIR = Path(__file__).resolve().parent

app = Flask(__name__, static_folder=str(TOOLS_DIR))
CORS(app)


def load_landed_titles():
    """Parse landed_titles -> duchy_key -> {color, provinces:[pid]}"""
    content = (MOD_DIR / "common" / "landed_titles" / "00_landed_titles.txt").read_text(encoding="utf-8")
    duchies = {}
    current_duchy = None
    stack = []

    for line in content.split("\n"):
        m = re.match(r'^(\s*)([ekdcb]_\w+) = \{', line)
        if m:
            indent = len(m.group(1))
            key = m.group(2)
            prefix = key[0]
            while stack and stack[-1][0] >= indent:
                stack.pop()
            if prefix == 'd':
                current_duchy = key
                duchies[key] = {"color": [128, 128, 128], "provinces": []}
            elif prefix == 'b' and current_duchy:
                pm = re.search(r'province = (\d+)', line)
                if pm:
                    duchies[current_duchy]["provinces"].append(int(pm.group(1)))
            stack.append((indent, prefix, key))
            continue
        cm = re.match(r'^\s+color = \{ (\d+) (\d+) (\d+) \}', line)
        if cm and stack and stack[-1][2] in duchies:
            duchies[stack[-1][2]]["color"] = [int(cm.group(i)) for i in range(1, 4)]

    return duchies


def load_liege_assignments():
    """Parse zz_lore_kings.txt -> {title_key: {holder, liege}}"""
    f = MOD_DIR / "history" / "titles" / "zz_lore_kings.txt"
    if not f.exists():
        return {}
    content = f.read_text(encoding="utf-8-sig")
    assignments = {}
    current_title = None
    for line in content.split("\n"):
        m = re.match(r'^([ekd]_\w+) = \{', line)
        if m:
            current_title = m.group(1)
            if current_title not in assignments:
                assignments[current_title] = {}
            continue
        if current_title:
            hm = re.search(r'holder = (\d+)', line)
            if hm:
                assignments[current_title]["holder"] = int(hm.group(1))
            lm = re.search(r'liege = (\S+)', line)
            if lm:
                assignments[current_title]["liege"] = lm.group(1)
    return assignments


def load_localization():
    """Load title localization."""
    loc = {}
    f = MOD_DIR / "localization" / "simp_chinese" / "thumb_titles_l_simp_chinese.yml"
    if f.exists():
        content = f.read_text(encoding="utf-8-sig")
        for m in re.finditer(r'^\s*([\w.]+):\s*"?(.*?)"?\s*$', content, re.MULTILINE):
            key = m.group(1)
            if key != "l_simp_chinese":
                loc[key] = m.group(2)
    return loc


def save_liege(title_key, new_liege):
    """Update a single title's liege in zz_lore_kings.txt."""
    f = MOD_DIR / "history" / "titles" / "zz_lore_kings.txt"
    content = f.read_text(encoding="utf-8-sig")
    # Find the block for this title and replace/add liege line
    # Pattern: title_key = {\n\t2696.1.1 = {\n\t\tholder = NNN\n\t\tliege = XXX\n\t}
    pattern = rf'({re.escape(title_key)} = \{{\s*\n\s*2696\.1\.1 = \{{\s*\n\s*holder = \d+\s*\n\s*)liege = \S+'
    if re.search(pattern, content):
        content = re.sub(pattern, rf'\1liege = {new_liege}', content)
    else:
        # No liege line exists, add one after holder line
        pattern2 = rf'({re.escape(title_key)} = \{{\s*\n\s*2696\.1\.1 = \{{\s*\n\s*holder = \d+\s*\n)'
        if re.search(pattern2, content):
            content = re.sub(pattern2, rf'\1\t\tliege = {new_liege}\n', content)
    f.write_text(content, encoding="utf-8-sig")


def save_loc(key, value):
    """Update a single localization entry."""
    f = MOD_DIR / "localization" / "simp_chinese" / "thumb_titles_l_simp_chinese.yml"
    content = f.read_text(encoding="utf-8-sig")
    pattern = rf'^(\s*{re.escape(key)}:\s*").*?(")'
    if re.search(pattern, content, re.MULTILINE):
        content = re.sub(pattern, rf'\g<1>{value}\2', content, flags=re.MULTILINE)
    else:
        # Add new entry before end
        content = content.rstrip() + f'\n {key}: "{value}"\n'
    f.write_text(content, encoding="utf-8-sig")


# === Load at startup ===
print("Loading...")
DUCHIES = load_landed_titles()
LIEGE = load_liege_assignments()
LOC = load_localization()
print(f"  Duchies: {len(DUCHIES)}, Liege entries: {len(LIEGE)}, Loc: {len(LOC)}")

# Build province -> duchy
PROV_TO_DUCHY = {}
for dk, dd in DUCHIES.items():
    for pid in dd["provinces"]:
        PROV_TO_DUCHY[pid] = dk


@app.route("/")
def index():
    return send_from_directory(str(TOOLS_DIR), "index.html")


@app.route("/api/data")
def api_data():
    """Return all data needed by frontend in one call."""
    duchy_list = []
    for dk in sorted(DUCHIES.keys()):
        dd = DUCHIES[dk]
        la = LIEGE.get(dk, {})
        liege = la.get("liege", "")
        holder = la.get("holder")
        has_liege = bool(liege) and liege != "0"
        duchy_list.append({
            "key": dk,
            "loc_name": LOC.get(dk, ""),
            "liege": liege,
            "liege_name": LOC.get(liege, "") if liege else "",
            "holder": holder,
            "has_liege": has_liege,
            "province_count": len(dd["provinces"]),
        })
    return jsonify({
        "duchies": duchy_list,
        "prov_to_duchy": PROV_TO_DUCHY,
        "all_kingdoms": sorted(set(
            LOC.get(k, k) + "|" + k for k in LIEGE.keys() if k.startswith("k_")
        )),
    })


@app.route("/api/provinces.png")
def api_provinces_png():
    return send_file(str(MOD_DIR / "map_data" / "provinces.png"))


@app.route("/api/definition")
def api_definition():
    rgb_to_id = {}
    with open(MOD_DIR / "map_data" / "definition.csv", "r", encoding="latin-1") as f:
        for line in f:
            parts = line.strip().split(";")
            if len(parts) >= 4:
                rgb_to_id[f"{parts[1]},{parts[2]},{parts[3]}"] = int(parts[0])
    return jsonify(rgb_to_id)


@app.route("/api/save", methods=["POST"])
def api_save():
    data = request.json
    dk = data["duchy"]
    new_liege = data.get("liege", "")
    new_loc = data.get("loc_name")

    # Update liege
    if new_liege is not None:
        save_liege(dk, new_liege)
        LIEGE.setdefault(dk, {})["liege"] = new_liege

    # Update localization
    if new_loc is not None:
        save_loc(dk, new_loc)
        LOC[dk] = new_loc

    return jsonify({"status": "ok"})


if __name__ == "__main__":
    print(f"\n=== CK3 公国Liege修正工具 ===")
    print(f"打开: http://localhost:5000")
    app.run(host="127.0.0.1", port=5000, debug=False)
