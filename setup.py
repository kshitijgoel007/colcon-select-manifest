from setuptools import setup, find_packages

setup(
    name="colcon-select-manifest",
    version="0.2.2",
    description="Filter discovery by manifest kind: --select-manifest {ros,generic,all}",
    packages=find_packages(exclude=["tests", "tests.*"]),
    install_requires=["colcon-core>=0.16"],
    extras_require={"test": ["pytest"]},
    entry_points={
        "colcon_core.package_discovery": [
            "select_manifest = colcon_select_manifest.select_manifest:SelectManifestDiscovery"
        ],
    },
)
