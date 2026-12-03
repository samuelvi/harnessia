from dataclasses import dataclass
from pathlib import Path
import re


INSTANCE_ID = re.compile(r"^[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*$")


@dataclass(frozen=True)
class CoreLayout:
    directory: Path

    @classmethod
    def at(cls, directory: Path) -> "CoreLayout":
        return cls(directory.resolve())

    @property
    def local_state(self) -> Path:
        return self.directory / ".harnessia"

    @property
    def logs(self) -> Path:
        return self.directory / "logs"

    @property
    def repositories(self) -> Path:
        return self.directory / "repositories"

    @property
    def repository_manifest(self) -> Path:
        return self.directory / "REPOSITORIES.yaml"


@dataclass(frozen=True)
class InstanceLayout:
    id: str
    directory: Path
    spaces: Path

    @classmethod
    def at(cls, instance_id: str, directory: Path) -> "InstanceLayout":
        resolved = directory.resolve()
        return cls(id=instance_id, directory=resolved, spaces=resolved / "spaces")

    @property
    def repositories(self) -> Path:
        return self.directory / "repositories"

    @property
    def repository_manifest(self) -> Path:
        return self.directory / "REPOSITORIES.yaml"

    @property
    def local_state(self) -> Path:
        return self.directory / ".harnessia"
