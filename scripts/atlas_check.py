"""Checks for the anatomy atlas (data/atlas/). Called by scripts/validate.py.

Errors: broken structure, duplicate or badly formed ids, unknown groups or
sources, missing images, marker ids that don't exist, markers off the plate,
region outlines that aren't plain M/L/Z paths or lack a marker,
and skeleton totals that don't add up (206 bones: 80 axial, 126 appendicular,
and each group's own count).
"""
import json
import re

ITEM_PREFIX = {"bones": "bone", "muscles": "mus", "nerves": "nrv"}
REQUIRED = {
    "bones": ("id", "name", "count", "group", "location"),
    "muscles": ("id", "name", "group", "origin", "insertion", "action", "innervation"),
    "nerves": ("id", "name", "group"),
}


def check(root, data, source_ids, check_sources, err, warn):
    atlas = data / "atlas"
    if not (atlas / "index.json").exists():
        return "atlas: none"

    def load(p):
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as e:
            err(f"{p.relative_to(root)}: {e}")
            return None

    index = load(atlas / "index.json") or {"systems": []}
    ids, counts = {}, {}
    for s in index["systems"]:
        sid = s.get("id")
        d = load(atlas / s.get("file", ""))
        if d is None:
            continue
        rel = f"atlas/{s.get('file')}"
        groups = {g.get("id"): g for g in d.get("groups", [])}
        live = 0
        for i, x in enumerate(d.get("items", [])):
            xid = x.get("id", f"#{i}")
            where = f"{rel} {xid}"
            for k in REQUIRED.get(sid, ("id", "name")):
                if x.get(k) in (None, "", []):
                    err(f"{where}: missing '{k}'")
            if not re.fullmatch(rf"{ITEM_PREFIX.get(sid, sid)}-[a-z0-9-]+", str(xid)):
                err(f"{where}: id should look like {ITEM_PREFIX.get(sid, sid)}-name")
            if xid in ids:
                err(f"{where}: duplicate id")
            ids[xid] = x
            if x.get("group") not in groups:
                err(f"{where}: unknown group '{x.get('group')}'")
            check_sources(where, x, source_ids)
            if x.get("status") != "retired":
                live += 1
        counts[sid] = live
        if sid == "bones":
            items = [x for x in d.get("items", []) if x.get("status") != "retired"]
            total = sum(x.get("count", 0) for x in items)
            if total != 206:
                err(f"{rel}: bone counts total {total}, expected 206")
            for div, want in (("axial", 80), ("appendicular", 126)):
                got = sum(x.get("count", 0) for x in items if groups.get(x.get("group"), {}).get("division") == div)
                if got != want:
                    err(f"{rel}: {div} bones total {got}, expected {want}")
            for gid, g in groups.items():
                got = sum(x.get("count", 0) for x in items if x.get("group") == gid)
                if got != g.get("count"):
                    err(f"{rel}: group {gid} bones total {got}, group says {g.get('count')}")
            # the Filter matches an item's own 'division', so it must agree with its group's
            for x in items:
                gd = groups.get(x.get("group"), {}).get("division")
                if x.get("division") != gd:
                    err(f"{rel} {x.get('id')}: division '{x.get('division')}' but group {x.get('group')} is '{gd}'")
        # Filter options (assets/js/atlas.js inGrp): an item matches an id by group, division, type or tags.
        # Every collection must match something, and must not reuse a group id (the two would merge).
        live_items = [x for x in d.get("items", []) if x.get("status") != "retired"]
        fids = [f.get("id") for f in d.get("filters", [])]
        for fid in fids:
            if fid in groups:
                err(f"{rel}: filter '{fid}' has the same id as a group")
            if not any(fid in (x.get("group"), x.get("division"), x.get("type")) or fid in (x.get("tags") or []) for x in live_items):
                err(f"{rel}: filter '{fid}' matches no item")
        if sid == "nerves":
            # the Sensory / Motor / Mixed and CNS / PNS / autonomic filters use tags; keep them in step with 'kind' and 'division'
            kinds = {"Sensory": "sensory", "Motor": "motor", "Mixed (sensory and motor)": "mixed"}
            for x in live_items:
                t = set(x.get("tags") or [])
                want = kinds.get(x.get("kind"))
                for k in kinds.values():
                    if (k == want) != (k in t):
                        err(f"{rel} {x.get('id')}: kind '{x.get('kind')}' but tags {sorted(t)}")
                dv = x.get("division") or ""
                if ("in-cns" in t) != dv.startswith("Central") or ("in-pns" in t) != dv.startswith("Peripheral") or ("autonomic" in t) != ("autonomic" in dv):
                    err(f"{rel} {x.get('id')}: division '{dv}' but tags {sorted(t)}")

    plates = (load(atlas / "plates.json") or {}).get("plates", [])
    placed = set()
    for p in plates:
        where = f"atlas/plates.json {p.get('id')}"
        for k in ("id", "system", "title", "image", "width", "height", "alt", "credit", "sources", "markers"):
            if k not in p:
                err(f"{where}: missing '{k}'")
        img = root / p.get("image", "")
        if not img.is_file():
            err(f"{where}: image {p.get('image')} not found")
        elif img.stat().st_size > 250_000:
            warn(f"{where}: image is {img.stat().st_size // 1024} KB; keep plates small, the build inlines them")
        for s in p.get("sources", []):
            if s.get("id") not in source_ids:
                err(f"{where}: unknown source id '{s.get('id')}'")
        for mid, pts in p.get("markers", {}).items():
            if mid not in ids:
                err(f"{where}: marker for unknown id '{mid}'")
            placed.add(mid)
            for pt in pts:
                if not (isinstance(pt, list) and len(pt) == 2 and all(0 <= v <= 100 for v in pt)):
                    err(f"{where}: marker {mid} has a bad position {pt}")
        for rid, d in (p.get("regions") or {}).items():
            if rid not in ids:
                err(f"{where}: region for unknown id '{rid}'")
            if rid not in p.get("markers", {}):
                err(f"{where}: region {rid} has no marker (the marker is its label anchor)")
            if not isinstance(d, str) or not re.fullmatch(r"(M[0-9. LZ-]+Z)+", d):
                err(f"{where}: region {rid} must be an SVG path of M, L and Z commands with plain numbers")
    for i, x in ids.items():
        if "noPlate" in x:
            if not isinstance(x["noPlate"], str) or not x["noPlate"].strip():
                err(f"atlas {i}: 'noPlate' must be a sentence saying why it isn't drawn")
            elif i in placed:
                err(f"atlas {i}: has a marker but also 'noPlate'; remove 'noPlate'")
    unplaced = [i for i, x in ids.items() if i not in placed and x.get("status") != "retired" and not x.get("noPlate")]
    if unplaced:
        warn(f"atlas: {len(unplaced)} structures have no marker on any plate (they still appear in lists; place them or give a 'noPlate' reason): {', '.join(unplaced[:8])}{'…' if len(unplaced) > 8 else ''}")
    reg = load(atlas / "regions.json") if (atlas / "regions.json").exists() else None
    if reg:
        site_ids, region_ids = set(), set()
        for x in reg.get("sites", []):
            where = f"atlas/regions.json site {x.get('id')}"
            for k in ("id", "name", "region", "atRisk", "why", "how"):
                if not x.get(k):
                    err(f"{where}: missing '{k}'")
            if x.get("id") in site_ids:
                err(f"{where}: duplicate id")
            site_ids.add(x.get("id"))
            check_sources(where, x, source_ids)
        for r in reg.get("regions", []):
            where = f"atlas/regions.json region {r.get('id')}"
            if r.get("id") in region_ids:
                err(f"{where}: duplicate id")
            region_ids.add(r.get("id"))
            for k in ("nerves", "bones"):
                for sid in r.get(k, []):
                    if sid not in ids or ids[sid].get("status") == "retired":
                        err(f"{where}: {k} entry '{sid}' is not a live atlas structure")
            for c in r.get("conditions", []):
                if c.get("kind") not in ("stop", "local", "refer", "caution", "know") or not c.get("name") or not c.get("note"):
                    err(f"{where}: condition needs name, note and kind (stop, local, refer, caution or know): {c.get('name')}")
                check_sources(f"{where} {c.get('name')}", c, source_ids)
        for x in reg.get("sites", []):
            if x.get("region") not in region_ids:
                err(f"atlas/regions.json site {x.get('id')}: unknown region '{x.get('region')}'")
    return "atlas: " + ", ".join(f"{n} {k}" for k, n in counts.items()) + f", {len(plates)} plates"
