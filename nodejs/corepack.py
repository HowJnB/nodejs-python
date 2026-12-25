from . import node, MODS_DIR, CMD_ARGS

##---------------------------------------------------------

CMD_LINE = MODS_DIR / "corepack-cli.js"

##---------------------------------------------------------

def exec(args: CMD_ARGS, **kwargs):
    return node.exec([CMD_LINE, *args], **kwargs)

def open(args: CMD_ARGS, **kwargs):
    return node.open([CMD_LINE, *args], **kwargs)

def main():
    return node.main([CMD_LINE])

##---------------------------------------------------------

if __name__ == '__main__':
    main()