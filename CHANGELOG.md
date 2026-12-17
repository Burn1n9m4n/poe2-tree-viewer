# Changelog

All notable changes to this project are listed here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [Semantic Versioning](https://semver.org/).

## [0.16.0] - 2026-12-16

### Added
- Jewel radius per socket. The View tab lists every allocated jewel socket (main tree and both weapon sets) with its own radius: Default, Off, Small, Medium, Large, or Very Large. Shift-click or Pick mode on a socket cycles through them, and Go jumps to it on the tree. The old setting is now the default for every socket, and is still what hovering shows.
- Socket radii are kept in share links, saved builds, undo, and the `.build` export (as "Jewel radius: Large" on the socket), and come back on import. They are stored at the end of format 7 links, so 0.15.0 still opens these links and just ignores the radii.
- New build button: starts over with one stage and no passives, gems, priorities, or notes, keeping the class and ascendancy. The first click asks for confirmation, Undo brings the old build back, and saved builds are not affected. Before this, reopening the page always brought back the last build.

### Fixed
- Jewel radius rings now show for sockets allocated on Set 1 and Set 2, not only on the main tree.

### Changed
- The Reset button is now called Clear stage, since it only removes the passive points in the current stage.
- The Summary button that hides the sidebar is now called Sidebar, so it isn't confused with the Summary tab.

## [0.15.0] - 2026-12-16

### Added
- A build description on the Summary tab, and optional notes for each stage on the Gems tab.
- Gemcutting priority per stage, now at the top of the Gems tab so it is seen before the gem list, with a "Same priority for every stage" option for one list across the whole build. Turning the option on starts from the current stage's list, and turning it off copies the shared list to every stage. Older links, which had one list, open with the option on.
- Share links use format 7 when a build has gems, priorities, or notes. Formats 4, 5, and 6 still load.
- Descriptions, stage notes, and per-stage priorities are included in saved builds, undo, Copy summary, and the `.build` export, and come back when that `.build` is imported. The export now lists stage names as "Stages: Act 1 | Act 2" so an import can restore them.
- Sidebar tabs: Summary, Gems, Builds, View, and About, instead of one long scrolling panel. The last open tab is remembered, the arrow keys move between tabs, and status messages show on every tab.
- `CONTRIBUTING.md` and a pull request template. Pull requests go to `dev`.
- An automatic check on every pull request: `tests/smoke_test.py` loads the site in a headless browser and checks loading, saved share links (formats 5, 6, and 7, and the older JSON links), share link round trips on every stage, notes and per-stage priority, the sidebar tabs, and the `.build` export and re-import.

### Fixed
- The share code comment said each stage stores six id sets. It stores eight: added and removed for the tree, the ascendancy, Set 1, and Set 2.

## [0.14.2] - 2026-12-16

### Added
- A staging copy of the site at /poe2-tree-viewer/staging/, built from the `dev` branch, for checking changes before they go live. It shows a STAGING banner, is hidden from search engines and isn't counted in visit stats. It keeps its own saved builds and settings, separate from the live site's.

### Fixed
- The comment describing the compact build code format was out of date (it described format 4 with four id sets; the code writes formats 5 and 6 with six id sets and an optional gem block).
- The staging banner showed the commit time in Eastern time but labelled it UTC.

## [0.14.1] - 2026-12-11

### Added
- Anonymous visit counts with GoatCounter, on the GitHub Pages site only. No cookies or personal data, and the build in a share link is never sent. It also counts clicks on Copy share link, Shorten link, Download .build and Import .build, and visits that open a shared build.

## [0.14.0] - 2026-12-11

### Added
- Skill gems and supports per stage. Add a skill from the side panel, give it supports, and tag it Any set, Set 1 or Set 2. New stages start with a copy of the current stage's gems.
- Gemcutting priority: ordered lists for skills and supports, with up, down and remove buttons, and a "Fill from gems" button that adds every gem the build uses.
- Import .build: load a Build Planner file, several of them, or a .zip of them (such as a Mobalytics export). Each file becomes a stage. A single file with level ranges is split into stages at those levels.
- Gems carry through share links, build codes, saved builds and the .build export (as `skills` with `support_skills` and level ranges; the weapon set goes in `additional_text`, and the gemcutting priority in the description).
- `scripts/build_gems.py` builds `docs/gems.json` from RePoE's gem data, plus 1.0 gems seen in exported Build Planner files.

### Known limits
- RePoE's gem data is still 0.5.5, so the picker lacks most new 1.0 gems. Gems in an imported file show even if they are not in the list.

## [0.13.1] - 2026-12-11

### Changed
- Weapon set colours now match the in-game tree: Set 1 is red and Set 2 is green (rings, connections, point counters and the Main / Set 1 / Set 2 buttons).

## [0.13.0] - 2026-12-11

### Added
- Weapon set passive points. Choose Main, Set 1 or Set 2 above the map to decide where clicks spend points. Set nodes path from the main tree or the same set, are ringed in their set's colour, and have their own point counters.
- Stat totals show the main tree plus the selected set. The notables list tags set nodes.
- Weapon sets are saved per stage and carried through share links, build codes and saved builds.
- The .build export marks set nodes with `weapon_set` 1 or 2.

### Changed
- A stage's level is now its end level. In the .build export, nodes new in a stage appear from the level after the previous stage ends.

## [0.12.0] - 2026-12-11

### Added
- "Shorten link" button that turns the share link into an is.gd short link and copies it. If the browser blocks the direct request, it offers a link to is.gd's own page instead. Each visitor's browser talks to is.gd directly, so any rate limit applies per person, not to the site.

## [0.11.0] - 2026-12-11

### Changed
- Share links and build codes use a compact binary format: sorted, delta-encoded node ids, stages stored as changes from the previous stage, and attribute and variant choices stored once. A six-stage campaign tree went from about 4,600 characters to about 300, short enough for a Discord message.
- Older links and codes still load.

## [0.10.0] - 2026-12-11

### Added
- Stage tabs for planning a tree act by act (Act 1, Act 2, Endgame and so on), each with its own allocation, attribute and variant choices.
  - "+ Stage" copies the current stage as a starting point. Double-click a tab to rename it. "Delete stage" removes the current one.
  - Each stage can have a character level. If left blank, it is estimated from the points spent.
  - Nodes new since the previous stage are ringed in cyan, nodes refunded since then in red, with a running count next to the tabs.
- Share links, build codes and saved builds carry every stage. Older single-tree links and saves still load as one stage.
- The .build export turns stages into per-passive level ranges, so the in-game Build Planner reveals each stage's nodes from that stage's level.

## [0.9.0] - 2026-12-11

### Added
- Display toggles in the side panel, remembered in your browser:
  - "Show notable and keystone names" turns the name labels on the map on or off.
  - "Colour all icons" draws every node with its full-colour icon instead of greying out unallocated ones, which makes themed clusters easier to spot.

## [0.8.1] - 2026-12-11

### Changed
- Fuller credits: a Sources list on the page and a data sources table in the README for the tree export, keyword definitions, jewel radius sizes, the .build format, feature inspiration and fonts. NOTICE and LICENSE updated to match.

## [0.8.0] - 2026-12-11

### Added
- Keyword definitions in tooltips, for example what Blind, Presence, Impale or Hazard mean. They come from the RePoE export of the game files.
- Keywords new in 1.0, such as Stealth, Darkness or Stolen Sight, are listed as not in the game data yet until RePoE exports the 1.0 files. Rebuilding then fills them in.

## [0.7.0] - 2026-12-11

### Added
- "Download .build" exports the tree as a Build Planner file for the in-game passive tree. Put it in Documents/My Games/Path of Exile 2/BuildPlanner and pick it from the Build Planner button on your tree. Attribute and variant choices are included as hover notes.
- "Copy share link" puts the whole build in the page link, so anyone who opens it gets the same tree.
- Hovering an unallocated node outlines the route to it and shows the points it costs to reach.
- Jewel radius overlay (Small, Medium, Large, Very Large) around allocated jewel sockets and any socket you hover. Radii from Path of Building's PoE2 data.

### Changed
- Allocation order is kept, so exported builds list passives in the order you took them.

## [0.6.0] - 2026-12-11

### Added
- Search now finds hidden nodes too. They show as faint locked nodes with a dashed ring, and the result count shows how many are locked.
- Tooltips on locked nodes say what unlocks them, for example "Locked: allocate Teachings of the Brotherhood" or "Locked: choose Redblade on Lessons in War".
- Version number and a link to this changelog in the Credits section.

## [0.5.0] - 2026-12-11

### Added
- Variant choices on pick-one nodes such as The Grand Heist, Lessons in War, Brew Concoction and Threads of Chaos. Shift-click an allocated node, or use Pick mode, to cycle options. Choices are saved in build codes and undo.
- Hidden nodes stay hidden until you take the node or variant that reveals them, for example Oracle's The Unseen Path, the Lessons in War variants and the Oath of the Brotherhood chain. Removing the unlocking node refunds anything spent behind it.

### Changed
- "Attr mode" is now "Pick mode" and handles both attributes and variants.

### Fixed
- Lines no longer run from notables to mastery nodes. Masteries have no stats in 1.0 and are only the decorative emblem in the centre of a cluster.

## [0.4.0] - 2026-12-11

### Added
- Credits and Disclaimer sections, and a credit line in the corner of the map.
- MIT license for the code, with a NOTICE and README section stating that all Grinding Gear Games material remains their intellectual property.
- Hosting on GitHub Pages.

## [0.3.0] - 2026-12-10

### Added
- Class and ascendancy node overrides. Nodes near each class start swap to that class's version, for example Spell and Minion Damage for Witch or Weak Points for Shadow.
- "1.0 changes" toggle that highlights nodes new in 1.0 (green) or changed since 0.5.5 (purple), with the old text in the tooltip.

## [0.2.0] - 2026-12-10

### Added
- Official node icons and frames from the export, with unallocated, can-allocate and allocated states.
- Saved builds, portable build codes and undo.
- Attribute choices (Str, Dex, Int) on generic attribute nodes.

## [0.1.0] - 2026-12-10

### Added
- First release: pan and zoom the full 1.0 tree, hover for stats, click to allocate the shortest path from your class start, search by name or stat, tree and ascendancy point counts, and stat totals.

[0.13.1]: https://github.com/Burn1n9m4n/poe2-tree-viewer/blob/main/CHANGELOG.md
