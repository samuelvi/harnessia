import os
from pathlib import Path

from .space import HarnessiaError, SpaceDefinition


MAX_MEMORY_BYTES = 32 * 1024


def _optional_regular(path: Path, label: str) -> bool:
    if not path.exists() and not path.is_symlink():
        return False
    if not path.is_file() or path.is_symlink():
        raise HarnessiaError(f"{path}: {label} must be a maintained regular file")
    return True


def _relative(path: Path, directory: Path) -> Path:
    return Path(os.path.relpath(path, directory))


def resolve_context_paths(definition: SpaceDefinition) -> tuple[Path, ...]:
    """Resolve layered policy from general to specific, then supporting memory."""
    ordered: list[Path] = []
    layers = (
        ("Core", definition.core.directory, True),
        ("Instance", definition.instance.directory, False),
        ("Space", definition.directory, True),
    )
    for label, directory, required in layers:
        for name in ("SOUL.md", "INSTRUCTIONS.md"):
            path = directory / name
            if _optional_regular(path, f"{label} {name}"):
                ordered.append(_relative(path, definition.directory))
            elif required:
                raise HarnessiaError(
                    f"{path}: {label} {name} must be a maintained regular file"
                )

    memory = definition.directory / "MEMORY.md"
    if _optional_regular(memory, "MEMORY.md"):
        if memory.stat().st_size > MAX_MEMORY_BYTES:
            raise HarnessiaError(f"{memory}: MEMORY.md must not exceed 32 KiB")
        ordered.append(Path("MEMORY.md"))
    return tuple(ordered)
