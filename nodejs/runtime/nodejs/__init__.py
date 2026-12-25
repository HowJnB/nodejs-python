import os
from importlib import metadata
from pathlib import Path

##---------------------------------------------------------

OS_SPECS = ("bin/node", "lib") if os.name != 'nt' else ("node.exe", "")
ROOT_DIR = Path(__file__).parent.resolve()
NODE_DIR = ROOT_DIR / "nodejs"
NODE_BIN = NODE_DIR / OS_SPECS[0]
MODS_DIR = NODE_DIR / OS_SPECS[1] / "node_modules/npm/bin"
MAIN_PKG = __name__.split(".")[0]
PKG_DIST = DISTRIB = metadata.packages_distributions()[MAIN_PKG][0]
NDJS_VER = VERSION = metadata.version(PKG_DIST)
