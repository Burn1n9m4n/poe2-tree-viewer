# Contributing

Thanks for helping out. This is a small fan project, so keep changes focused and easy to review.

## How changes flow

1. Fork the repo and make a branch from **`dev`**.
2. Open your pull request against **`dev`**, not `main`. (If it lands on `main` by mistake, the base can be changed with "Edit" next to the PR title.)
3. An automatic check runs the smoke test on your PR. It needs to pass.
4. After review, the PR is merged into `dev`, which updates the staging site at https://burn1n9m4n.github.io/poe2-tree-viewer/staging/.
5. Changes reach the live site when `dev` is merged into `main`.

## Before you open a PR

- Run the smoke test: `pip install playwright && python -m playwright install chromium`, then `python tests/smoke_test.py`.
- Test your change in a browser by serving `docs/` (for example `python -m http.server -d docs`).
- Keep one change per PR, and include a screenshot for anything visual.
- Don't break old share links. If you change the share code format, bump the format number and keep reading the old ones. The test checks saved links from each format.

## Data and IP

- Tree data comes from Grinding Gear Games' official export, and gem and keyword data from RePoE. Don't add data or images from other sites unless their license allows it, and credit them in the app's Sources list and in `NOTICE`.
- Path of Exile and its assets are the property of Grinding Gear Games. This project's code is MIT licensed, and contributions are accepted under the same license.

## Privacy

Don't add tracking, cookies or anything that sends build data off the page. The visit counter (GoatCounter) only runs on the live site and never sends the build part of a share link.
