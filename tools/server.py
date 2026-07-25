"""
CK3 Territory Editor - Local Web Server
Serves the map editor UI and provides API for reading/writing mod files.
"""
import json
import re
import os
import sys
from pathlib import Path
from flask import Flask, jsonify, request, send_file, send_from_directory
from flask_cors import CORS

MOD_DIR = Path(__file__).resolve().parent.parent
TOOLS_DIR = Path(__file__).resolve().parent

app = Flask(__name__, static_folder=str(TOOLS_DIR))
CORS(app)

# === Data Loading ===

def load_definition():
    """Load definition.csv -> {province_id: (R,G,B)} and reverse {(R,G,B): province_id}"""
    prov_rgb = {}
    rgb_to_id = {}
    with open(MOD_DIR / "map_data" / "definition.csv", "r", encoding="latin-1") as f:
        for line in f:
            parts = line.strip().split(";")
            if len(parts) >= 4:
                pid = int(parts[0])
                r, g, b = int(parts[1]), int(parts[2]), int(parts[3])
                prov_rgb[pid] = [r, g, b]
                rgb_to_id[f"{r},{g},{b}"] = pid
    return prov_rgb, rgb_to_id

def load_landed_titles():
    """Parse landed_titles.txt into hierarchy structure."""
    content = (MOD_DIR / "common" / "landed_titles" / "00_landed_titles.txt").read_text(encoding="utf-8")
    
    hierarchy = {}  # province_id -> {empire, kingdom, duchy, county, barony}
    titles = {}  # title_key -> {type, color, parent, children, provinces}
    
    stack = []  # (indent, type, key)
    current = {"empire": None, "kingdom": None, "duchy": None, "county": None, "barony": None}
    
    for line in content.split("\n"):
        m = re.match(r'^(\s*)([ekdcb]_\w+) = \{', line)
        if m:
            indent = len(m.group(1))
            key = m.group(2)
            prefix = key[0]
            
            while stack and stack[-1][0] >= indent:
                stack.pop()
            
            if prefix == 'e':
                current = {"empire": key, "kingdom": None, "duchy": None, "county": None, "barony": None}
            elif prefix == 'k':
                current = {**current, "kingdom": key, "duchy": None, "county": None, "barony": None}
            elif prefix == 'd':
                current = {**current, "duchy": key, "county": None, "barony": None}
            elif prefix == 'c':
                current = {**current, "county": key, "barony": None}
            elif prefix == 'b':
                current = {**current, "barony": key}
            
            # Extract color
            color_m = re.search(r'color = \{ (\d+) (\d+) (\d+) \}', line)
            color = [int(color_m.group(i)) for i in range(1, 4)] if color_m else [128, 128, 128]
            
            parent = stack[-1][2] if stack else None
            titles[key] = {"type": prefix, "color": color, "parent": parent, "children": [], "provinces": []}
            if parent and parent in titles:
                titles[parent]["children"].append(key)
            
            stack.append((indent, prefix, key))
            continue
        
        # Check for color on next line pattern
        cm = re.match(r'^\s+color = \{ (\d+) (\d+) (\d+) \}', line)
        if cm and stack:
            key = stack[-1][2]
            if key in titles:
                titles[key]["color"] = [int(cm.group(i)) for i in range(1, 4)]
        
        # Check for province assignment
        pm = re.search(r'province = (\d+)', line)
        if pm and current["barony"]:
            pid = int(pm.group(1))
            hierarchy[pid] = dict(current)
            if current["county"] and current["county"] in titles:
                titles[current["county"]]["provinces"].append(pid)
    
    return hierarchy, titles

def load_localization():
    """Load title localization from thumb_titles_l_simp_chinese.yml"""
    loc = {}
    f = MOD_DIR / "localization" / "simp_chinese" / "thumb_titles_l_simp_chinese.yml"
    if f.exists():
        content = f.read_text(encoding="utf-8-sig")
        for m in re.finditer(r'^([\w.]+):\s*"?([^"]*)"?', content, re.MULTILINE):
            loc[m.group(1)] = m.group(2)
    return loc

def load_province_history():
    """Load province -> (culture, religion, holding) from history/provinces/"""
    hist = {}
    for f in (MOD_DIR / "history" / "provinces").glob("*.txt"):
        content = f.read_text(encoding="utf-8-sig", errors="replace")
        pid = None; cult = None; rel = None; hold = None
        for line in content.split("\n"):
            m = re.match(r'^(\d+) = \{', line)
            if m:
                if pid and cult:
                    hist[pid] = {"culture": cult, "religion": rel, "holding": hold}
                pid = int(m.group(1)); cult = None; rel = None; hold = None
            cm = re.search(r'culture = (\w+)', line)
            if cm: cult = cm.group(1)
            rm = re.search(r'religion = (\w+)', line)
            if rm: rel = rm.group(1)
            hm = re.search(r'holding = (\w+)', line)
            if hm: hold = hm.group(1)
        if pid and cult:
            hist[pid] = {"culture": cult, "religion": rel, "holding": hold}
    return hist

# === Global State ===
print("Loading mod data...")
PROV_RGB, RGB_TO_ID = load_definition()
HIERARCHY, TITLES = load_landed_titles()
LOCALIZATION = load_localization()
PROVINCE_HISTORY = load_province_history()
print(f"  Provinces: {len(PROV_RGB)}, Titles: {len(TITLES)}, Localized: {len(LOCALIZATION)}")

# === API Routes ===

@app.route("/")
def index():
    return send_from_directory(str(TOOLS_DIR), "index.html")

