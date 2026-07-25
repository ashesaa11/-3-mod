"""
CK3 Territory Editor - Simplified Version
Only handles duchy-level liege assignments and Chinese localization.
Reads: landed_titles.txt, zz_lore_kings.txt, thumb_titles_l_simp_chinese.yml
Writes: zz_lore_kings.txt, thumb_titles_l_simp_chinese.yml
"""
import json
import re
from pathlib import Path
from flask import Flask, jsonify, request, send_file, send_from_directory
from flask_cors import CORS

MOD_DIR = Path(__file__).resolve().parent.parent
TOOLS_DIR = Path(__file__).resolve().parent

app = Flask(__name__, static_folder=str(TOOLS_DIR))
CORS(app)


def load_landed_titles():
    """Parse landed_titles -> duchy info with provinces and parent kingdom."""
    content = (MOD_DIR / "common" / "landed_titles" / "00_landed_titles.txt").read_text(encoding="utf-8")

    duchies = {}  # duchy_key -> {color, kingdom, empire, provinces: [pid,...]}
    kingdoms = {}  # kingdom_key -> {color, empire, duchies: [key,...]}
    empires = {}  # empire_key -> {color, kingdoms: [key,...]}

    stack = []  # (indent, type, key)
    current_empire = None
    current_kingdom = None
    current_duchy = None
    current_county_provs = []

    for line in content.split("\n"):
        m = re.match(r'^(\s*)([ekdcb]_\w+) = \{', line)
        if m:
            indent = len(m.group(1))
            key = m.group(2)
            prefix = key[0]

            while stack and stack[-1][0] >= indent:
                stack.pop()

            if prefix == 'e':
                current_empire = key
                current_kingdom = None
                current_duchy = None
                empires[key] = {"color": [128, 128, 128], "kingdoms": []}
            elif prefix == 'k':
                current_kingdom = key
                current_duchy = None
                kingdoms[key] = {"color": [128, 128, 128], "empire": current_empire, "duchies": []}
                if current_empire and current_empire in empires:
                    empires[current_empire]["kingdoms"].append(key)
            elif prefix == 'd':
                current_duchy = key
                current_county_provs = []
                duchies[key] = {"color": [128, 128, 128], "kingdom": current_kingdom, "empire": current_empire, "provinces": []}
                if current_kingdom and current_kingdom in kingdoms:
                    kingdoms[current_kingdom]["duchies"].append(key)
            elif prefix == 'c':
                current_county_provs = []
            elif prefix == 'b' and current_duchy:
                pm = re.search(r'province = (\d+)', line)
                if pm:
                    duchies[current_duchy]["provinces"].append(int(pm.group(1)))

            stack.append((indent, prefix, key))
            continue

        # Extract color
        cm = re.match(r'^\s+color = \{ (\d+) (\d+) (\d+) \}', line)
        if cm and stack:
            key = stack[-1][2]
            color = [int(cm.group(i)) for i in range(1, 4)]
            if key in duchies:
                duchies[key]["color"] = color
            elif key in kingdoms:
                kingdoms[key]["color"] = color
            elif key in empires:
                empires[key]["color"] = color

    return duchies, kingdoms, empires


def load_liege_assignments():
    """Parse zz_lore_kings.txt -> {duchy_key: {holder, liege}}"""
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
            lm = re.search(r'liege = (\w+)', line)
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
            val = m.group(2)
            if key != "l_simp_chinese":
                loc[key] = val
    return loc


def save_liege_assignments(assignments):
    """Rewrite zz_lore_kings.txt with updated liege values."""
    f = MOD_DIR / "history" / "titles" / "zz_lore_kings.txt"
    content = f.read_text(encoding="utf-8-sig")

    for title_key, data in assignments.items():
        if "liege" in data:
            # Replace liege line within this title's block
            pattern = rf'({re.escape(title_key)} = \{{\s*\n\s*2696\.1\.1 = \{{\s*\n(?:\s*holder = \d+\s*\n\s*)?)liege = \w+'
            replacement = rf'\1liege = {data["liege"]}'
            content = re.sub(pattern, replacement, content)

    f.write_text(content, encoding="utf-8-sig")


