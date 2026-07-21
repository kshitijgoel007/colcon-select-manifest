# colcon_select_manifest/select_manifest.py
from pathlib import Path
from typing import Optional, Set
from colcon_core.package_discovery import PackageDiscoveryExtensionPoint
from colcon_core.package_identification import (
    identify,
    get_package_identification_extensions,
    IgnoreLocationException,
)
from colcon_core.plugin_system import satisfies_version


class SelectManifestDiscovery(PackageDiscoveryExtensionPoint):
    """
    Discovery-time filter: return only packages matching --select-manifest.
      - ros:     directories containing package.xml
      - generic: directories containing colcon.pkg
      - all:     no filtering (let stock discovery run)
    """

    def __init__(self):
        super().__init__()
        satisfies_version(
            PackageDiscoveryExtensionPoint.EXTENSION_POINT_VERSION, "^1.0"
        )
        self._mode: Optional[str] = None

    # accept with_default / future kwargs from newer colcon-core
    def add_arguments(self, *, parser, with_default: bool = True, **_):
        # colcon passes an argument group here, not the parser itself, so add
        # the argument directly: argparse forbids nesting argument groups
        parser.add_argument(
            "--select-manifest",
            choices=["ros", "generic", "all"],
            default=None,
            help="Filter discovery: ros=has package.xml; generic=has colcon.pkg; all=no filter.",
        )

    def prepare_arguments(self, *, args):
        # argparse converts '--select-manifest' to 'select_manifest'
        self._mode = getattr(args, "select_manifest", None)

    # REQUIRED: tells colcon whether to invoke discover()
    def has_parameters(self, *, args) -> bool:
        mode = getattr(args, "select_manifest", None)
        return bool(mode) and mode != "all"

    # Return a SET of package DESCRIPTORS; accept args/**kwargs for version tolerance
    def discover(self, *, recursive_categories=None, args=None, **_):
        # Determine mode (stored vs incoming args)
        mode = (
            self._mode
            if self._mode is not None
            else (getattr(args, "select_manifest", None) if args else None)
        )

        # If something is odd, be strict: when we’re invoked, ALWAYS return a set
        if not mode or mode == "all":
            return set()

        # Prefer ./src/*, else direct children of CWD
        ws = Path().resolve()
        search_root = ws / "src" if (ws / "src").is_dir() else ws
        candidates = [p for p in search_root.iterdir() if p.is_dir()]

        want_ros = mode == "ros"
        want_generic = mode == "generic"

        # Pre-filter by manifest presence
        selected: Set[Path] = set()
        for p in candidates:
            has_pkgxml = (p / "package.xml").exists()
            has_colconpkg = (p / "colcon.pkg").exists()
            if want_ros and has_pkgxml:
                selected.add(p)
            elif want_generic and has_colconpkg:
                selected.add(p)

        # Identify -> descriptors (path, name, type / PackageDescriptor)
        exts = get_package_identification_extensions()
        descriptors = set()
        for path in sorted(selected):
            try:
                desc = identify(path=path, extensions=exts)
            except IgnoreLocationException:
                # COLCON_IGNORE / ambiguous identification: skip this path
                # instead of aborting the whole discovery run
                continue
            if desc:
                descriptors.add(desc)

        # MUST be a set (even if empty)
        return descriptors
