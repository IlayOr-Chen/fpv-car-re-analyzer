"""Baseline tests verifying repository structure and package imports."""

import importlib
from pathlib import Path
from typing import Final

import pytest

PROJECT_ROOT: Final[Path] = Path(__file__).resolve().parent.parent

REQUIRED_DIRECTORIES: Final[tuple[str, ...]] = (
    "src",
    "src/transport",
    "src/protocol",
    "src/controller",
    "src/video",
    "src/security",
    "src/ui",
    "docs",
    "captures",
    "tests",
)

REQUIRED_PACKAGES: Final[tuple[str, ...]] = (
    "src",
    "src.transport",
    "src.protocol",
    "src.controller",
    "src.video",
    "src.security",
    "src.ui",
)


@pytest.mark.unit
@pytest.mark.parametrize("relative_dir", REQUIRED_DIRECTORIES)
def test_required_directories_exist(relative_dir: str) -> None:
    """Verify that every planned project directory exists at the repository root.

    Args:
        relative_dir: Directory path relative to the repository root.

    Returns:
        None.
    """
    target_path: Path = PROJECT_ROOT / relative_dir
    assert target_path.is_dir(), f"Expected directory missing: {target_path}"


@pytest.mark.unit
@pytest.mark.parametrize("package_name", REQUIRED_PACKAGES)
def test_packages_are_importable(package_name: str) -> None:
    """Verify that each top-level and domain package imports cleanly.

    Args:
        package_name: Dotted Python package path to import.

    Returns:
        None.
    """
    module = importlib.import_module(package_name)
    assert module.__doc__, f"Package {package_name} is missing a module docstring"