def save_localization(loc):
    """Rewrite thumb_titles_l_simp_chinese.yml."""
    f = MOD_DIR / "localization" / "simp_chinese" / "thumb_titles_l_simp_chinese.yml"
    lines = ["l_simp_chinese:"]
    for key, value in sorted(loc.items()):
        lines.append(f' {key}: "{value}"')
    f.write_text("\n".join(lines) + "\n", encoding="utf-8-sig")


# === Load data at startup ===
print("Loading mod data...")
DUCHIES, KINGDOMS, EMPIRES = load_landed_titles()
LIEGE = load_liege_assignments()
LOC = load_localization()
print(f"  Duchies: {len(DUCHIES)}, Kingdoms: {len(KINGDOMS)}, Empires: {len(EMPIRES)}")
print(f"  Liege assignments: {len(LIEGE)}, Localization entries: {len(LOC)}")

# Build province -> duchy mapping for frontend
PROV_TO_DUCHY = {}
for dkey, ddata in DUCHIES.items():
    for pid in ddata["provinces"]:
        PROV_TO_DUCHY[pid] = dkey


# === API ===
@app.route("/")
def index():
    return send_from_directory(str(TOOLS_DIR), "index.html")


@app.route("/api/duchies")
def api_duchies():
    """Return duchy data with current liege from zz_lore_kings."""
    result = {}
    for dkey, ddata in DUCHIES.items():
        liege_info = LIEGE.get(dkey, {})
        result[dkey] = {
            "color": ddata["color"],
            "kingdom": ddata["kingdom"],
            "empire": ddata["empire"],
            "province_count": len(ddata["provinces"]),
            "liege": liege_info.get("liege", ddata["kingdom"]),
            "holder": liege_info.get("holder"),
            "loc_name": LOC.get(dkey, ""),
        }
    return jsonify(result)


@app.route("/api/kingdoms")
def api_kingdoms():
    return jsonify({k: {**v, "loc_name": LOC.get(k, "")} for k, v in KINGDOMS.items()})


@app.route("/api/empires")
def api_empires():
    return jsonify({k: {**v, "loc_name": LOC.get(k, "")} for k, v in EMPIRES.items()})


@app.route("/api/prov_to_duchy")
def api_prov_to_duchy():
    return jsonify(PROV_TO_DUCHY)


@app.route("/api/provinces.png")
def api_provinces_png():
    return send_file(str(MOD_DIR / "map_data" / "provinces.png"))


@app.route("/api/definition")
def api_definition():
    """Return RGB->province_id mapping for frontend pixel lookup."""
    rgb_to_id = {}
    with open(MOD_DIR / "map_data" / "definition.csv", "r", encoding="latin-1") as f:
        for line in f:
            parts = line.strip().split(";")
            if len(parts) >= 4:
                pid = int(parts[0])
                r, g, b = int(parts[1]), int(parts[2]), int(parts[3])
                rgb_to_id[f"{r},{g},{b}"] = pid
    return jsonify(rgb_to_id)


@app.route("/api/save", methods=["POST"])
def api_save():
    """Save liege changes and localization changes."""
    data = request.json
    liege_changes = data.get("liege_changes", {})  # {duchy_key: new_liege_key}
    loc_changes = data.get("loc_changes", {})  # {key: new_value}

    # Update in-memory state
    for dkey, new_liege in liege_changes.items():
        if dkey in LIEGE:
            LIEGE[dkey]["liege"] = new_liege
        else:
            LIEGE[dkey] = {"liege": new_liege}
        # Also update duchy's kingdom reference for coloring
        if dkey in DUCHIES:
            DUCHIES[dkey]["kingdom"] = new_liege
            # Update empire too
            if new_liege in KINGDOMS:
                DUCHIES[dkey]["empire"] = KINGDOMS[new_liege]["empire"]

    for key, value in loc_changes.items():
        LOC[key] = value

    # Write to files
    save_liege_assignments(LIEGE)
    save_localization(LOC)

    return jsonify({"status": "ok", "liege_saved": len(liege_changes), "loc_saved": len(loc_changes)})


if __name__ == "__main__":
    print(f"\n=== CK3 领地编辑器 ===")
    print(f"打开浏览器访问: http://localhost:5000")
    print(f"Mod目录: {MOD_DIR}")
    app.run(host="127.0.0.1", port=5000, debug=False)
