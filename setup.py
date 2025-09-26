from setuptools import setup, find_packages

setup(
    name="colcon-select-manifest",
    version="0.2.2",
    description="Filter discovery by manifest kind: --select-manifest {ros,generic,all}",
    packages=find_packages(),
    install_requires=["colcon-core>=0.16"],
    entry_points={
        "colcon_core.package_discovery": [
            "select_manifest = colcon_select_manifest.select_manifest:SelectManifestDiscovery"
        ],
    },
)
