"""
CK3 政治地图工具 - 基于 title history 的独立领主映射图
"""
import re
import os
from pathlib import Path
from flask import Flask, jsonify, send_file, send_from_directory
from flask_cors import CORS

MOD_DIR = Path(__file__).resolve().parent.parent
TOOLS_DIR = Path(__file__).resolve().parent

app = Flask(__name__, static_folder=str(TOOLS_DIR))
CORS(app)


def parse_landed_titles():
    """Parse landed_titles into hierarchy tree with colors and province lists."""
    content = (MOD_DIR / "common" / "landed_titles" / "00_landed_titles.txt").read_text(encoding="utf-8")

    titles = {}  # key -> {color, tier, parent, children, provinces}
    stack = []  # (indent, key)

    for line in content.split("\n"):
        m = re.match(r'^(\s*)([ehkdcb]_[\w]+)\s*=\s*\{', line)
        if m:
            indent = len(m.group(1))
            key = m.group(2)
            tier = key[0]
            while stack and stack[-1][0] >= indent:
                stack.pop()
            parent = stack[-1][1] if stack else None
            titles[key] = {"color": [128, 128, 128], "tier": tier, "parent": parent, "children": [], "provinces": []}
            if parent and parent in titles:
                titles[parent]["children"].append(key)
            stack.append((indent, key))

        pm = re.search(r'province\s*=\s*(\d+)', line)
        if pm and stack:
            pid = int(pm.group(1))
            current = stack[-1][1]
            if current in titles:
                titles[current]["provinces"].append(pid)

        cm = re.match(r'^\s+color\s*=\s*\{\s*(\d+)\s+(\d+)\s+(\d+)\s*\}', line)
        if cm and stack:
            current = stack[-1][1]
            if current in titles:
                titles[current]["color"] = [int(cm.group(i)) for i in range(1, 4)]

    # Propagate provinces up the hierarchy
    def collect_provinces(key):
        t = titles[key]
        if t["provinces"]:
            return t["provinces"]
        all_prov = []
        for child in t["children"]:
            all_prov.extend(collect_provinces(child))
        t["provinces"] = all_prov
        return all_prov

    for key in titles:
        if titles[key]["parent"] is None:
            collect_provinces(key)

    return titles


def parse_title_history():
    """Parse all title history files, merge with load order."""
    history = {}  # title_key -> {holder, liege}
    titles_dir = MOD_DIR / "history" / "titles"

    # Load TW_k_*.txt first (alphabetical), then zz_*.txt last
    files = sorted(titles_dir.glob("TW_k_*.txt"))
    files += sorted(titles_dir.glob("zz_*.txt"))

    for fpath in files:
        content = fpath.read_text(encoding="utf-8-sig", errors="ignore")
        current_title = None
        for line in content.split("\n"):
            m = re.match(r'^([ehkdcb]_[\w]+)\s*=\s*\{', line)
            if m:
                current_title = m.group(1)
                if current_title not in history:
                    history[current_title] = {}
                continue
            if current_title:
                hm = re.search(r'holder\s*=\s*(\d+)', line)
                if hm:
                    history[current_title]["holder"] = int(hm.group(1))
                lm = re.search(r'liege\s*=\s*(\S+)', line)
                if lm:
                    history[current_title]["liege"] = lm.group(1)

    return history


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


