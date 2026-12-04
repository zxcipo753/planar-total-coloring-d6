import PlaneRotation
import EightTotal

namespace PlanarTotal.PlaneRotation

open SimpleGraph LeanPool.K5MinorFreeChoosability PlanarTotal.Closure

/-- Transfer the usual combinatorial four-colour theorem to vertices of a
finite simple graph equipped with a genus-zero rotation. Relabelling the
darts through a graph on a finite ordinal permits an arbitrary vertex universe. -/
theorem vertexFour {V : Type*} [Finite V] {G : SimpleGraph V} (embedding : IsPlanar G)
    (fourMaps : ∀ {D : Type} [Finite D] (H : FourColor.Hypermap D), H.PlanarBridgeless → H.FourColorable) :
    G.Colorable 4 := by
  classical
  let _ := Fintype.ofFinite V
  let e := G.overFinIso (n:=Fintype.card V) rfl
  obtain ⟨M⟩ := isPlanar_of_iso embedding e.symm
  exact Colorable.of_hom e.toHom (colorable M (fourMaps (dual M) ⟨planar M,bridgeless M⟩))

/-- The sole external result used after the checked finite graph theorem
is the existing four-colour theorem for planar bridgeless hypermaps. -/
theorem eightFromMaps {V : Type*} [Finite V] (G : SimpleGraph V) (embedding : IsPlanar G)
    (degree : ∀ x, (G.neighborSet x).ncard≤6)
    (fourMaps : ∀ {D : Type} [Finite D] (H : FourColor.Hypermap D), H.PlanarBridgeless → H.FourColorable) :
    Nonempty (TotalColouring G (Fin 8)) := by
  let _ := Fintype.ofFinite V
  exact EightTotal.eightTotalOfFourColourable G degree (vertexFour embedding fourMaps)
    (noSubdivision embedding.some)

#print axioms PlanarTotal.PlaneRotation.vertexFour
#print axioms PlanarTotal.PlaneRotation.eightFromMaps

end PlanarTotal.PlaneRotation
