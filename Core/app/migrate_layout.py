"""One-time layout upgrade. Run from Core: python -m app.migrate_layout --help."""

import argparse
from contextlib import ExitStack
import os
from pathlib import Path
import re
import sys
import unicodedata

import yaml

from .instance_lifecycle import _managed_ignore
from .layout import InstanceLayout
from .space import HarnessiaError
from .working_links import _resolve_link, load_link_policy


def present(path: Path) -> bool:
    return path.is_symlink() or path.exists()


def regular_dir(path: Path) -> None:
    if path.is_symlink() or not path.is_dir():
        raise HarnessiaError(f"{path}: expected a regular directory")


def migrate(core: Path, instances: list[Path], *, apply: bool = False) -> list[str]:
    """Preflight every owner and Space before touching any. Never traverse project contents."""
    moves = {}
    manifests = {}
    directories = []
    links = {}
    obsolete = []
    metadata = {}
    old_dirs = []
    ignores = {}

    for owner in (core, *instances):
        regular_dir(owner)
    core = core.resolve()
    instances = [p.resolve() for p in instances]
    if len(set([core, *instances])) != len(instances) + 1:
        raise HarnessiaError("Specify each owner directory once")
    for owner in (core, *instances):
        old, new = owner / "sources", owner / "repositories"
        if present(old):
            regular_dir(old)
            if present(new):
                raise HarnessiaError(f"{new}: catalog already exists; reconcile it manually")
            for checkout in old.iterdir():
                git = checkout / ".git"
                if git.is_file() or (git / "worktrees").exists():
                    raise HarnessiaError(f"{checkout}: relocate linked Git worktrees manually first")
            moves[old] = new
        elif present(new):
            regular_dir(new)
        old, new = owner / "SOURCES.yaml", owner / "REPOSITORIES.yaml"
        if present(old):
            if old.is_symlink() or not old.is_file() or present(new):
                raise HarnessiaError(f"{old}: unsafe manifest or destination already exists")
            before = old.read_text()
            after, count = re.subn(r"^sources:", "repositories:", before, flags=re.M)
            data = yaml.safe_load(before)
            if (count != 1 or not isinstance(data, dict)
                    or set(data) != {"version", "sources"}
                    or data["version"] != 2 or not isinstance(data["sources"], list)):
                raise HarnessiaError(f"{old}: expected a version 2 sources manifest")
            manifests[old] = (new, after)
        elif not new.is_file() or new.is_symlink():
            raise HarnessiaError(f"{new}: missing regular manifest")

    for instance in instances:
        regular_dir(instance / "spaces")
        ignore = instance / ".gitignore"
        if present(ignore) and (ignore.is_symlink() or not ignore.is_file()):
            raise HarnessiaError(f"{ignore}: expected a regular file")
        before = ignore.read_text() if ignore.exists() else ""
        policy = load_link_policy(InstanceLayout.at(instance.name, instance))
        updated = _managed_ignore(before, policy.root_names)
        if updated != before:
            ignores[ignore] = updated
        for definition in sorted((instance / "spaces").glob("*/SPACE.md")):
            space = definition.parent
            regular_dir(space)
            resources, projects, legacy = (space / n for n in ("resources", "projects", "sources"))
            candidates = []
            if present(resources):
                regular_dir(resources)
                candidates.extend(resources.iterdir())
            else:
                directories.append(resources)
            if present(legacy):
                regular_dir(legacy)
                candidates.extend(legacy.iterdir())
                old_dirs.append(legacy)
            if projects.is_symlink():
                candidates.append(projects)
                directories.append(projects)
            elif present(projects):
                regular_dir(projects)
                candidates.extend(p for p in projects.iterdir() if p.is_symlink())
            else:
                directories.append(projects)

            names = {}
            for path in sorted(candidates):
                if path.name == ".DS_Store" and not path.is_symlink() and path.is_file():
                    if path.parent == legacy:
                        dst = resources / path.name
                        if present(dst):
                            raise HarnessiaError(f"{dst}: metadata collision")
                        metadata[path] = dst
                    continue
                target = _resolve_link(path, space).target
                for old, new in moves.items():
                    if target.is_relative_to(old):
                        target = new / target.relative_to(old)
                        break
                dst = resources / policy.resource_name(target, space.name)
                if not target.name or dst.name == ".DS_Store":
                    raise HarnessiaError(f"{path}: target has no usable resource name")
                key = unicodedata.normalize("NFC", dst.name).casefold()
                if key in names and names[key] != target:
                    raise HarnessiaError(f"{dst}: different targets have the same resource name")
                names[key] = target
                if path.parent == resources:
                    if path != dst or Path(os.path.abspath(path.parent / path.readlink())) != target:
                        raise HarnessiaError(f"{path}: reconcile existing resource before migrating")
                else:
                    obsolete.append(path)
                if not present(dst):
                    links[dst] = target

    actions = [*(f"{a} -> {b}" for a, b in moves.items()),
               *(f"{a} -> {b}" for a, (b, _) in manifests.items()),
               *(f"mkdir {d}" for d in directories),
               *(f"{a} -> {b}" for a, b in links.items()),
               *(f"retire link {p}" for p in obsolete),
               *(f"{a} -> {b}" for a, b in metadata.items()),
               *(f"rmdir {p}" for p in old_dirs),
               *(f"refresh {p}" for p in ignores)]
    if not apply:
        return actions
    with ExitStack() as undo:
        for old, new in moves.items():
            old.rename(new)
            undo.callback(new.rename, old)
        for old, (new, content) in manifests.items():
            with new.open("x") as stream:
                undo.callback(new.unlink)
                stream.write(content)
            original = old.read_bytes()
            old.unlink()
            undo.callback(old.write_bytes, original)
        for path in directories:
            if not path.is_symlink():
                path.mkdir()
                undo.callback(path.rmdir)
        for path, target in links.items():
            path.symlink_to(os.path.relpath(target, path.parent), target_is_directory=True)
            undo.callback(path.unlink)
            if path.resolve(strict=True) != target:
                raise HarnessiaError(f"{path}: resource verification failed")
        for path in obsolete:
            original = path.readlink()
            path.unlink()
            undo.callback(path.symlink_to, original, target_is_directory=True)
            if path in directories:
                path.mkdir()
                undo.callback(path.rmdir)
        for old, new in metadata.items():
            old.rename(new)
            undo.callback(new.rename, old)
        for path in old_dirs:
            path.rmdir()
            undo.callback(path.mkdir)
        for path, content in ignores.items():
            if path.exists():
                undo.callback(path.write_bytes, path.read_bytes())
            else:
                undo.callback(path.unlink, missing_ok=True)
            path.write_text(content)
        undo.pop_all()
    return actions


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description="Preview the repositories/resources/projects migration.")
    cli.add_argument("--instance", action="append", type=Path, default=[], help="Instance directory (repeatable)")
    cli.add_argument("--apply", action="store_true", help="Apply the previewed changes")
    args = cli.parse_args()
    try:
        for action in migrate(Path(__file__).resolve().parents[1],
                              [p.absolute() for p in args.instance], apply=args.apply):
            print(action)
    except (HarnessiaError, OSError, yaml.YAMLError) as exc:
        sys.exit(f"ERROR {exc}")
