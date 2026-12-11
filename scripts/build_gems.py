#!/usr/bin/env python3
"""Build docs/gems.json for the gem picker.

Base list: RePoE's PoE2 skill_gems.json (https://github.com/repoe-fork/poe2, data/skill_gems.json).
Adds 1.0 gems that RePoE does not have yet (EXTRA below), with ids taken from
Build Planner files that use them. Re-run when RePoE moves to 1.0.

Output rows: [id without "Metadata/Items/", name, kind (0 skill, 1 spirit, 2 support), colour (r/g/b/w), tier]
"""
import argparse, json

EXTRA = [  # 1.0 gems missing from RePoE 0.5.5, ids seen in exported .build files
    ("Gem/SkillGemViperStrike", "Viper Strike", 0, "g", 1),
    ("Gem/SkillGemEtherealKnives", "Ethereal Knives", 0, "g", 1),
    ("Gem/SkillGemBladeofNight", "Blade of Night", 0, "g", 3),
    ("Gem/SkillGemPestilentVolley", "Pestilent Volley", 0, "g", 3),
    ("Gem/SkillGemWhispersoftheDamned", "Whispers of the Damned", 1, "b", 0),
    ("Gems/SupportGemConceal", "Conceal", 2, "g", 1),
]
SKIP_NAMES = {"Coming Soon", ""}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("skill_gems", help="RePoE data/skill_gems.json")
    ap.add_argument("--out", default="docs/gems.json")
    a = ap.parse_args()
    g = json.load(open(a.skill_gems, encoding="utf-8"))
    kinds = {"active": 0, "spirit": 1, "support": 2}
    rows, seen = [], set()
    for gid, v in sorted(g.items(), key=lambda kv: (0 if (kv[1].get("crafting_level") or 0) > 0 else 1, kv[0])):
        bi = v["base_item"]
        name = bi.get("display_name") or ""
        if name in SKIP_NAMES or "[" in name or bi.get("release_state") != "released":
            continue
        kind = kinds.get(v["gem_type"])
        tier = v.get("crafting_level") or 0
        if kind is None:
            continue
        tail = gid.split("/")[-1]
        # actives and spirits without a cutting level are item or ascendancy skills, except Shroud
        if kind != 2 and tier == 0 and tail not in ("SkillGemShroud",):
            continue
        if tail.startswith(("Unique", "Player")) or name in seen:
            continue
        seen.add(name)
        rows.append([gid.replace("Metadata/Items/", ""), name, kind, v.get("color") or "w", tier])
    for r in EXTRA:
        if r[1] not in seen:
            rows.append(list(r)); seen.add(r[1])
    rows.sort(key=lambda r: (r[2], r[1]))
    json.dump(rows, open(a.out, "w", encoding="utf-8"), separators=(",", ":"), ensure_ascii=False)
    print(len(rows), "gems ->", a.out)


if __name__ == "__main__":
    main()
