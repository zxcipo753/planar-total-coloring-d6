# Checking the plane-map formulation

On 5 December 2026 Lean 4.35.0 compiled both unconditional statements, `PlanarTotal.planarEight` and `PlanarTotal.planarTotalChromaticNumber_le_eight`. The independent `leanchecker` replay then passed for all three local plane-map modules. Each final theorem has exactly the three standard axioms `propext`, `Classical.choice` and `Quot.sound`. The upstream rebuild compiled all 821 four-colour modules with zero skipped or failed. The eight imported rotation-system modules also passed individual kernel replay in a single invocation. [Final theorem and axiom report](verification.txt) · [Upstream source inventory](upstream-verification.txt) · [Rotation-system replay](rotation-verification.txt)

The input in this directory is the existence of a rotation of the oriented edges of the given simple graph. Darts with the same tail form one cyclic orbit, and the rotation and dart reversal have Euler defect zero. The definition of planarity uses the graph alone. [Pinned definition](https://github.com/jtraverso/planar-list-colouring/blob/5b262124ae6c99661cf1e75bd0351cc7faab80c5/LeanPool/K5MinorFreeChoosability/Planar/Embedding.lean)

The imported proof of minor exclusion is `LeanPool.K5MinorFreeChoosability.k33MinorFree_of_isPlanar` in the upstream `Planar.Nonplanar` module. Its eight-module local dependency closure builds against the common pinned mathlib. The upstream project also distributes a separate challenge statement file. The axiom report for `PlaneRotation.noSubdivision` covers the imported proof together with the transfer from nine paths to branch sets. [Source of minor exclusion](https://github.com/jtraverso/planar-list-colouring/blob/5b262124ae6c99661cf1e75bd0351cc7faab80c5/LeanPool/K5MinorFreeChoosability/Planar/Nonplanar.lean) · [Kernel report](transfer-verification.txt)

`PlaneRotation` constructs the dual hypermap and proves its genus and bridgelessness. A face colouring of that hypermap colours the original vertices. The same module excludes nine actual paths forming a subdivision of the utility graph by exhibiting a branch-set minor. `EightFromMaps` applies the finite graph theorem to any such input. `PlanarTotalColouring` supplies the existing four-colour theorem from the 633 reducibility certificates and the seven unavoidability results. [Rotation and branch-set transfer](PlaneRotation.lean) · [Finite-graph application](EightFromMaps.lean) · [Final statement](PlanarTotalColouring.lean) · [Original four-colour library](https://github.com/corun1024/4ct/blob/3db71e0a786a1f19be04c5266fe3d06fed216885/FourColor/Complete.lean)

## Independent replay

Run these commands from `direct_proof` with the Lean 4.35.0 toolchain on the path, a built checkout of mathlib at `56a005855ea17e0b0958f73ec801ae140b0a1679`, and a writable build directory. Substitute local paths for the three shell variables. Python 3.12, NumPy and a C compiler are used to regenerate the upstream four-colour certificates. The local finite-case checkers and the Lean replay drivers use the Python standard library. The frozen package includes the unmodified upstream source archives with their original licences. [Four-colour sources](upstream-sources/fourcolor.tar.gz) · [Rotation-system sources](upstream-sources/rotation.tar.gz)

```sh
MATHLIB=/path/to/mathlib4
BUILD=/path/to/empty/build-directory
PYTHON=/path/to/python3.12
mkdir -p "$BUILD"
"$PYTHON" -B verify_lean.py "$MATHLIB" --export-oleans "$BUILD/core-objects"
"$PYTHON" -B planarity/build_libraries.py "$MATHLIB" planarity/upstream-sources/rotation.tar.gz planarity/upstream-sources/fourcolor.tar.gz "$BUILD/upstream"
FOUR="$BUILD/upstream/4ct-3db71e0a786a1f19be04c5266fe3d06fed216885/.lake/build/lib/lean"
"$PYTHON" -B planarity/verify_plane.py "$MATHLIB" "$BUILD/core-objects" "$BUILD/upstream/rotation-objects" "$FOUR"
```

The library builder checks the SHA-256 of each downloaded archive and uses a separate build directory. It adapts the upstream build drivers to the common pinned mathlib and to BSD `xargs` on macOS. The proof of the four-colour theorem remains in the upstream source tree. The final driver snapshots the three local bridge files and checks their axiom reports and kernel replays. Its `--transfer-only` mode ends at the universal theorem with the external hypermap four-colour theorem as an explicit premise. [Build driver](build_libraries.py) · [Verification driver](verify_plane.py) · [Transfer-only replay](transfer-verification.txt)
