"""
Workflow Architect Diagram Runner
Configures Graphviz environment paths automatically before executing diagram scripts.
"""

import os
import sys
import subprocess

GRAPHVIZ_PATHS = [
    r"C:\msys64\ucrt64\bin",
    r"C:\Program Files\Graphviz\bin",
]


def ensure_graphviz():
    for p in GRAPHVIZ_PATHS:
        if os.path.exists(p) and p not in os.environ.get("PATH", ""):
            os.environ["PATH"] = p + os.pathsep + os.environ["PATH"]
            return p
    return None


if __name__ == "__main__":
    ensure_graphviz()
    if len(sys.argv) > 1:
        target = sys.argv[1]
        if not os.path.exists(target):
            print(f"[ERROR] Target script not found: {target}", file=sys.stderr)
            sys.exit(1)
        res = subprocess.run([sys.executable, target] + sys.argv[2:], env=os.environ)
        sys.exit(res.returncode)
    else:
        print("[READY] Workflow Architect Graphviz Environment configured.")
        print("Usage: python runner.py <path_to_diagram_script.py>")
