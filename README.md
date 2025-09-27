# colcon-select-manifest

A `colcon` extension to filter package discovery based on the type of manifest file present.

## Description

This extension allows users to selectively discover and process packages in a `colcon` workspace based on their manifest file. It is useful in mixed workspaces where you might want to build or test only ROS packages or only generic `colcon` packages.

The extension adds the `--select-manifest` argument to `colcon` commands (e.g., `build`, `test`, `list`). When used, it filters the packages that `colcon` will operate on.

The discovery process prioritizes packages located in the `./src` directory. If this directory does not exist, it will search for packages in the current working directory.

## Installation

```bash
pip install git+https://github.com/kshitijgoel007/colcon-select-manifest.git
```

## Usage

Use the `--select-manifest` flag with any `colcon` command that performs package discovery.

### Arguments

*   `--select-manifest ros`: Discovers only packages that contain a `package.xml` file.
*   `--select-manifest generic`: Discovers only packages that contain a `colcon.pkg` file.
*   `--select-manifest all`: Disables this extension's filtering, allowing `colcon`'s default discovery mechanism to run.

### Examples

Consider a workspace with the following structure:

```
.
└── src/
    ├── ros_package_one/
    │   └── package.xml
    ├── ros_package_two/
    │   └── package.xml
    └── generic_package/
        └── colcon.pkg
```

#### Default Discovery

Running a `colcon` command without the flag will discover all packages.

```bash
colcon list
```
Output:
```
generic_package
ros_package_one
ros_package_two
```

#### Filter for ROS Packages

To operate only on ROS packages, use `--select-manifest ros`.

```bash
colcon list --select-manifest ros
```
Output:
```
ros_package_one
ros_package_two
```

#### Filter for Generic Packages

To operate only on generic packages, use `--select-manifest generic`.

```bash
colcon list --select-manifest generic
```
Output:
```
generic_package
```
