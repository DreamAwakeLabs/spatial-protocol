from __future__ import annotations

from importlib.resources import files
from pathlib import Path
from typing import Protocol


class ResourceNode(Protocol):
    @property
    def name(self) -> str: ...

    def is_dir(self) -> bool: ...

    def is_file(self) -> bool: ...

    def iterdir(self): ...

    def joinpath(self, *descendants: str): ...

    def read_text(self, encoding: str = "utf-8") -> str: ...


def resource_directory(name: str) -> ResourceNode:
    bundled = files("dasp").joinpath(name)
    if bundled.is_dir():
        return bundled

    repository_root = Path(__file__).resolve().parents[4]
    source = repository_root / name
    if source.is_dir():
        return source

    raise FileNotFoundError(f"DASP resource directory is unavailable: {name}")


def resource_file(directory: str, name: str) -> ResourceNode:
    resource = resource_directory(directory).joinpath(name)
    if not resource.is_file():
        raise FileNotFoundError(f"DASP resource file is unavailable: {directory}/{name}")
    return resource
