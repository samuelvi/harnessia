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

    def resource_name(self, target: Path) -> str:
        for name, directory in self.aliases.items():
            if target == directory:
                return name
        if target.name in self.aliases:
            raise HarnessiaError(f"{target}: resource name '{target.name}' is reserved for another target")
        return target.name


def load_link_policy(instance: InstanceLayout) -> LinkPolicy:
    manifest = instance.directory / MANIFEST_NAME
    if not manifest.exists() and not manifest.is_symlink():
        return LinkPolicy(DEFAULT_WORKING_LINKS, {})
    if manifest.is_symlink() or not manifest.is_file():
        raise HarnessiaError(f"{manifest}: working link manifest must be a regular file")
    try:
        data = yaml.safe_load(manifest.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, yaml.YAMLError) as error:
        raise HarnessiaError(f"{manifest}: cannot read working link manifest: {error}") from error
    required = {"version", "names"}
    if not isinstance(data, dict) or not required <= data.keys() <= required | {"resource_aliases"}:
        raise HarnessiaError(f"{manifest}: expected version, names and optional resource_aliases")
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
    aliases = data.get("resource_aliases", {})
    if not isinstance(aliases, dict):
        raise HarnessiaError(f"{manifest}: resource_aliases must map names to absolute target paths")
    targets = {}
    for name, raw in aliases.items():
        if not isinstance(name, str) or not PORTABLE_ID.fullmatch(name):
            raise HarnessiaError(f"{manifest}: resource alias must be a lowercase portable ID")
        if not isinstance(raw, str) or "\0" in raw or "\n" in raw or not Path(raw).is_absolute():
            raise HarnessiaError(f"{manifest}: resource alias '{name}' requires an absolute target path")
        target = Path(raw)
        if target in targets.values():
            raise HarnessiaError(f"{manifest}: multiple resource aliases for '{target}'")
        targets[name] = target
    return LinkPolicy(tuple(names), targets)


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
            expected = policy.resource_name(binding.target)
            if link.name != expected:
                raise HarnessiaError(f"{link}: resource name must match target directory or configured alias '{expected}'")
            links.append(binding)
    return tuple(links)
