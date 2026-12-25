# SPDX-FileCopyrightText: 2026 Howard JnB <howjnb@gmail.com>
# SPDX-License-Identifier: MIT

import os
import sys
from typing import Iterable
from pathlib import Path
from importlib import metadata, import_module

##---------------------------------------------------------
## Intercept package specific CLI switch
PKG_ARGS = "--flags"
for arg in sys.argv[1:]:
    if arg.startswith(PKG_ARGS+"="):
        for opt in arg[1+len(PKG_ARGS):].split(","):
            if opt : os.environ[f"-{opt}-"] = "1"
    elif arg != PKG_ARGS:
        continue
    sys.argv.remove(arg)

##---------------------------------------------------------

CMD_ARGS = Iterable[str | Path]
NDJS_PKG = "nodejs_python_runtime"
MAIN_PKG = __name__.split(".")[0]
PKG_DIST = DISTRIB = metadata.packages_distributions()[MAIN_PKG][0]
THIS_VER = VERSION = metadata.version(PKG_DIST)
LOG_FRMT = (
    ">>> {}" if "-no-color-" in os.environ else "\033[90m>>> {}\033[0m"
)

##---------------------------------------------------------

def log(msg, verbose = False):
    if ("-quiet-" not in os.environ and not verbose \
    or ("-verbose-" in os.environ or "-more-verbose-" in os.environ)):
        print(LOG_FRMT.format(msg), file=sys.stderr, flush=True)

##---------------------------------------------------------
## Re/Install embedded Node.js distribution package if not installed
## already or in the case there is a version mismatch.
try:
    try:
        if "-install-" in os.environ \
        or "-wipeout-" in os.environ:
            raise ModuleNotFoundError("Re-installing...")
        #---o
        runtime = import_module(NDJS_PKG)
        #----
        if VERSION != runtime.VERSION:
            raise ModuleNotFoundError("Re-installing...")
        #---o
    except ModuleNotFoundError:
        #----
        import shutil
        import build
        import build.env
        import sysconfig
        import installer
        import installer.destinations
        import installer.sources
        import installer.utils
        #----
        # activate color escape sequences for Windows console
        if "-no-color-" not in os.environ and os.name == "nt":
            os.system("color")
        #---o
        sys_dirs = sysconfig.get_paths()
        #----
        # Uninstall any existing distribution packages
        dist_lst = metadata.Distribution.discover(
            name=NDJS_PKG,
            path=[sys_dirs["purelib"], sys_dirs["platlib"]]
        )   #
        #---o
        for cur_dist in dist_lst:
            #----
            if not cur_dist.files:
                continue
            #---o
            log(f"Uninstalling distribution package {cur_dist.version}...")
            #----
            # Resolve all file paths found in RECORD metadata and all 
            # Resolve top-level system directories to avoid deleting
            file_lst = [
                cur_dist.locate_file(f) for f in cur_dist.files or []
            ]   #
            skip_lst = {
                Path(dir).resolve() for dir in (sys_dirs.values())
            }   #
            #---o
            # Safely remove all tracked files and directories
            for cur_file in file_lst:
                if cur_file.exists():
                    cur_path = cur_file = Path(str(cur_file)).resolve()
                    # Locate and remove top-most package dir/file
                    while (dir := cur_path.parent) not in skip_lst \
                      and (dir != cur_path):
                        cur_path = dir
                    if cur_path.is_file() \
                    or cur_path == cur_path.parent:
                        log(f"--- Removing file '{cur_file}'", True)
                        cur_file.unlink()
                    else:
                        log(f"--- Removing directory '{cur_path}'", True)
                        shutil.rmtree(cur_path)
        #---o---#---o---#
        # Stop here if uninstalling
        if "-wipeout-" in os.environ:
            raise SystemExit(0)
        #---o
        # Prepare isolated python nvironment to build the embedded
        # Node.js distribution package
        with build.env.DefaultIsolatedEnv() as isol_env:
            #----
            log(f"Building dist wheel for Node.js {VERSION}...", True)
            #----
            # Setup relevant directory paths and
            # copy project files into build environment
            root_dir = Path(__file__).parent.resolve()
            isol_dir = Path(isol_env.path)
            proj_dir = root_dir / "runtime"
            dest_dir = isol_dir / "runtime"
            srce_dir = shutil.copytree(proj_dir, dest_dir)
            #----
            # Enable extra verbosity by deleting cfg file keeping it quiet
            if "-more-verbose-" in os.environ:
                os.unlink(srce_dir / "setup.cfg")
            #---o
            # build the Node.js distribution wheel from source
            pbuilder = build.ProjectBuilder.from_isolated_env(isol_env, srce_dir)
            noreturn = isol_env.install(pbuilder.build_system_requires)
            noreturn = isol_env.install(pbuilder.get_requires_for_build("wheel"))
            dist_whl = pbuilder.build("wheel", isol_dir / "dist")
            #----
            # Install the wheel into current Python environment
            with installer.sources.WheelFile.open(Path(dist_whl)) as node_whl:
                installer.install(
                    source=node_whl,
                    additional_metadata={},
                    destination=installer.destinations.SchemeDictionaryDestination(
                        scheme_dict=sys_dirs,
                        interpreter=sys.executable,
                        script_kind=installer.utils.get_launcher_kind(),
                        overwrite_existing=True
                    )
                )
    #---o---o---#
    # Unlink module if it was previously loaded
    if NDJS_PKG in sys.modules:
        del sys.modules[NDJS_PKG]
    #---o
    # Import the newly installed Node.js distribution
    runtime = import_module(NDJS_PKG)
    #----
except Exception as e:
    raise (e) if "-more-verbose-" in os.environ \
        else SystemExit(f"Node.js installation failed :(")

##---------------------------------------------------------

NODE_BIN = BINPATH = runtime.NODE_BIN
MODS_DIR = MODSDIR = runtime.MODS_DIR
NDJS_DIR = ROOTDIR = runtime.NODE_DIR

##---------------------------------------------------------

if runtime.VERSION != VERSION:
    raise SystemExit(
        f"Conflicting Node.js distributions detected: "
        f"({VERSION}) <-> ({runtime.VERSION}) \n"
        f"Manually uninstall {NDJS_PKG}=={runtime.VERSION}"
    )

##---------------------------------------------------------

if "-binpath-" in os.environ:
    print(BINPATH)
    raise SystemExit(0)

##--------------------------------------------------------

if "-rootdir-" in os.environ:
    print(ROOTDIR)
    raise SystemExit(0)
