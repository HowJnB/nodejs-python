Node.js Python Standard CLI
===========================

[nodejs-python-stdcli][pypi] is an optional dependency package of [nodejs-python][pypi] and should not be installed directly.

Instead, install the main package [nodejs-python][pypi] with the `[stdcli]` extra. This adds the `node`, `npm`, `npx` and `corepack` standard entry-points to your environment's executable path:

```shell
pip install "nodejs-python[stdcli]"
```

These entry points are omitted by default to prevent naming conflicts with unrelated [Node.js][nodejs] installations.

Note: The CLI commands can also be invoked using their suffixed aliases `node.run`, `npm.run`, `npx.run` and `corepack.run`, which are always available at the command line, regardless of whether the `[stdcli]` extra is installed.

## Project links

- [[nodejs]] - <https://nodejs.org>
- [[pypi]] - <https://pypi.org/project/nodejs-python>
- [[github]] - <https://github.com/howjnb/nodejs-python>

[nodejs]: https://nodejs.org
[pypi]: https://pypi.org/project/nodejs-python
[github]: https://github.com/howjnb/nodejs-python
