# SPDX-FileCopyrightText: 2026 Howard JnB <howjnb@gmail.com>
# SPDX-License-Identifier: MIT

import sys
import re
import json
from contextlib import suppress
from urllib.request import Request, urlopen

##---------------------------------------------------------

NODEJS_INDEX_URL = "https://nodejs.org/download/release/index.json"
PYPI_PACKAGE_URL = "https://pypi.org/simple/nodejs-python"
PYPI_JSON_HEADER = "application/vnd.pypi.simple.v1+json"

##---------------------------------------------------------

def main():
    #----
    ver_list = ""
    ver_sufx = ""
    ver_mask = "{}"
    ver_mjor = 24
    pypi_lst = []
    node_lst = []
    skip_lst = {}
    #----
    for arg in sys.argv[1:]:
        if ((re.match(r"--suffix=(\.(dev|post)[1-9][0-9]?)?", arg))):
            ver_sufx = str(arg[9:])
        elif re.match(r"--minver=[1-9][0-9]{0,2}", arg):
            ver_mjor = int(arg[9:])
        elif re.match(r"--vermsk=x(\.x){0,2}", arg):
            ver_mask = str(arg[9:]).replace('x', '{}')
        else:
            raise SystemExit(f"Invalid command line argument '{arg}'")
    #---o---#
    try:
        pypi_req = Request(
            url=PYPI_PACKAGE_URL,
            headers={"Accept": PYPI_JSON_HEADER}
        )   #---o
        with suppress(Exception), urlopen(pypi_req) as web_data:
            print("Getting published versions from pypi.org.", file=sys.stderr)
            pypi_lst = json.loads(web_data.read().decode("utf-8")).get("versions", [])
        #---o
        with urlopen(NODEJS_INDEX_URL) as web_data:
            print("Getting release history from nodejs.org.", file=sys.stderr)
            node_lst = json.loads(web_data.read().decode("utf-8"))
        #---o
        for node_rel in node_lst:
            node_ver = node_rel.get("version", "-").lstrip('v') + ver_sufx
            if ('-') in node_ver: continue
            part_ver = node_ver.split('.')
            if len(part_ver) < 3: continue
            test_ver = ver_mask.format(*part_ver)
            if test_ver in skip_lst: continue
            skip_lst[test_ver] = True
            if node_ver in pypi_lst: continue
            if ('-') not in node_ver:
                if ver_mjor > int(node_ver.split('.')[0]):
                    break
                print(node_ver)
        #---o---#
    except Exception as e:
        if not pypi_lst:
            raise SystemExit(f"Could not fetch package info at pypi.org")
        if not node_lst:
            raise SystemExit(f"Could not download Node.js release index")
        if not ver_list:
            raise SystemExit(f"Error while processing version data")
        else:
            raise SystemExit(f"Could not save version data to file")
    #---o---#

##---------------------------------------------------------

if __name__ == "__main__":
    main()
