# Source integration — GitHub Game Engines collection

## Result

The GitHub collection contains 64 source entries and 63 unique repositories; `stride3d/stride` is duplicated in the upstream collection. AETHER-FORGE records all 63 unique repositories as pinned Git submodules.

The source worktrees are placed under:

```text
ThirdParty/GameEngines/<owner>/<repository>/
```

This preserves each upstream repository's own history, branch context, license files and build layout. It deliberately avoids flattening unrelated engines into one directory or rewriting their source histories.

## Materialize the source copies

Fresh clone:

```bash
git clone --recurse-submodules https://github.com/mojealterego/ai-game-builder.git
cd ai-game-builder
```

Existing checkout:

```bash
scripts/checkout_game_engines.sh
```

The script initializes all 63 submodules, checks the configured count and verifies that the checkouts match their pinned commits. It downloads sources from upstream, so network access and enough disk space are required. The largest upstreams can require substantial storage. Set `AETHER_ENGINE_JOBS=2` (or another positive integer) to limit parallel fetches.

For repositories using Git LFS, install Git LFS and then run:

```bash
git submodule foreach --recursive 'git lfs pull'
```

## Pinning and updates

`docs/research/game-engine-submodule-lock.json` records upstream URL, default branch, selected commit, GitHub size metadata and the upstream archived flag. The Git tree contains one gitlink per source repository; `.gitmodules` points to the upstream remote.

The current commit pins sources; it does not automatically track moving upstream branches. To update a selected engine, fetch and review its upstream changes, update that submodule to the chosen commit, run its compatibility/build checks, and commit the changed gitlink and lock manifest together. Do not mass-update all engines without compatibility and license checks.

## Classification and legal boundary

The GitHub collection describes frameworks for building games, not 63 interchangeable full engines. Entries can also be renderers, physics/network libraries, authoring frameworks or game-specific runtimes. The lock manifest intentionally marks every entry as `unverified_candidate`; the archived flag is taken from GitHub repository metadata.

No upstream source blobs are copied into AETHER-FORGE's main Git object database by this commit. Actual source working trees are fetched as submodules. Each upstream remains the license authority for its source. Before build, modification, redistribution or shipping an adapter, inspect the license and third-party notices of that exact pinned revision. Missing/unclear license metadata must block redistribution, not be inferred from GitHub collection membership.

## Scope boundary

This creates source-level checkouts, not 63 finished AETHER-FORGE engine adapters. Each adapter still needs classification, capability manifest, IR mapping, sandbox policy, build integration and conformance tests. No upstream code is executed by this registration step.