@app.route("/api/definition")
def api_definition():
    """Return RGB->ID mapping for frontend"""
    return jsonify(RGB_TO_ID)

@app.route("/api/hierarchy")
def api_hierarchy():
    """Return province -> title hierarchy"""
    return jsonify(HIERARCHY)

@app.route("/api/titles")
def api_titles():
    """Return title tree structure"""
    return jsonify(TITLES)

@app.route("/api/localization")
def api_localization():
    """Return title localization"""
    return jsonify(LOCALIZATION)

@app.route("/api/provinces.png")
def api_provinces_png():
    """Serve provinces.png"""
    return send_file(str(MOD_DIR / "map_data" / "provinces.png"))

@app.route("/api/province_history")
def api_province_history():
    """Return province history data"""
    return jsonify(PROVINCE_HISTORY)

@app.route("/api/save_localization", methods=["POST"])
def api_save_localization():
    """Save updated localization entries"""
    global LOCALIZATION
    updates = request.json  # {key: new_value, ...}
    LOCALIZATION.update(updates)
    
    # Rewrite the file
    f = MOD_DIR / "localization" / "simp_chinese" / "thumb_titles_l_simp_chinese.yml"
    lines = ["l_simp_chinese:"]
    for key, value in sorted(LOCALIZATION.items()):
        lines.append(f' {key}: "{value}"')
    f.write_text("\n".join(lines) + "\n", encoding="utf-8-sig")
    
    return jsonify({"status": "ok", "updated": len(updates)})

@app.route("/api/save_hierarchy", methods=["POST"])
def api_save_hierarchy():
    """Save updated province->title assignments by rewriting landed_titles and province history"""
    changes = request.json  # {province_id: {empire, kingdom, duchy, county}, ...}
    
    # For now, just update in-memory state
    # Full file rewrite is complex - we'll update province history files
    # and note that landed_titles needs manual barony moves
    
    for pid_str, new_assignment in changes.items():
        pid = int(pid_str)
        HIERARCHY[pid] = new_assignment
        
        # Update province history
        if pid in PROVINCE_HISTORY:
            # Determine culture/religion from new empire/kingdom
            culture_map = {
                "e_the_empire": ("empire", "sigmar"),
                "e_bretonnia": ("bretonnia", "lady_of_the_lake"),
                "e_kislev": ("kislev", "ursun"),
                "e_southern_realms": ("southern_realms", "southern_pantheon"),
                "e_norsca": ("norscan", "dark_gods"),
                "e_chaos_wastes": ("chaos_daemon", "chaos_undivided"),
                "e_badlands": ("orcs", "gork_mork"),
                "e_nehekhara": ("tomb_kings", "nehekhara"),
                "e_ogre_kingdoms": ("ogre", "great_maw"),
                "e_cathay": ("cathay", "cathayan_pantheon"),
                "e_naggaroth": ("dark_elves", "khaine"),
                "e_lustria": ("lizardmen", "old_ones"),
                "e_ulthuan": ("high_elves", "asuryan"),
                "e_worlds_edge_mts": ("dwarf", "ancestor_gods"),
                "e_gray_mountains": ("dwarf", "ancestor_gods"),
                "e_gash_kadarak": ("chaos_dwarf", "chaos_undivided"),
                "e_south_chaos_wastes": ("chaos_daemon", "chaos_undivided"),
                "e_new_world_colonies": ("high_elves", "asuryan"),
            }
            empire = new_assignment.get("empire")
            if empire in culture_map:
                cult, rel = culture_map[empire]
                PROVINCE_HISTORY[pid]["culture"] = cult
                PROVINCE_HISTORY[pid]["religion"] = rel
    
    # Rewrite province history files
    # Group by current file assignment (we'll rewrite all files)
    # For simplicity, write a single consolidated file per kingdom
    hist_dir = MOD_DIR / "history" / "provinces"
    
    # Group provinces by their kingdom
    by_kingdom = {}
    for pid, h in PROVINCE_HISTORY.items():
        kingdom = HIERARCHY.get(pid, {}).get("kingdom", "unknown")
        by_kingdom.setdefault(kingdom, []).append(pid)
    
    for kingdom, pids in by_kingdom.items():
        fname = f"GEN_{kingdom}.txt" if not kingdom.startswith("k_") else f"GEN_{kingdom}.txt"
        # Check if there's already a TW_ file for this kingdom
        existing = list(hist_dir.glob(f"TW_*{kingdom.replace('k_', '')}*.txt"))
        if existing:
            fname = existing[0].name
        elif list(hist_dir.glob(f"GEN_{kingdom}.txt")):
            fname = f"GEN_{kingdom}.txt"
        
        fpath = hist_dir / fname
        lines = [f"### {kingdom}", ""]
        for pid in sorted(pids):
            h = PROVINCE_HISTORY[pid]
            lines.append(f"{pid} = {{")
            lines.append(f"\tculture = {h.get('culture', 'empire')}")
            lines.append(f"\treligion = {h.get('religion', 'sigmar')}")
            lines.append(f"\tholding = {h.get('holding', 'castle_holding')}")
            lines.append(f"}}")
            lines.append("")
        fpath.write_text("\n".join(lines), encoding="utf-8")
    
    return jsonify({"status": "ok", "changed": len(changes)})

if __name__ == "__main__":
    print(f"\nStarting Territory Editor at http://localhost:5000")
    print(f"Mod directory: {MOD_DIR}")
    app.run(host="127.0.0.1", port=5000, debug=False)