def build_political_data(titles, history, loc):
    """Build province->sovereign color mapping and ruler hierarchy."""

    # Build effective liege: combine history liege with landed_titles structure
    # For e/h/k tier: history liege is authoritative (0 = independent)
    # For d/c/b tier: if history liege is 0 or missing, use landed_titles parent
    effective_liege = {}
    for key, h in history.items():
        if not h.get("holder"):
            continue
        tier = titles.get(key, {}).get("tier", "?")
        hist_liege = h.get("liege", "0")
        if tier in ("e", "h", "k"):
            # Kingdom/empire: history liege is truth
            effective_liege[key] = hist_liege if hist_liege and hist_liege != "0" else None
        else:
            # Duchy/county/barony: use history liege if valid, else structural parent
            if hist_liege and hist_liege != "0" and hist_liege in history:
                effective_liege[key] = hist_liege
            else:
                effective_liege[key] = titles.get(key, {}).get("parent")

    # Find sovereign for each title (walk up effective liege chain)
    sovereign_cache = {}

    def find_sovereign(key):
        if key in sovereign_cache:
            return sovereign_cache[key]
        liege = effective_liege.get(key)
        if liege is None or liege not in history:
            sovereign_cache[key] = key
            return key
        result = find_sovereign(liege)
        sovereign_cache[key] = result
        return result

    for key in effective_liege:
        find_sovereign(key)

    # Build province -> color mapping at different levels
    prov_sovereign = {}
    prov_kingdom = {}
    prov_duchy = {}

    # Build province -> barony
    prov_to_barony = {}
    for key, t in titles.items():
        if t["tier"] == "b":
            for pid in t["provinces"]:
                prov_to_barony[pid] = key

    def get_chain(key):
        chain = [key]
        current = key
        while current and titles.get(current, {}).get("parent"):
            current = titles[current]["parent"]
            chain.append(current)
        return chain

    for pid, barony in prov_to_barony.items():
        chain = get_chain(barony)

        highest_sovereign = None
        highest_kingdom = None
        highest_duchy = None

        for title_key in chain:
            if title_key in history and history[title_key].get("holder"):
                tier = titles.get(title_key, {}).get("tier", "?")
                if tier in ("e", "h", "k"):
                    highest_kingdom = title_key
                    highest_duchy = title_key
                    highest_sovereign = find_sovereign(title_key)
                elif tier == "d":
                    highest_duchy = title_key
                    if highest_sovereign is None:
                        highest_sovereign = find_sovereign(title_key)

        if highest_sovereign:
            prov_sovereign[pid] = highest_sovereign
        if highest_kingdom:
            prov_kingdom[pid] = highest_kingdom
        if highest_duchy:
            prov_duchy[pid] = highest_duchy

    def make_color_map(prov_map):
        result = {}
        for pid, ruler_key in prov_map.items():
            color = titles.get(ruler_key, {}).get("color", [128, 128, 128])
            result[str(pid)] = color
        return result

    prov_color_sovereign = make_color_map(prov_sovereign)
    prov_color_kingdom = make_color_map(prov_kingdom)
    prov_color_duchy = make_color_map(prov_duchy)

    # Build ruler list (independent rulers = effective_liege is None)
    rulers = []
    for key in effective_liege:
        if effective_liege[key] is None:
            tier = titles.get(key, {}).get("tier", "?")
            color = titles.get(key, {}).get("color", [128, 128, 128])
            prov_count = len(titles.get(key, {}).get("provinces", []))
            vassals = [k for k, v in effective_liege.items() if v == key]
            rulers.append({
                "key": key,
                "name": loc.get(key, key),
                "color": color,
                "holder": history[key]["holder"],
                "tier": tier,
                "provinces": prov_count,
                "vassals": sorted(vassals),
            })

    rulers.sort(key=lambda r: ({"h": 0, "e": 1, "k": 2, "d": 3}.get(r["tier"], 9), r["name"]))

    # Build hierarchy tree for sidebar
    def build_tree(ruler_key, depth=0):
        if depth > 5:
            return None
        node = {
            "key": ruler_key,
            "name": loc.get(ruler_key, ruler_key),
            "color": titles.get(ruler_key, {}).get("color", [128, 128, 128]),
            "tier": titles.get(ruler_key, {}).get("tier", "?"),
            "children": [],
        }
        vassals = [k for k, v in effective_liege.items() if v == ruler_key]
        for v in sorted(vassals):
            child = build_tree(v, depth + 1)
            if child:
                node["children"].append(child)
        return node

    hierarchy = []
    for r in rulers:
        tree = build_tree(r["key"])
        if tree:
            hierarchy.append(tree)

    return {
        "prov_color": {
            "sovereign": prov_color_sovereign,
            "kingdom": prov_color_kingdom,
            "duchy": prov_color_duchy,
        },
        "rulers": rulers,
        "hierarchy": hierarchy,
    }


# === Load at startup ===
print("Loading landed_titles...")
TITLES = parse_landed_titles()
print(f"  Titles: {len(TITLES)}")

print("Loading title history...")
HISTORY = parse_title_history()
print(f"  History entries: {len(HISTORY)}")

print("Loading localization...")
LOC = load_localization()
print(f"  Loc entries: {len(LOC)}")

print("Building political data...")
POLITICAL = build_political_data(TITLES, HISTORY, LOC)
print(f"  Rulers: {len(POLITICAL['rulers'])}")
print(f"  Provinces colored (sovereign): {len(POLITICAL['prov_color']['sovereign'])}")


@app.route("/")
def index():
    return send_from_directory(str(TOOLS_DIR), "index.html")


@app.route("/api/political")
def api_political():
    return jsonify(POLITICAL)


@app.route("/api/provinces.png")
def api_provinces_png():
    return send_file(str(MOD_DIR / "map_data" / "provinces.png"))


@app.route("/api/definition")
def api_definition():
    rgb_to_id = {}
    with open(MOD_DIR / "map_data" / "definition.csv", "r", encoding="latin-1") as f:
        for line in f:
            parts = line.strip().split(";")
            if len(parts) >= 4 and parts[0].isdigit():
                rgb_to_id[f"{parts[1]},{parts[2]},{parts[3]}"] = int(parts[0])
    return jsonify(rgb_to_id)


if __name__ == "__main__":
    print(f"\n=== CK3 政治地图工具 ===")
    print(f"打开: http://localhost:5000")
    app.run(host="127.0.0.1", port=5000, debug=False)
