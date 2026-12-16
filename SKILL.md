---
name: central-skills
description: Install and locate shared agent skills on Windows.
---
# Central Skills

Use this skill to install, import, locate, or update a general-purpose skill. The shared root is `~/.agents/skills`, where `~` is the current user's home directory. Each skill lives at `<name>/SKILL.md` and keeps its resources in the same folder. Resolve relative paths from the skill folder, not from the active workspace. Preserve native variants and keep private material, configs, credentials, memories, and project-specific skills outside the shared library.

## Installation

In the PowerShell examples below, `$cli` points to `scripts/central.py` inside this skill's folder. If that file is missing, stop and ask for the full package to be installed.

1. Run `python -I $cli list` and `python -I $cli where NAME`. If it already exists, report the path. Do not run third-party installers that duplicate folders across multiple agents. Tool-exclusive integrations require explicit confirmation for local installation.
2. Before downloading any package, disclose the source and ask for permission. Pin the revision and verify the artifact SHA-256 against the upstream source when available. Never bypass security checks. Inspect contents outside any indexed skills directory. Review instructions, scripts, licenses, dependencies, network usage, and potential secrets. Do not execute the package during registration.
3. Prepare a staging folder named after the skill, without Git metadata or private data. For multi-skill bundles, check dependencies and review every component before installing the first one. Each installation is independent.
4. Run `python -I $cli check FOLDER`. After reviewing the corresponding file tree, run `python -I $cli install FOLDER --reviewed-sha256 TREE_HASH`. This hash is for the extracted tree, not an archive file. The helper never overwrites existing destinations. On collision, stop and inform the user.
5. Verify with `python -I $cli where NAME`. Re-read the manifest and verify discovery in the target agent. Reopen the session if needed. Report the installed path and verification checks performed.

## Updating

Diff the entire folder and preserve local customizations. Create a backup outside all indexed directories and ask for confirmation before resolving divergences. Never recursively delete inside a junction: it points to the real directory. Do not automatically propagate third-party changes. The helper does not perform destructive updates.
