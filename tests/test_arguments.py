"""Tests for argument registration and the discovery opt-in predicate."""
import argparse

import pytest

from colcon_select_manifest.select_manifest import SelectManifestDiscovery


@pytest.mark.parametrize('mode', ['ros', 'generic', 'all'])
def test_add_arguments_accepts_every_mode(parser, mode):
    args = parser.parse_args(['--select-manifest', mode])
    assert args.select_manifest == mode


def test_select_manifest_defaults_to_none(parser):
    assert parser.parse_args([]).select_manifest is None


def test_unknown_mode_is_rejected(parser):
    with pytest.raises(SystemExit):
        parser.parse_args(['--select-manifest', 'cargo'])


def test_add_arguments_tolerates_extra_keyword_arguments():
    # newer colcon-core versions pass additional keywords; the extension must
    # not break when they show up
    parser = argparse.ArgumentParser()
    SelectManifestDiscovery().add_arguments(
        parser=parser, with_default=False, some_future_kwarg=object())
    assert parser.parse_args(['--select-manifest', 'ros']).select_manifest == 'ros'


def test_add_arguments_works_on_an_argument_group():
    # colcon passes an argument group as `parser`, and argparse refuses to
    # nest argument groups
    parser = argparse.ArgumentParser()
    group = parser.add_argument_group('Discovery arguments')
    SelectManifestDiscovery().add_arguments(parser=group, with_default=True)
    assert parser.parse_args(['--select-manifest', 'all']).select_manifest == 'all'


def test_prepare_arguments_stores_the_mode(extension):
    extension.prepare_arguments(args=argparse.Namespace(select_manifest='ros'))
    assert extension._mode == 'ros'


def test_prepare_arguments_without_the_attribute(extension):
    extension.prepare_arguments(args=argparse.Namespace())
    assert extension._mode is None


@pytest.mark.parametrize(
    'mode, expected', [
        ('ros', True),
        ('generic', True),
        ('all', False),
        (None, False),
    ])
def test_has_parameters(extension, mode, expected):
    args = argparse.Namespace(select_manifest=mode)
    assert extension.has_parameters(args=args) is expected


def test_has_parameters_without_the_attribute(extension):
    assert extension.has_parameters(args=argparse.Namespace()) is False
