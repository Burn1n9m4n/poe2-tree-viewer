# PoE2 passive tree viewer

An interactive Path of Exile 2 (1.0) passive tree planner that runs entirely in the browser. It's built from Grinding Gear Games' official tree export.

Live version: https://burn1n9m4n.github.io/poe2-tree-viewer/

## Features

- Pan and zoom the full tree, with the official node icons and frames
- Hover any node to see its stats, with definitions for the keywords in its text
- Click a node to allocate the shortest path to it from your class start. Click an allocated node to remove it, along with anything left disconnected
- Separate point counts for the tree and the ascendancy
- Class-specific node overrides. For example, Witch gets Spell and Minion Damage nodes and Shadow gets Weak Points, and the right versions show automatically for the class you pick
- Attribute choices (Str, Dex, Int) on generic attribute nodes, and variant choices on pick-one nodes such as The Grand Heist or Lessons in War
- Hidden nodes stay hidden until you take the node that reveals them, for example Oracle's Unseen Path, Lessons in War's variants or the Oath of the Brotherhood chain
- Search by node name or stat text. Hidden nodes still show up in results as locked, with what unlocks them
- Stat totals and a list of allocated notables, with a copy button
- Optional is.gd short links for sharing
- Undo, saved builds (stored in the browser), and short share links and build codes (a compact binary format, a few hundred characters even for a multi-stage tree)
- Export to a Build Planner `.build` file that the game can load and highlight on your in-game tree
- Route preview and point cost when you hover a node, and a jewel radius overlay
- Display toggles for notable names and full-colour icons
- Weapon set passive points (Set 1 and Set 2), per stage, included in share links and the `.build` export
- Skill gems and supports per stage, tagged to a weapon set, plus a gemcutting priority list for skills and supports
- Import Build Planner `.build` files, several at once or as a `.zip` (one stage per file)
- Stage tabs for planning a tree act by act, with what changed since the previous stage highlighted. Stages carry through share links and the `.build` export (as per-passive level ranges)
- An optional highlight of every node that is new or changed since 0.5.5, with the old text in the tooltip

## How it works

The site is static. A Python build step turns the raw export into a compact file the page can load quickly.

```
poe2-skilltree-export (GGG)          scripts/build_tree.py           docs/
  data.json  ~5 MB         ───────►  compact nodes, edges,   ──────►  tree.json  ~0.9 MB
  assets/*.webp, *.json              arcs, icon lookups,              skills*.webp, frame.webp
                                     class overrides, diff            index.html (canvas renderer)
```

- `scripts/build_tree.py` reads `data.json`, cleans the stat markup, resolves each node's icon in the sprite atlas, works out which connections are drawn as arcs, collects the per-class and per-ascendancy node overrides, and writes `docs/tree.json`. It also copies the sprite sheets into `docs/`.
- `scripts/build_gems.py` builds `docs/gems.json`, the gem picker list, from RePoE's `skill_gems.json`.
- `scripts/diff_versions.py` compares two exports by node id and reports added, removed and changed nodes. The build uses it to flag 1.0 changes.
- `docs/index.html` is a single-file canvas renderer with no dependencies. Pathing is a BFS over the node graph, and removing a node prunes anything no longer connected to the start.

## Building

```bash
git clone https://github.com/grindinggear/poe2-skilltree-export export
git -C export fetch --depth 1 origin tag 0.5.5
git -C export show 0.5.5:data.json > old_data.json

# keyword definitions, from the RePoE export of the game files
git clone --depth 1 --filter=blob:none --no-checkout https://github.com/repoe-fork/poe2 repoe
git -C repoe show HEAD:data/keywords.json > keywords.json

python scripts/build_tree.py export --old old_data.json --keywords keywords.json --out docs
```

Then serve the folder locally. The page fetches `tree.json`, so opening the file directly won't work.

```bash
python -m http.server -d docs 8000
```

GitHub Pages serves the `docs` folder from the `main` branch.

## Known limits

