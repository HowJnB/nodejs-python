import sys
import subprocess
from . import CMD_ARGS, NODE_BIN

##---------------------------------------------------------

def exec(cmargs: CMD_ARGS, **kwargs) -> subprocess.CompletedProcess[str | bytes]:
    return subprocess.run([NODE_BIN, *cmargs], **kwargs)

def open(cmargs: CMD_ARGS, **kwargs) -> subprocess.Popen[str]:
    return subprocess.Popen([NODE_BIN, *cmargs], **kwargs)

def main(cmargs: CMD_ARGS = []):
    try:
        for path in cmargs:
            if not isinstance(path, str):
                path.resolve(strict=True)
        raise SystemExit(
            subprocess.run(
                [NODE_BIN, *cmargs, *sys.argv[1:]],
                close_fds=False
            ).returncode)
    except FileNotFoundError:
        raise SystemExit("Command not supported!")

##---------------------------------------------------------

if __name__ == '__main__':
    main()