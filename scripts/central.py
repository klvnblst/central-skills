"""Personal shared skill library on Windows. Reviewed local directories only."""
import argparse, hashlib, os, re, shutil, tempfile, sys, _winapi, json
from pathlib import Path as P
import yaml
HOME = P.home()
LIB = HOME / '.agents/skills'
COMPAT = ('.claude/skills', '.config/opencode/skills')
ROOTS = COMPAT + ('.codex/skills', '.gemini/skills', '.copilot/skills', 'AppData/Local/hermes/skills', '.hermes/skills')
PORTABLE_FIELDS = frozenset({'name', 'description', 'license', 'compatibility', 'metadata'})

def require(ok, msg):
    if not ok:
        raise ValueError(str(msg))

def valid(n):
    require(isinstance(n, str) and re.fullmatch('[a-z0-9]+(?:-[a-z0-9]+)*', n) and len(n) <= 64 and (not P(n).is_reserved()) and (n != 'synced'), 'Invalid or reserved name: ' + str(n))
    return n

def sha(b):
    return hashlib.sha256(b).hexdigest()

def safe(f):
    require(f.resolve() == f and (not f.is_symlink()) and (not f.is_junction()) and (not f.lstat().st_file_attributes & 1024), 'Link or redirection not allowed: ' + str(f))

def inventory(x, strict=False):
    safe(x)
    require(x.is_dir(), x)
    d = {}
    for f in sorted(x.rglob('*')):
        safe(f)
        n = f.name.lower()
        a = f.relative_to(x).as_posix()
        if strict:
            require(not (n in {'.git', '.svn', '.hg', '.ssh', 'node_modules', '.npmrc', '.pypirc', 'id_rsa', 'id_ed25519', 'credentials.json', '__pycache__'} or n.startswith('.env') or n.endswith(('.pem', '.pfx', '.key', '.exe', '.com', '.dll', '.msi', '.lnk', '.url', '.scr', '.sys')) or (n == 'skill.md' and a != 'SKILL.md')), 'Review outside library: ' + a)
        if f.is_dir():
            d[a + '/'] = None
            continue
        require(f.is_file() and f.stat().st_nlink == 1, f)
        d[a] = sha(f.read_bytes())
    require('SKILL.md' in d, 'Missing SKILL.md')
    return d

def manifest(x, warn=False):
    s = (x / 'SKILL.md').read_text(encoding='utf-8-sig')
    m = re.match('\\A---\\n(.*?)\\n---[ \\t]*\\n(.*)', s, re.S)
    require(m and m[2].strip(), 'SKILL.md missing frontmatter or body')
    h = yaml.safe_load(m[1])
    require(isinstance(h, dict), 'Invalid YAML frontmatter')
    require(isinstance(h.get('name'), str), 'Missing or invalid name')
    require(isinstance(h.get('description'), str) and h['description'].strip(), 'Missing description')
    if warn:
        extra = sorted(str(k) for k in h if k not in PORTABLE_FIELDS)
        if extra:
            print('Warning: non-portable frontmatter fields (other harnesses may ignore them): ' + ', '.join(extra), file=sys.stderr)
    return valid(h['name'])

def link(f, t):
    safe(t)
    safe(f.parent)
    require(not os.path.lexists(f), f)
    _winapi.CreateJunction(str(t), str(f))
    require(f.is_junction() and f.resolve() == t and (f / 'SKILL.md').samefile(t / 'SKILL.md'), f)

def unlink(f, t):
    require(f.is_junction() and f.resolve() == t, 'Unexpected link: ' + str(f))
    os.rmdir(f)

def root_matches(n):
    found = []
    for rel in ROOTS:
        root = HOME / rel
        candidates = [root / n]
        if root.is_dir():
            candidates.extend(
                a / n for a in sorted(root.iterdir())
                if a.is_dir() and (not a.is_junction()) and (not a.is_symlink())
                and (not a.name.startswith('.') or a.name == '.system')
                and (not (a / 'SKILL.md').is_file())
            )
        for f in candidates:
            if os.path.lexists(f):
                found.append((f.parent.relative_to(HOME).as_posix(), f))
    return found

def collisions(n):
    paths = [str(LIB / n)] if os.path.lexists(LIB / n) else []
    paths.extend(str(f) for _, f in root_matches(n))
    return paths

def publish(x, approval=None):
    x = P(os.path.abspath(x))
    safe(LIB)
    safe(x)
    d = inventory(x, True)
    n = manifest(x, warn=not approval)
    target = LIB / n
    require(x.name == n, 'Folder name does not match manifest')
    require(not any((x.is_relative_to(HOME / a) for a in (*ROOTS, '.agents/skills'))), 'Prepare in a directory outside skill indexes.')
    conf = collisions(n)
    require(not conf, 'Already exists, nothing overwritten: ' + str(conf))
    checksum = sha(json.dumps(d, sort_keys=True, ensure_ascii=True).encode())
    print(n, checksum)
    if not approval:
        return checksum
    require(approval == checksum, 'Package changed or hash mismatch.')
    links = []
    placed = False
    with tempfile.TemporaryDirectory(dir=LIB.parent, prefix='stage-') as folder:
        stage = P(folder) / n
        shutil.copytree(x, stage, symlinks=True)
        require(inventory(stage, True) == d, 'Divergent copy')
        try:
            stage.rename(target)
            placed = True
            for rel in COMPAT:
                if not (HOME / rel).is_dir():
                    continue
                f = HOME / rel / n
                link(f, target)
                links.append(f)
            require(inventory(target, True) == d, 'Content changed during install')
            print(target / 'SKILL.md')
        except BaseException:
            for f in reversed(links):
                unlink(f, target)
            if placed and inventory(target) == d:
                target.rename(stage)
            raise
    return checksum

def where(n):
    n = valid(n)
    x = LIB / n
    found = root_matches(n)
    in_lib = os.path.lexists(x)
    if in_lib:
        safe(x)
        require(manifest(x) == n, x)
        print(x / 'SKILL.md')
    else:
        require(found, 'Not found: ' + n)
    for label, f in found:
        same = in_lib and f.resolve() == x
        print(label, '-> central' if same else '-> LOCAL: check precedence')

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cmd = parser.add_subparsers(dest='op', required=True)
    cmd.add_parser('list')
    cmd.add_parser('where').add_argument('name')
    cmd.add_parser('check').add_argument('folder', type=P)
    inst = cmd.add_parser('install')
    inst.add_argument('folder', type=P)
    inst.add_argument('--reviewed-sha256', required=True)
    args = parser.parse_args()
    if args.op == 'list':
        print('\n'.join(sorted((x.name for x in LIB.iterdir() if (x / 'SKILL.md').is_file()))))
    elif args.op == 'where':
        where(args.name)
    else:
        publish(args.folder, getattr(args, 'reviewed_sha256', None))
if __name__ == '__main__':
    try:
        main()
    except (ValueError, KeyError, OSError, yaml.YAMLError) as e:
        sys.exit('Aborted: ' + str(e))