- Keyword definitions come from RePoE's export of the game files, which can lag a patch. Keywords new in 1.0 show as not in the game data yet until RePoE updates and the site is rebuilt.
- The gem list comes from RePoE's 0.5.5 data plus a few 1.0 gems seen in exported Build Planner files, so most new 1.0 gems are not in the picker yet.
- No Path of Building export.
- The frame sprite coordinates are written into `index.html`. If GGG changes `assets/frame.json`, they need to be regenerated.

## Data sources and acknowledgements

| What | Source | License or terms |
| --- | --- | --- |
| Passive tree data and node art | Grinding Gear Games' official [poe2-skilltree-export](https://github.com/grindinggear/poe2-skilltree-export) | Published by GGG for tool developers. All of it remains GGG's intellectual property |
| Keyword definitions | [RePoE](https://github.com/repoe-fork/poe2) export of the game files (`data/keywords.json`) | RePoE's code is MIT licensed. The keyword text itself is GGG's |
| Jewel radius sizes (1000, 1150, 1300 and 1500, times the 1.2 tree distance multiplier) | [Path of Building Community (PoE2)](https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2), `src/Modules/Data.lua` and `src/Data/Misc.lua` | MIT, Copyright (c) 2016 David Gowor |
| `.build` file format | GGG's [Build Planner developer docs](https://www.pathofexile.com/developer/docs/game) | GGG documentation |
| Feature ideas: share links, route cost and the jewel radius overlay | [poe2db's passive tree](https://poe2db.tw/us/passive-skill-tree/) | Ideas only, no code or data taken |
| Optional short links | [is.gd](https://is.gd/), only when you press Shorten link | is.gd's terms of use |
| Fonts | Cinzel and Inter from [Google Fonts](https://fonts.google.com/) | SIL Open Font License |

## Development workflow

Changes go through a `dev` branch and a staging site before they reach the live site.

1. Commit to `dev` (or merge a feature branch into it).
2. The site rebuilds within a couple of minutes. Staging, built from `dev`, is at https://burn1n9m4n.github.io/poe2-tree-viewer/staging/. It shows an orange STAGING banner with the commit, is hidden from search engines and isn't counted in visit stats.
3. Check the change on staging.
4. Open a pull request from `dev` into `main`. Merging it updates the live site. If the merge adds a new version to `CHANGELOG.md`, a release is created too.

Outside contributions follow the same path: pull requests go to `dev`. See [CONTRIBUTING.md](CONTRIBUTING.md).

Every pull request runs `tests/smoke_test.py` (`.github/workflows/pr-check.yml`), which loads the site in a headless browser and checks that it loads without errors, that saved share links of each format still open with the right point counts on every stage, and that the `.build` export works.

`.github/workflows/pages.yml` builds both sites (production from `main`, staging from `dev`). `.github/workflows/staging.yml` starts that build when `dev` changes.

## Changelog and releases

See [CHANGELOG.md](CHANGELOG.md). Releases are automatic: when a new version heading lands at the top of the changelog on `main`, the Release workflow in `.github/workflows/release.yml` creates the tag and a GitHub release with that version's notes.

## Credits

Created by Burn1n9m4n using Claude Opus 5.5.

## Privacy

The GitHub Pages site counts visits with [GoatCounter](https://www.goatcounter.com): no cookies, no personal data, and the build in a share link is never sent. Saved builds stay in your browser.

## License and intellectual property

The original code in this repository (`scripts/` and the code in `docs/index.html`) is released under the MIT License. See [LICENSE](LICENSE).

The MIT License does not cover any Grinding Gear Games material. Path of Exile, Path of Exile 2, the passive tree data, node names and stat text, and all game artwork (including the sprite sheets in `docs/`) are the intellectual property of Grinding Gear Games Ltd. All rights in that material remain with them.

This is an unofficial, non-commercial fan project. It isn't affiliated with, endorsed by or approved by Grinding Gear Games. See [NOTICE](NOTICE). If you represent Grinding Gear Games and want anything removed, open an issue and it will be taken down.
