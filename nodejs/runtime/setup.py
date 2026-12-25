# SPDX-FileCopyrightText: 2026 Howard JnB <howjnb@gmail.com>
# SPDX-License-Identifier: MIT

import os
import sys
import platform
import tarfile
import zipfile
import urllib.request
from pathlib import Path
from setuptools import setup
from setuptools.command.install import install

##---------------------------------------------------------

DIST_PKG_NAME = "nodejs_python_runtime"

MAIN_DIST_URL = "https://nodejs.org/download/release"
UNOF_DIST_URL = "https://unofficial-builds.nodejs.org/download/release"

FILE_CONF_DEF = ("bin/node", ".tar.gz")
FILE_CONF_WIN = ("node.exe", ".zip"   )

PLATFORM_LIST = {
    "darwin"     : "osx",
    "linux"      : "linux",
    "linux2"     : "linux",
    "linux3"     : "linux",
    "win32"      : "win",
    "cygwin"     : "win",
    "msys"       : "win",
    "aix"        : "aix",
    "aix5"       : "aix",
    "aix7"       : "aix",
    "sunos"      : "sunos",
    "sunos5"     : "sunos",
}

CPU_ARCH_LIST = {
    "x86_64"     : "x64",
    "amd64"      : "x64",
    "x86"        : "x86",
    "i386"       : "x86",
    "i486"       : "x86",
    "i586"       : "x86",
    "i686"       : "x86",
    "arm"        : "armv6l",
    "armv6l"     : "armv6l",
    "armv7l"     : "armv7l",
    "armv8l"     : "armv7l",
    "armvhf"     : "armv7l",
    "arm64"      : "arm64",
    "aarch64"    : "arm64",
    "ppc64"      : "ppc64",
    "ppc64le"    : "ppc64le",
    "s390"       : "s390x",
    "s390x"      : "s390x",
    "riscv64"    : "riscv64",
    "loongarch64": "loong64",
}

LIBC_REQ_LIST = (
    ["glibc", "2.17", "-glibc-217"],
    ["glibc", "2.18", ""          ],
    ["musl" , "0.00", "-musl"     ],
)

LOG_TEXT_FRMT = (
    ">>> {}" if "--no-color" in os.environ else "\033[90m>>> {}\033[0m"
)

##---------------------------------------------------------

def log(msg, verbose = False):
    if ("-quiet-" not in os.environ and not verbose \
    or ("-verbose-" in os.environ or "-more-verbose-" in os.environ)):
        print(LOG_TEXT_FRMT.format(msg), file=sys.stderr, flush=True)

##---------------------------------------------------------

class NodeJSInstall(install):
    def run(self):
        #----
        # Gather system info
        sys_plat = sys.platform
        cpu_arch = platform.machine().lower()
        libc_inf = platform.libc_ver()
        sys_libc = ("")
        #----
        # Convert python-style platform IDs to nodejs.org style
        cpu_arch = CPU_ARCH_LIST.get(cpu_arch, cpu_arch)
        sys_plat = PLATFORM_LIST.get(sys_plat, sys_plat)
        #----
        # Ensure system meets minimum libc type and version requirements if any
        if not libc_inf[0] and sys_plat == "linux":
            if any(path.exists() for path in Path("/lib").glob("ld-musl-*")):
                libc_inf = ("musl", "") 
        for libc_req in LIBC_REQ_LIST:
            if ((libc_inf[0] == libc_req[0]) and
                (libc_req[1] == "" or (
                    [int(x) if x.isdigit() else 0 for x in (libc_req[1]+"..").split('.', 3)[:3]] <= 
                    [int(x) if x.isdigit() else 0 for x in (libc_inf[1]+"..").split('.', 3)[:3]]))
                ):  #----
                sys_libc = libc_req[2]
        #---o---#
        # Gather relevant distribution info
        dist_pkg = self.distribution.get_name()
        dist_ver = self.distribution.get_version()
        node_ver = ".".join(dist_ver.split('.', 3)[:3])
        node_bin , arch_ext = FILE_CONF_WIN if sys_plat == "win" \
                           else FILE_CONF_DEF
        #---o---#
        # Assemble needed paths to files and directories
        root_dir = Path(__file__).parent.resolve()
        inst_dir = Path(self.install_lib or self.build_lib)
        pckg_dir = inst_dir / DIST_PKG_NAME
        dist_zip = None
        #----
        log(f"Installing Node.js runtime...")
        log(f"--- dist pkg : {dist_pkg}")
        log(f"--- dist ver : {dist_ver}")
        log(f"--- node ver : {node_ver}")
        log(f"--- cpu arch : {cpu_arch}")
        log(f"--- platform : {sys_plat}")
        log(f"--- sys libc : {libc_inf}") if libc_inf[0] else None
        #----
        if not sys_libc and "-pointer-compression-" in os.environ:
            lib_list = ["-pointer-compression", ("")]
        else:
            lib_list = [sys_libc]
        #---o
        # Download the official or 'special build' bundle from nodejs.org
        for dist_lib in lib_list:
            dist_zip  = root_dir / \
                f"node-v{node_ver}-{sys_plat}-{cpu_arch}{dist_lib}{arch_ext}"
            if dist_zip.is_file():
                break
            log(f"Downloading Node.js release v{node_ver}...")
            for dist_url in (MAIN_DIST_URL, UNOF_DIST_URL):
                try:
                    node_url = f"{dist_url}/v{node_ver}/{dist_zip.name}"
                    log(f"--- Fetching URL '{node_url}'...", True)
                    urllib.request.urlretrieve(node_url, dist_zip)
                    break
                except Exception as e:
                    continue
        if not dist_zip or not dist_zip.is_file():
            raise SystemExit(f"Download from nodejs.org failed :(")
        #---o
        # Extract downloaded archive
        log(f"Extracting downloaded archive...")
        try:
            if arch_ext == ".zip":
                with zipfile.ZipFile(dist_zip, "r") as zip_file:
                    zip_file.extractall(pckg_dir)
            else:
                with tarfile.open(dist_zip, "r:*") as tar_ball:
                    tar_ball.extractall(pckg_dir, filter="tar")
        except Exception:
            raise SystemExit(f"Downloaded archive seems invalid :(")
        #---o
        # Move extracted files to the destination directory
        node_dir = pckg_dir / "nodejs"
        node_cmd = node_dir / node_bin
        dist_dir = pckg_dir / dist_zip.name.removesuffix(arch_ext)
        #----
        if not dist_dir.is_dir() \
        or not dist_dir.replace(node_dir) \
        or not node_cmd.is_file():
            raise SystemExit(f"Failed to install Node.js v{node_ver} :(")
        #---o
        # Run the standard package install with Node.js aboard
        log(f"Finishing installation...")
        return super().run()

##---------------------------------------------------------

setup(
    name=DIST_PKG_NAME.replace("_", "-"),
    cmdclass={"install": NodeJSInstall},
    version=Path("VERSION.txt").read_text("utf-8").strip(),
    include_package_data=False,
    packages=[DIST_PKG_NAME],
    package_dir={DIST_PKG_NAME: "nodejs"},
    package_data={DIST_PKG_NAME: ["nodejs/*", "nodejs/**/*"]},
)
