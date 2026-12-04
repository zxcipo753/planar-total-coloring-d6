"""Check the plane-map transfers and theorem against built, pinned libraries."""

import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile


SOURCE = Path(__file__).resolve().parent
MATHLIB = "56a005855ea17e0b0958f73ec801ae140b0a1679"
AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
EXPORTS = {
    "PlaneRotation": ["PlaneRotation.planar", "PlaneRotation.bridgeless",
                      "PlaneRotation.colorable", "PlaneRotation.noSubdivision"],
    "EightFromMaps": ["PlaneRotation.vertexFour", "PlaneRotation.eightFromMaps"],
    "PlanarTotalColouring": ["planarEight", "planarTotalChromaticNumber_le_eight"],
}
REPORT = re.compile(r"^'([^']+)' depends on axioms: \[([^\]]+)\]$", re.M)


def run(args, cwd, env):
    result = subprocess.run(args, cwd=cwd, env=env, text=True, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT)
    if result.returncode:
        raise SystemExit(result.stdout + "\nCommand failed: " + str(args[0]))
    return result.stdout.strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mathlib", type=Path)
    parser.add_argument("core", type=Path, help="compiled eight-total-colouring modules")
    parser.add_argument("rotation", type=Path, help="directory containing LeanPool/")
    parser.add_argument("fourcolor", type=Path, help="directory containing FourColor/")
    parser.add_argument("--transfer-only", action="store_true",
                        help="check both transfer files through the explicit four-colour theorem input")
    args = parser.parse_args()
    env = os.environ.copy()
    lib = args.mathlib.resolve()
    if run(["git", "rev-parse", "HEAD"], lib, env) != MATHLIB:
        raise SystemExit("The mathlib revision differs from " + MATHLIB)
    lake = shutil.which("lake")
    if lake is None:
        raise SystemExit("Put the pinned Lean toolchain on PATH")
    root = Path(run([lake, "-d", lib, "env", "lean", "--print-prefix"], lib, env))
    env["PATH"] = str(root / "bin") + os.pathsep + env["PATH"]
    version = run([root / "bin/lean", "--version"], lib, env)
    if "version 4.35.0," not in version:
        raise SystemExit("Expected Lean 4.35.0, got " + version)
    print(version, flush=True)
    print("mathlib", MATHLIB, flush=True)
    core, rotation, fourcolor = [p.resolve() for p in (args.core, args.rotation, args.fourcolor)]
    requested = list(EXPORTS)[:2] if args.transfer_only else list(EXPORTS)
    needed = [core / "EightTotal.olean", core / "UtilityMinor.olean",
              rotation / "LeanPool/K5MinorFreeChoosability/Planar/Nonplanar.olean",
              fourcolor / ("FourColor/Coloring.olean" if args.transfer_only else "FourColor/Complete.olean")]
    for p in needed:
        if not p.is_file():
            raise SystemExit("Missing checked dependency " + str(p))
    mathpath = run([lake, "-d", lib, "env", "printenv", "LEAN_PATH"], lib, env)
    with tempfile.TemporaryDirectory(prefix="eight-plane-") as temp:
        work = Path(temp)
        env["LEAN_PATH"] = os.pathsep.join(map(str, (work, fourcolor, rotation, core, mathpath)))
        for name in requested:
            path = SOURCE / (name + ".lean")
            data = path.read_bytes()
            content = data.decode()
            if re.search(r"\b(sorry|admit|axiom|native_decide)\b", content):
                raise SystemExit("Forbidden declaration or tactic in " + path.name)
            expected = ["PlanarTotal." + n for n in EXPORTS[name]]
            if re.findall(r"^#print axioms ([\w.]+)\s*$", content, re.M) != expected:
                raise SystemExit("Axiom-report inventory differs in " + path.name)
            (work / path.name).write_bytes(data)
            print("SHA-256", hashlib.sha256(data).hexdigest(), path.name, flush=True)
            out = run([root / "bin/lean", "-o", name + ".olean", path.name], work, env)
            reports = REPORT.findall(out)
            if REPORT.sub("", out).strip() or [n for n, _ in reports] != expected:
                raise SystemExit("Unexpected diagnostics or missing declarations\n" + out)
            for n, axioms in reports:
                if not set(axioms.split(", ")) <= AXIOMS:
                    raise SystemExit("Unexpected axiom for " + n)
            print(out, flush=True)
        replay = run([root / "bin/leanchecker", "--verbose", *requested], work, env)
        if sorted(re.findall(r"^replaying ([\w.]+)$", replay, re.M)) != sorted(requested):
            raise SystemExit("Kernel replay inventory differs\n" + replay)
        print(replay, flush=True)
    if args.transfer_only:
        print("Kernel replay passed for the transfers through the explicit hypermap theorem input.")
    else:
        print("Kernel replay passed for the theorem from a genus-zero rotation system.")


if __name__ == "__main__":
    main()
