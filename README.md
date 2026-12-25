Node.js Python
==============

[Node.js][nodejs] is an open-source, cross-platform JavaScript runtime environment that lets developers create servers, web apps, command line tools and scripts. 

The [nodejs-python][pypi] package provides [Node.js][nodejs] as both standalone [CLI tools](#command-line-usage) (`node`, `npm`, `npx`, `corepack`) and lightweight, importable [Python modules](#python-api-usage).

**Note: [nodejs-python][pypi] is an unofficial distribution of [Node.js][nodejs] for the Python ecosystem.**

On first launch, the runtime automatically _fetches_ required platform-specific components exclusively from the official [Node.js][nodejs] distribution channels listed below:

* Node.js official releases: <https://nodejs.org/download/release/>
* Node.js special builds: <https://unofficial-builds.nodejs.org/download/release/>

## Installation

Use the `[stdcli]` extra to install the latest release of [Node.js][nodejs] and then stage the standard entry-points (`node`, `npm`, `npx`, `corepack`) into the environment's executable path:

```shell
pip install "nodejs-python[stdcli]"
```

Note: A third-party installation of [Node.js][nodejs] can cause naming conflicts with the standard entry-points. The interfering installation must be uninstalled first before proceeding.

### Conflict-free installation

Alternatively, install [nodejs-python][pypi] without the `[stdcli]` extra to avoid exposing the standard entry-points altogether:

```shell
pip install nodejs-python
```

Then, invoke the CLI commands using their suffixed aliases (`node.run`, `npm.run`, `npx.run`, `corepack.run`) instead, which are always available at the command line, regardless of whether the `[stdcli]` extra is installed.

### Installing a specific Node.js version

To target a specific release of [Node.js][nodejs] (e.g., `Node.js v24.19.0`):

```shell
pip install "nodejs-python[stdcli]==24.19.0"
# Or
pip install nodejs-python==24.19.0
```

## Command Line Usage

There are 3 ways to run [Node.js][nodejs] and its tools directly from the command line:

1)  Invoke the standard entry-points (only if installed with `[stdcli]`):
    ```shell
    node
    npm
    npx
    corepack
    ```

2)  Invoke the suffixed entry-points (always available):
    ```shell
    node.run
    npm.run
    npx.run
    corepack.run
    ```

3)  Invoke the commands via the python interpreter (always available):
    ```shell
    python -m nodejs.node
    # Or
    python -m nodejs

    python -m nodejs.npm
    python -m nodejs.npx
    python -m nodejs.corepack
    ```

## Python API Usage

In addition to the CLI, [nodejs-python][pypi] offers a lightweight Python API (via the `nodejs` module) for executing [Node.js][nodejs] commands directly inside Python applications.

Each command resides in its own submodule (`nodejs.node`, `nodejs.npm`, `nodejs.npx`, `nodejs.corepack`) which provides two execution modes: `exec()` and `open()`. 

Use `exec()` to run the command and wait for completion. It wraps [`subprocess.run`](https://docs.python.org/3/library/subprocess.html#subprocess.run) internally (passing through all keyword arguments) and returns a [`CompletedProcess`](https://docs.python.org/3/library/subprocess.html#subprocess.CompletedProcess) object (with exit code and standard output/error streams):

```python
from nodejs import node, npm, npx, corepack

exitc = node.exec(['script.js', 'arg', ...], **kwargs).returncode
exitc = npm.exec(['command', 'arg', ...], **kwargs).returncode
exitc = npx.exec(['command', 'arg', ...], **kwargs).returncode
exitc = corepack.exec(['command', 'arg', ...], **kwargs).returncode
```

Use `open()` for more control over the execution of the command. It creates a [`subprocess.Popen`](https://docs.python.org/3/library/subprocess.html#subprocess.Popen) object (passing through all keyword arguments) and returns it to the script for monitoring and managing the process's lifecycle.

```python
from nodejs import node, npm, npx, corepack

popen = node.open(['script.js', 'arg', ...], **kwargs)
popen = npm.open(['command', 'arg', ...], **kwargs)
popen = npx.open(['command', 'arg', ...], **kwargs)
popen = corepack.open(['command', 'arg', ...], **kwargs)
```

The `nodejs` module also provides a few convenient attributes:

* `nodejs.VERSION`: the version of [Node.js][nodejs] that is installed.
* `nodejs.ROOTDIR`: Path to the [Node.js][nodejs] installation directory.
* `nodejs.BINPATH`: Path to the platform-specific `node` executable.

## Project links

- [[nodejs]] - <https://nodejs.org>
- [[pypi]] - <https://pypi.org/project/nodejs-python>
- [[github]] - <https://github.com/howjnb/nodejs-python>

[nodejs]: https://nodejs.org
[pypi]: https://pypi.org/project/nodejs-python
[github]: https://github.com/howjnb/nodejs-python
