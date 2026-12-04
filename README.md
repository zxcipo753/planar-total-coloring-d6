# Total eight-coloring of planar graphs of maximum degree at most six

**Authors:** Peiwei Wu, Qian Peng (corresponding author: `qianpeng@student.unimelb.edu.au`)  
**Manuscript:** [`planar-total-coloring-d6.pdf`](planar-total-coloring-d6.pdf) (LaTeX source: [`planar-total-coloring-d6.tex`](planar-total-coloring-d6.tex))  
**Zenodo archive (all versions):** [https://doi.org/10.5281/zenodo.24830337](https://doi.org/10.5281/zenodo.24830337)  
**Citation:** Peiwei Wu and Qian Peng, *Total eight-coloring of planar graphs of maximum degree at most six*, v1.0.3, Zenodo (2026), https://doi.org/10.5281/zenodo.24830337.

## Main result

We prove that every finite simple $4$-colorable graph $G$ of maximum degree $\Delta(G) \le 6$ containing no subdivision of $K_{3,3}$ admits a proper total $8$-coloring ($\chi''(G) \le 8$). Combined with the Four Color Theorem and Kuratowski's theorem, every finite simple planar graph with $\Delta(G) \le 6$ is $8$-total-colorable, settling the remaining open case ($\Delta = 6$) and completing the Total Coloring Conjecture for all finite simple planar graphs.

## Proof overview

Rather than inducting on a deleted vertex or imposing forbidden short-cycle hypotheses, the proof works globally on $G$:

1. **Extremal partial six-edge-coloring and protected marks.** Take a proper partial $6$-edge-coloring maximizing, lexicographically, the number of colored edges and the six color-class sizes $|E_1|,\dots,|E_6|$, and minimizing the number of triangular selected alternating cycles. Reserving $S = \{1,2,3,4\}$ reduces $8$-total-colorability to finding compatible simultaneous rim rotations placing at most one protected mark per vertex and keeping each protected color class independent, after which the residual subcubic graph is edge-colored from vertex-induced lists.
2. **Elimination of protected triangular defects.** On every odd cycle of length at least $5$, excluding $K_5$ and $K_{3,3}$-subdivisions yields a site with nonadjacent cyclic neighbors. Preparing all long rims sharing one active color before switching an escaping whole Kempe component eliminates every triangular rim carrying a protected color, so every protected rim has odd length at least $5$.
3. **Minimal unmarkable subfamily and double-rim reductions.** In an inclusion-minimal unmarkable subfamily $\mathcal{A}$, double-protected rims are pairwise vertex-disjoint and isolated double rims retain at least two genuinely link-free sites in each complementary hue. Local virtual matchings, two-site disjunction requests, and at most two excluded single-option pairs per double rim (backed by exhaustive checks for all $1{,}023$ pentagon contact masks and $3{,}105$ dense $6$-site windows) reduce every double rim.
4. **Unified pin-trace network and independent transversal.** All genuine links, virtual matchings, and requests assemble into a single four-pin matching with a conserved bipartition invariant over a conflict graph $J$ on single-rim options. Every independent transversal of $J$ extends to a simultaneous Boolean solution. Moreover, $\Delta(J) \le 3$ and every induced union of $r$ parts on $N$ vertices satisfies $2|E| \le 6N - 18r$, whence an $\mathbb{F}_2$ chain-complex filling argument yields the transversal and contradicts minimality of $\mathcal{A}$.

## Verification and reproduction

### 1. Standalone finite verifier (Python standard library)

```sh
python3 -B verify_marking.py
```

This checks all $1{,}023$ nonempty pentagon contact masks ($892$ requiring $0$ exclusions, $130$ requiring $1$, $1$ requiring $2$), all $3{,}105$ admissible dense $6$-site words ($3{,}049$ directly certified; consecutive uncertified window run counts $[56, 48, 18, 0]$), the $300$-state saturated-channel automaton ($0$ closed failures), and all $120$ five-link permutations ($10$ dihedral, $110$ explicit $K_{3,3}$-subdivisions). Exact output is archived in `verification.txt`.

### 2. End-to-end Lean 4 formalization and kernel replay

The main combinatorial theorem (`PlanarTotal.EightTotal.firstTarget` and `PlanarTotal.EightTotal.eightTotalOfFourColourable`) and the unconditional planar graph formulation (`PlanarTotal.planarEight` and `PlanarTotal.planarTotalChromaticNumber_le_eight`) are formally verified in Lean `4.35.0` against pinned Mathlib commit `56a005855ea17e0b0958f73ec801ae140b0a1679`, using only the standard axioms `propext`, `Classical.choice`, and `Quot.sound` (zero `sorry`, `admit`, custom `axiom`, or `native_decide`).

- **Unified local proof & scope audit replay (`lean-verification.txt`):** 92 local modules (89 core + 3 audit), 210 audited declarations (including `targetIffTextbook` and `eightOnTotalGraph`), source-set SHA-256 `82be194acc20ee2bd83d6694add34ec2753fefc7c0bc49947dec8a2aa734fb60`.
- **Unconditional plane-map replay (`planarity/verification.txt`, `planarity/upstream-verification.txt`):** connects `EightTotal.eightTotalOfFourColourable` to finite simple graphs with a genus-zero combinatorial rotation system, compiles all 821 upstream Four Color Theorem modules and 8 rotation-system modules from source (0 skipped/failed), and passes independent `leanchecker` kernel replay for `PlanarTotal.planarEight` and `PlanarTotal.planarTotalChromaticNumber_le_eight` with only `propext`, `Classical.choice`, and `Quot.sound`. The pinned unmodified upstream source archives (`planarity/upstream-sources/fourcolor.tar.gz` and `planarity/upstream-sources/rotation.tar.gz`) are bundled directly in the repository and release archive for offline replay.
- **Standalone five-spoke subdivision check (`paths-verification.txt`):** 382 nine-path $K_{3,3}$-subdivision witnesses across all 2,064 rooted layouts (`lean/Closure/verify_paths.py`).

To reproduce the frozen core snapshot build, axiom audit, and independent `leanchecker` kernel replay:

```sh
python3 -B verify_lean.py /path/to/built/mathlib4
```

See [`planarity/README.md`](planarity/README.md) for reproducing the full unconditional plane-map replay including the upstream Four Color Theorem library. Exact release checksums are recorded in `release/v1.0.3/MANIFEST.sha256`.

## Author contributions and use of AI

Both authors conceived the project, directed the research strategy and proof revisions, reviewed the mathematical arguments and theorem statements, and take full responsibility for the paper. Under the authors' direction, OpenAI Codex was used to assist with proof exploration, case analysis, finite verification scripts, and the companion Lean 4 formalization; Google Gemini assisted with independent proof auditing, literature checks, and manuscript preparation.

## License

Code and scripts are released under the MIT License (`LICENSE`). The manuscript is made available under CC BY 4.0 on Zenodo.
