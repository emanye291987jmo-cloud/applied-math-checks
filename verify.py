"""Run the local checks and, optionally, reproduce both Mooncake tables."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
REVISION = "3cca71daccf2a7afb8fe3f0295358f70e3a69fdb"
BASE_URL = f"https://raw.githubusercontent.com/kvcache-ai/Mooncake/{REVISION}/FAST25-release/traces/"

# File hashes and expected results are kept outside the optimization code.
TRACES = {
    "conversation_trace.jsonl": (
        "b8cbb061a85206d729d91cdc2981f43c9e0d99209dce588d3af5f7934408b9df",
        {
            "requests": 12031, "groups": 1180, "fullBlocks": 276491,
            "computed": {"0": 265640, "1": 265640, "2": 265640, "3": 265640, "4": 265640},
            "unlimited": 265640,
        },
    ),
    "toolagent_trace.jsonl": (
        "48a2db1a13d3bc05e6330140c64f604ba366df20d3c9e128b5c35a01c1fa5f71",
        {
            "requests": 23608, "groups": 1180, "fullBlocks": 386041,
            "computed": {"0": 334885, "1": 311259, "2": 295142, "3": 286472, "4": 281351},
            "unlimited": 268114,
        },
    ),
}


def check_trace(node, name, folder):
    digest, expected = TRACES[name]
    if folder is None:
        print(f"Fetching {BASE_URL}{name}", flush=True)
        with urlopen(BASE_URL + name, timeout=60) as response:
            payload = response.read(5_000_000)
    else:
        payload = (folder / name).read_bytes()
    found = hashlib.sha256(payload).hexdigest()
    if found != digest:
        raise ValueError(f"{name} SHA-256 mismatch. Expected {digest}, got {found}")
    print(f"{name} SHA-256 OK. Replaying...", flush=True)
    output = subprocess.run(
        [node, "replay.cjs", "-"], cwd=ROOT, input=payload,
        stdout=subprocess.PIPE, check=True,
    )
    actual = json.loads(output.stdout)
    if actual != expected:
        raise ValueError(f"{name} mismatch\nExpected {expected}\nObserved {actual}")
    print(name, json.dumps(actual), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--fetch", action="store_true", help="download both pinned traces to memory")
    group.add_argument("--data", type=Path, metavar="DIR", help="use both pinned JSONL files in DIR")
    args = parser.parse_args()
    node = shutil.which("node")
    if not node:
        parser.error("Node.js is required. Put node on PATH or run the Python checks separately.")
    for program in ("check_tiles.py", "check_charging.py"):
        print(f"\nRunning {program}", flush=True)
        subprocess.run([sys.executable, "-I", "-B", program], cwd=ROOT, check=True)
    for program in ("check_order.cjs", "replay.cjs"):
        print(f"\nRunning {program}", flush=True)
        subprocess.run([node, program], cwd=ROOT, check=True)
    if args.fetch or args.data is not None:
        for name in TRACES:
            check_trace(node, name, args.data)
        print("\nPASS: local checks and both pinned traces.")
    else:
        print("\nPASS: local checks only. Use --fetch or --data DIR to reproduce the trace table.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        sys.exit(f"FAIL: {exc}")
