"""Shared fixtures for the colcon-select-manifest test suite."""
import argparse
from pathlib import Path

import pytest

from colcon_select_manifest.select_manifest import SelectManifestDiscovery

PACKAGE_XML = """<?xml version="1.0"?>
<package format="3">
  <name>{name}</name>
  <version>0.0.0</version>
  <description>test fixture</description>
  <maintainer email="test@example.com">test</maintainer>
  <license>Apache-2.0</license>
  <export><build_type>{build_type}</build_type></export>
</package>
"""


def make_ros_package(parent: Path, name: str, *, build_type='ament_cmake') -> Path:
    """Create a directory holding a valid ROS ``package.xml``."""
    path = parent / name
    path.mkdir(parents=True, exist_ok=True)
    (path / 'package.xml').write_text(
        PACKAGE_XML.format(name=name, build_type=build_type))
    return path


def make_generic_package(parent: Path, name: str, *, type_='python') -> Path:
    """Create a directory holding a ``colcon.pkg`` that identifies a package."""
    path = parent / name
    path.mkdir(parents=True, exist_ok=True)
    (path / 'colcon.pkg').write_text(
        '{{"name": "{name}", "type": "{type_}"}}\n'.format(
            name=name, type_=type_))
    return path


def make_plain_directory(parent: Path, name: str) -> Path:
    """Create a directory without any manifest colcon can identify."""
    path = parent / name
    path.mkdir(parents=True, exist_ok=True)
    (path / 'README.md').write_text('not a package\n')
    return path


@pytest.fixture
def workspace(tmp_path, monkeypatch):
    """An empty workspace directory which is also the current working dir."""
    monkeypatch.chdir(tmp_path)
    return tmp_path


@pytest.fixture
def extension():
    """A freshly instantiated discovery extension."""
    return SelectManifestDiscovery()


@pytest.fixture
def parser():
    """A parser with the extension's arguments registered."""
    parser = argparse.ArgumentParser()
    SelectManifestDiscovery().add_arguments(parser=parser)
    return parser


def names(descriptors):
    """Sorted package names of a set of package descriptors."""
    return sorted(desc.name for desc in descriptors)
