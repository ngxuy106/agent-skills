#!/usr/bin/env python3
"""Display GNU-compatible size report for an ELF; read-only."""
import argparse, shutil, subprocess, sys
def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("elf")
    p.add_argument("--size-tool", default="size", help="e.g. arm-none-eabi-size")
    p.add_argument("--sysv", action="store_true")
    a = p.parse_args()
    tool = shutil.which(a.size_tool)
    if not tool:
        print("ERROR: size tool not found: " + a.size_tool, file=sys.stderr)
        return 2
    cmd = [tool] + (["--format=SysV"] if a.sysv else []) + [a.elf]
    r = subprocess.run(cmd, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    print("$ " + " ".join(cmd))
    print(r.stdout, end="")
    return r.returncode
if __name__ == "__main__":
    sys.exit(main())
