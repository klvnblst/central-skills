# Shared Agent Skills

A single shared skill library for all your AI agent harnesses on Windows. Install each skill once in `~/.agents/skills` and expose the same set to **Claude Code**, **Codex**, **Gemini CLI**, **Copilot CLI**, **OpenCode**, **Hermes**, and any other agent that reads the shared root — no duplicate folders, no sync scripts, and no drifting copies across tools.

## Why use this

Switching between terminal agents and IDEs usually means copying the same skill into three or four separate directories. The moment you update an instruction, half your agents fall out of sync.

**Shared Agent Skills** solves this with one source of truth and a minimal Python helper (~160 lines):

- **Install once, use everywhere:** the canonical folder lives in `~/.agents/skills/<name>`. Harnesses with native support read directly from there; for Claude Code and OpenCode, the helper creates NTFS directory junctions (which work on Windows without Administrator privileges or Developer Mode).
- **Review before installing:** `check` computes a SHA-256 hash of the entire file tree and `install` requires that exact reviewed hash, blocking name collisions, unexpected links, and sensitive files (such as `.git`, `.env`, keys, and binaries).
- **Atomic install with rollback:** if creating any junction fails, the install rolls back cleanly without leaving partial state or overwriting local or private skills.
- **Zero background infrastructure:** works strictly on local files. No daemon, no tray app, no network client, no telemetry, no external accounts, and never executes scripts from registered skills.

## Install this skill

Requirements: Windows, CPython 3.12 or 3.13, PyYAML 6, and a filesystem volume that supports directory junctions. Examples use PowerShell. To install the dependency, run `python -m pip install -r requirements.txt` inside a trusted virtual environment. Python's isolated mode (`-I`) ignores user site-packages.

After reviewing the repository, open its folder and run:

```powershell
$lib = Join-Path $HOME '.agents/skills'
$dest = Join-Path $lib 'central-skills'
if (Test-Path -LiteralPath $dest) { throw 'Skill already exists: compare before updating.' }
New-Item -ItemType Directory -Force -Path $lib | Out-Null
New-Item -ItemType Directory -Path $dest -ErrorAction Stop | Out-Null
Copy-Item -LiteralPath ./SKILL.md -Destination $dest
Copy-Item -LiteralPath ./scripts -Destination $dest -Recurse
$cli = Join-Path $dest 'scripts/central.py'
python -I $cli where central-skills
```

Do not initialize a Git repository inside your personal skill library. If you use a virtual environment, run the following commands with that same Python interpreter.

## Register another skill

Given a local folder `./example` containing a `SKILL.md` with `name: example`, `description`, and a Markdown body:

```powershell
python -I $cli check ./example
# Review the files and confirm the returned tree hash before proceeding.
python -I $cli install ./example --reviewed-sha256 TREE_HASH
python -I $cli where example
python -I $cli list
```

`check` computes a SHA-256 digest of the file inventory and warns on stderr if `SKILL.md` declares frontmatter fields outside the portable Agent Skills core (`name`, `description`, `license`, `compatibility`, `metadata`). `install` verifies the contents again and refuses name collisions. The hash identifies what was reviewed; it does not prove authorship or the absence of malicious code. Links, certain sensitive files, and compiled binaries or shortcuts are rejected. Other files may still contain secrets. Work from a stable local folder with no concurrent edits.

## Configure your agents

- **Codex, Gemini CLI, and Copilot CLI:** rely on native `~/.agents/skills` discovery in compatible versions.
- **Hermes:** add `~/.agents/skills` to `skills.external_dirs`, preserving existing entries. Keep the auto-created skills directory separate for private learning.
- **Claude Code and OpenCode:** when installing new skills, the helper creates directory junctions automatically if their personal skills folders already exist. To expose `central-skills` itself, point your global instructions to its manifest below or create an individual junction in a free path.

Suggested global instruction for each agent:

> To locate or install global skills, read `~/.agents/skills/central-skills/SKILL.md`. Use the shared library and preserve private, native, or project-specific variants.

Reopen agent sessions to refresh their skill indexes. This package does not migrate existing copies, modify agent configs, or intercept third-party installers. An agent with write access can modify the same shared skill read by other agents. Before deleting a junction, verify its target and remove only the link itself.

## Tests

```powershell
python -I -B tests/test_central.py
```

The test suite runs against a temporary library without touching your installed skills.

## Support

This project is free and open source under the MIT license. If it saved you time, you can support its maintenance on [Buy Me a Coffee](https://buymeacoffee.com/spnova05).

## License

MIT. See [LICENSE](LICENSE).
