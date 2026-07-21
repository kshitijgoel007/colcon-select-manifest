"""Tests for the discovery behaviour of the ``--select-manifest`` filter."""
import argparse

import pytest
from colcon_core.package_descriptor import PackageDescriptor

from conftest import make_generic_package
from conftest import make_plain_directory
from conftest import make_ros_package
from conftest import names


@pytest.fixture
def mixed_src(workspace):
    """A workspace with ROS, generic and non-package directories under src."""
    src = workspace / 'src'
    make_ros_package(src, 'ros_one')
    make_ros_package(src, 'ros_two')
    make_generic_package(src, 'generic_one')
    make_plain_directory(src, 'not_a_package')
    (src / 'stray_file.txt').write_text('ignored\n')
    return src


def discover(extension, mode, **kwargs):
    extension.prepare_arguments(args=argparse.Namespace(select_manifest=mode))
    return extension.discover(args=argparse.Namespace(select_manifest=mode), **kwargs)


def test_ros_mode_returns_only_package_xml_packages(extension, mixed_src):
    assert names(discover(extension, 'ros')) == ['ros_one', 'ros_two']


def test_generic_mode_returns_only_colcon_pkg_packages(extension, mixed_src):
    assert names(discover(extension, 'generic')) == ['generic_one']


def test_result_is_a_set_of_package_descriptors(extension, mixed_src):
    result = discover(extension, 'ros')
    assert isinstance(result, set)
    assert all(isinstance(desc, PackageDescriptor) for desc in result)


def test_descriptors_carry_the_identified_type(extension, mixed_src):
    types = {desc.name: desc.type for desc in discover(extension, 'ros')}
    assert types == {'ros_one': 'ros.ament_cmake', 'ros_two': 'ros.ament_cmake'}


@pytest.mark.parametrize('mode', ['all', None])
def test_disabled_modes_return_an_empty_set(extension, mixed_src, mode):
    result = discover(extension, mode)
    assert result == set()
    assert isinstance(result, set)


def test_no_matches_returns_an_empty_set(extension, workspace):
    make_generic_package(workspace / 'src', 'generic_only')
    result = discover(extension, 'ros')
    assert result == set()
    assert isinstance(result, set)


def test_empty_workspace_returns_an_empty_set(extension, workspace):
    (workspace / 'src').mkdir()
    assert discover(extension, 'ros') == set()


def test_falls_back_to_cwd_when_src_is_missing(extension, workspace):
    make_ros_package(workspace, 'top_level_ros')
    make_generic_package(workspace, 'top_level_generic')
    assert names(discover(extension, 'ros')) == ['top_level_ros']
    assert names(discover(extension, 'generic')) == ['top_level_generic']


def test_src_takes_precedence_over_cwd(extension, workspace):
    make_ros_package(workspace, 'top_level_ros')
    make_ros_package(workspace / 'src', 'src_ros')
    assert names(discover(extension, 'ros')) == ['src_ros']


def test_a_file_named_src_does_not_shadow_the_cwd(extension, workspace):
    (workspace / 'src').write_text('not a directory\n')
    make_ros_package(workspace, 'top_level_ros')
    assert names(discover(extension, 'ros')) == ['top_level_ros']


def test_package_with_both_manifests_matches_either_mode(extension, workspace):
    src = workspace / 'src'
    path = make_ros_package(src, 'hybrid')
    (path / 'colcon.pkg').write_text('{"name": "hybrid"}\n')
    assert names(discover(extension, 'ros')) == ['hybrid']
    assert names(discover(extension, 'generic')) == ['hybrid']


def test_unidentifiable_manifest_is_dropped(extension, workspace):
    src = workspace / 'src'
    # a colcon.pkg without a type does not identify a package, so colcon
    # cannot build a descriptor for it
    incomplete = src / 'incomplete'
    incomplete.mkdir(parents=True)
    (incomplete / 'colcon.pkg').write_text('{"name": "incomplete"}\n')
    make_generic_package(src, 'complete')
    assert names(discover(extension, 'generic')) == ['complete']


def test_colcon_ignore_marker_skips_the_package(extension, workspace):
    src = workspace / 'src'
    ignored = make_ros_package(src, 'ignored')
    (ignored / 'COLCON_IGNORE').touch()
    make_ros_package(src, 'kept')
    assert names(discover(extension, 'ros')) == ['kept']


def test_discovery_is_not_recursive(extension, workspace):
    src = workspace / 'src'
    make_ros_package(src, 'top')
    make_ros_package(src / 'vendor', 'nested')
    assert names(discover(extension, 'ros')) == ['top']


def test_mode_is_read_from_args_when_prepare_arguments_was_skipped(
    extension, mixed_src
):
    args = argparse.Namespace(select_manifest='ros')
    assert names(extension.discover(args=args)) == ['ros_one', 'ros_two']


def test_prepared_mode_wins_over_incoming_args(extension, mixed_src):
    extension.prepare_arguments(args=argparse.Namespace(select_manifest='generic'))
    result = extension.discover(args=argparse.Namespace(select_manifest='ros'))
    assert names(result) == ['generic_one']


def test_discover_without_any_arguments(extension, mixed_src):
    assert extension.discover() == set()


def test_discover_tolerates_extra_keyword_arguments(extension, mixed_src):
    result = discover(
        extension, 'ros', recursive_categories={'test'}, future_kwarg=object())
    assert names(result) == ['ros_one', 'ros_two']
