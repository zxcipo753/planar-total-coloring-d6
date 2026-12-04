"""Build the two pinned upstream libraries in a separate local directory.

Python 3.12 with NumPy, Git, a C compiler and the pinned Lean 4.35.0 toolchain
are required. Inputs are the GitHub source archives named in README.md.
"""

import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile


MATHLIB = "56a005855ea17e0b0958f73ec801ae140b0a1679"
ROTATION = ("planar-list-colouring-5b262124ae6c99661cf1e75bd0351cc7faab80c5",
            "fd2939c2b1bda6890192beb6be782c24f3b97391aa8d0625e02035805bbf5548")
FOUR_COLOR = ("4ct-3db71e0a786a1f19be04c5266fe3d06fed216885",
              "951e049358a8838d2e91ac67504cda7b57e8604c2432971777b52d6f11738c9d")


def unpack(archive, build, pin):
    directory, expected = pin
    with archive.open("rb") as file:
        if hashlib.file_digest(file, "sha256").hexdigest() != expected:
            raise SystemExit("Archive SHA-256 differs for " + directory)
    dest = build / directory
    stamp = dest / ".source-archive-sha256"
    if stamp.is_file() and stamp.read_text().strip() == expected:
        return dest
    if dest.exists():
        raise SystemExit("The destination already contains a different extraction: " + str(dest))
    with tarfile.open(archive) as tar:
        tar.extractall(build, filter="data")
    stamp.write_text(expected + "\n")
    return dest


def compile_rotation(src, dest, env):
    checked = set()

    def compile_module(name):
        if name.startswith("Mathlib") or name in checked:
            return
        rel = Path(*name.split(".")).with_suffix(".lean")
        file = src / rel
        for dep in re.findall(r"^(?:public\s+)?import\s+([\w.]+)", file.read_text(), re.M):
            compile_module(dep)
        obj = (dest / rel).with_suffix(".olean")
        obj.parent.mkdir(parents=True, exist_ok=True)
        print("Checking", name, flush=True)
        subprocess.run(["lean", "-o", obj, rel], cwd=src, env=env, check=True)
        checked.add(name)

    compile_module("LeanPool.K5MinorFreeChoosability.Planar.Nonplanar")


def prepare_fourcolor(src, env, jobs, memory):
    generator = (src / "scripts/gen_certificates.sh").read_text()
    if sys.platform == "darwin":
        generator = generator.replace('xargs -P "$J" -I{}', 'xargs -S 16384 -P "$J" -I{}')
    local = src / "scripts/gen_for_planar_total.sh"
    local.write_text(generator)
    stamp = src / ".generated-planar-total-certificates"
    if not stamp.is_file():
        subprocess.run(["bash", local, "certgen", str(jobs)], cwd=src, env=env, check=True)
        if not (src / "FourColor/Reduce/All.lean").is_file():
            raise SystemExit("The certificate generator did not produce the reducibility theorem")
        stamp.touch()
    scheduler = (src / "scripts/build_pool.py").read_text()
    start = scheduler.index("    env['LEAN_PATH'] = subprocess.run(")
    end = scheduler.index("    root = os.getcwd()", start)
    replacement = ("    env['LEAN_PATH'] = os.path.abspath('.lake/build/lib/lean')"
                   " + os.pathsep + os.environ['PLANAR_MATHLIB_PATHS']\n")
    scheduler = scheduler[:start] + replacement + scheduler[end:]
    if sys.platform == "darwin":
        scheduler = scheduler.replace("peak_mb = peak // 1024", "peak_mb = peak // (1024 * 1024)")
    local = src / "scripts/build_for_planar_total.py"
    local.write_text(scheduler)
    subprocess.run([sys.executable, "-u", local, "--jobs", str(jobs), "--memory", str(memory)],
                   cwd=src, env=env, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mathlib", type=Path)
    parser.add_argument("rotation_archive", type=Path)
    parser.add_argument("fourcolor_archive", type=Path)
    parser.add_argument("build", type=Path)
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--memory", type=int, default=24, help="upstream scheduler budget in GiB")
    args = parser.parse_args()
    if args.jobs < 1 or args.memory < 1:
        parser.error("jobs and memory must be positive")
    lib = args.mathlib.resolve()
    build = args.build.resolve()
    build.mkdir(exist_ok=True, parents=True)
    if subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=lib, text=True).strip() != MATHLIB:
        raise SystemExit("Unexpected mathlib revision")
    if shutil.which("lake") is None:
        raise SystemExit("Put the pinned toolchain on PATH")
    lake = ["lake", "-d", lib, "env"]
    if "version 4.35.0," not in subprocess.check_output([*lake, "lean", "--version"], text=True):
        raise SystemExit("Expected Lean 4.35.0")
    sysroot = Path(subprocess.check_output([*lake, "lean", "--print-prefix"], text=True).strip())
    paths = subprocess.check_output([*lake, "printenv", "LEAN_PATH"], text=True).strip()
    env = dict(os.environ, PLANAR_MATHLIB_PATHS=paths,
               PATH=os.pathsep.join((str(sysroot / "bin"), str(Path(sys.executable).parent),
                                     os.environ["PATH"])),
               OPENBLAS_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1")
    rotation = unpack(args.rotation_archive, build, ROTATION)
    four = unpack(args.fourcolor_archive, build, FOUR_COLOR)
    rotation_lib = build / "rotation-objects"
    compile_rotation(rotation, rotation_lib, dict(env, LEAN_PATH=str(rotation_lib) + os.pathsep + paths))
    prepare_fourcolor(four, env, args.jobs, args.memory)
    print("Rotation objects", rotation_lib)
    print("Four-colour objects", four / ".lake/build/lib/lean")


if __name__ == "__main__":
    main()
