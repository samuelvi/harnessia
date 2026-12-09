from dataclasses import dataclass
from pathlib import Path

import yaml

from .layout import InstanceLayout
from .space import HarnessiaError, PORTABLE_ID, SpaceDefinition


DEFAULT_WORKING_LINKS = ("project", "documentation")
RESERVED_NAMES = {"capabilities", "docs", "work", "projects", "sources", "resources"}
MANIFEST_NAME = "WORKING_LINKS.yaml"


@dataclass(frozen=True)
class WorkingLink:
    path: Path
    target: Path


@dataclass(frozen=True)
class LinkPolicy:
    root_names: tuple[str, ...]
    aliases: dict[str, Path]
    aliases_by_space: dict[str, dict[str, Path]]

    def resource_name(self, target: Path, space_id: str) -> str:
        aliases = self.aliases_by_space.get(space_id, self.aliases)
        for name, directory in aliases.items():
            if target == directory:
                return name
        if target.name in aliases:
            raise HarnessiaError(f"{target}: resource name '{target.name}' is reserved for another target")
        return target.name


def _aliases(raw: object, manifest: Path, field: str) -> dict[str, Path]:
    if not isinstance(raw, dict):
        raise HarnessiaError(f"{manifest}: {field} must map names to absolute target paths")
    targets = {}
    for name, path in raw.items():
        if not isinstance(name, str) or not PORTABLE_ID.fullmatch(name):
            raise HarnessiaError(f"{manifest}: resource alias must be a lowercase portable ID")
        if not isinstance(path, str) or "\0" in path or "\n" in path or not Path(path).is_absolute():
            raise HarnessiaError(f"{manifest}: resource alias '{name}' requires an absolute target path")
        targets[name] = Path(path)
    return targets


def _unique_targets(targets: dict[str, Path], manifest: Path) -> None:
    if len(set(targets.values())) != len(targets):
        raise HarnessiaError(f"{manifest}: multiple resource aliases for the same target")


def load_link_policy(instance: InstanceLayout) -> LinkPolicy:
    manifest = instance.directory / MANIFEST_NAME
    if not manifest.exists() and not manifest.is_symlink():
        return LinkPolicy(DEFAULT_WORKING_LINKS, {}, {})
    if manifest.is_symlink() or not manifest.is_file():
        raise HarnessiaError(f"{manifest}: working link manifest must be a regular file")
    try:
        data = yaml.safe_load(manifest.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, yaml.YAMLError) as error:
        raise HarnessiaError(f"{manifest}: cannot read working link manifest: {error}") from error
    required = {"version", "names"}
    optional = {"resource_aliases", "space_resource_aliases"}
    if not isinstance(data, dict) or not required <= data.keys() <= required | optional:
        raise HarnessiaError(f"{manifest}: expected version, names and optional resource_aliases or space_resource_aliases")
    if type(data["version"]) is not int or data["version"] != 1:
        raise HarnessiaError(f"{manifest}: version must be the integer 1")
    if not isinstance(data["names"], list):
        raise HarnessiaError(f"{manifest}: names must be a list")

    names = list(DEFAULT_WORKING_LINKS)
    for index, name in enumerate(data["names"]):
        if not isinstance(name, str) or not PORTABLE_ID.fullmatch(name):
            raise HarnessiaError(f"{manifest}: names[{index}] must be a lowercase portable ID")
        if name in RESERVED_NAMES or name in names:
            raise HarnessiaError(f"{manifest}: duplicate or reserved working link name '{name}'")
        names.append(name)
    aliases = _aliases(data.get("resource_aliases", {}), manifest, "resource_aliases")
    _unique_targets(aliases, manifest)
    scoped = data.get("space_resource_aliases", {})
    if not isinstance(scoped, dict):
        raise HarnessiaError(f"{manifest}: space_resource_aliases must map Space IDs to alias maps")
    aliases_by_space = {}
    for space_id, raw in scoped.items():
        if not isinstance(space_id, str) or not PORTABLE_ID.fullmatch(space_id):
            raise HarnessiaError(f"{manifest}: expected a lowercase portable Space ID")
        effective = aliases | _aliases(raw, manifest, f"space_resource_aliases.{space_id}")
        _unique_targets(effective, manifest)
        aliases_by_space[space_id] = effective
    return LinkPolicy(tuple(names), aliases, aliases_by_space)


def load_working_link_names(instance: InstanceLayout) -> tuple[str, ...]:
    return load_link_policy(instance).root_names


def _resolve_link(link: Path, space: Path) -> WorkingLink:
    if not link.is_symlink():
        raise HarnessiaError(f"{link}: {link.name} must be a symbolic link")
    try:
        target = link.resolve(strict=True)
    except (OSError, RuntimeError) as error:
        raise HarnessiaError(
            f"{link}: {link.name} link is broken or cannot be resolved"
        ) from error
    if not target.is_dir():
        raise HarnessiaError(f"{link}: {link.name} must resolve to a directory")
    if target.is_relative_to(space.resolve()):
        raise HarnessiaError(f"{link}: {link.name} must resolve outside the Space directory")
    return WorkingLink(link, target)


def resolve_working_links(definition: SpaceDefinition) -> tuple[WorkingLink, ...]:
    space = definition.directory
    legacy = space / "sources"
    if legacy.exists() or legacy.is_symlink():
        raise HarnessiaError(f"{legacy}: migrate Space sources to resources/ before preparation")
    projects = space / "projects"
    if projects.is_symlink() or (projects.exists() and not projects.is_dir()):
        raise HarnessiaError(f"{projects}: projects must be a regular directory; place external links in resources/")
    if projects.is_dir():
        for entry in projects.iterdir():
            if entry.is_symlink():
                raise HarnessiaError(f"{entry}: move project links to resources/ using the target directory name")

    links = []
    # Keep the original root-level bindings compatible during local migrations.
    policy = load_link_policy(definition.instance)
    for name in policy.root_names:
        link = definition.directory / name
        if link.exists() or link.is_symlink():
            links.append(_resolve_link(link, definition.directory))

    resources = space / "resources"
    if resources.is_symlink() or (resources.exists() and not resources.is_dir()):
        raise HarnessiaError(f"{resources}: Space resources must be a regular directory")
    if resources.is_dir():
        for link in sorted(resources.iterdir()):
            if link.name == ".DS_Store" and link.is_file() and not link.is_symlink():
                continue
            binding = _resolve_link(link, space)
            expected = policy.resource_name(binding.target, definition.id)
            if link.name != expected:
                raise HarnessiaError(f"{link}: resource name must match target directory or configured alias '{expected}'")
            links.append(binding)
    return tuple(links)
