"""Tests that the extension plugs into colcon-core as advertised."""
from importlib.metadata import entry_points

import pytest
from colcon_core.package_discovery import PackageDiscoveryExtensionPoint
from colcon_core.plugin_system import satisfies_version

from colcon_select_manifest.select_manifest import SelectManifestDiscovery

ENTRY_POINT_GROUP = 'colcon_core.package_discovery'


def test_extension_is_a_package_discovery_extension():
    assert issubclass(SelectManifestDiscovery, PackageDiscoveryExtensionPoint)


def test_instantiation_accepts_the_installed_extension_point_version():
    # instantiating raises if colcon-core moved to an incompatible interface
    # version, which is how a broken plugin surfaces on a new ROS distro
    SelectManifestDiscovery()


def test_declared_version_range_covers_colcon_core():
    satisfies_version(
        PackageDiscoveryExtensionPoint.EXTENSION_POINT_VERSION, '^1.0')


def test_extension_implements_the_full_interface():
    for method in ('add_arguments', 'discover', 'has_parameters'):
        assert callable(getattr(SelectManifestDiscovery, method))


def test_entry_point_is_registered_and_loadable():
    matches = [
        ep for ep in entry_points(group=ENTRY_POINT_GROUP)
        if ep.name == 'select_manifest']
    if not matches:
        pytest.skip('colcon-select-manifest is not installed in this env')
    assert matches[0].load() is SelectManifestDiscovery


def test_colcon_can_register_the_argument():
    # regression: add_arguments() used to create a nested argument group,
    # which argparse rejects, so colcon swallowed the extension and then
    # failed with 'unrecognized arguments: --select-manifest'
    import argparse

    from colcon_core.package_discovery import \
        add_package_discovery_arguments

    parser = argparse.ArgumentParser()
    add_package_discovery_arguments(parser)
    assert parser.parse_args(
        ['--select-manifest', 'all']).select_manifest == 'all'


def test_extension_is_instantiated_by_colcon():
    from colcon_core.package_discovery import \
        get_package_discovery_extensions
    matches = [
        ep for ep in entry_points(group=ENTRY_POINT_GROUP)
        if ep.name == 'select_manifest']
    if not matches:
        pytest.skip('colcon-select-manifest is not installed in this env')
    extensions = get_package_discovery_extensions()
    assert any(
        isinstance(ext, SelectManifestDiscovery)
        for ext in extensions.values())
