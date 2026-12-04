import EightFromMaps
import Closure.Audit.TargetScope
import FourColor.Complete

namespace PlanarTotal

open LeanPool.K5MinorFreeChoosability PlanarTotal.Closure

/-- Every finite simple graph with a genus-zero rotation system and
maximum degree at most six has a proper total colouring with eight colours. -/
theorem planarEight {V : Type*} [Finite V] (G : SimpleGraph V) (embedding : IsPlanar G)
    (degree : ∀ v, (G.neighborSet v).ncard≤6) : Nonempty (TotalColouring G (Fin 8)) := by
  apply PlaneRotation.eightFromMaps G embedding degree
  intro D _ H ok
  exact FourColor.Hypermap.fourColorable_of_no_minimalCounterExample
    (fun M => FourColor.Hypermap.not_minimalCounterExample (G:=M)
      (FourColor.redpartSound_theRedpart FourColor.reducibility)
      FourColor.exclude5 FourColor.exclude6 FourColor.exclude7 FourColor.exclude8
      FourColor.exclude9 FourColor.exclude10 FourColor.exclude11) H ok

/-- The same theorem in numerical form, with the ordinary maximum degree
and the chromatic number of the total graph. -/
theorem planarTotalChromaticNumber_le_eight {V : Type*} [Fintype V] (G : SimpleGraph V)
    [DecidableRel G.Adj] (embedding : IsPlanar G) (degree : G.maxDegree≤6) :
    (Closure.Audit.totalGraph G).chromaticNumber≤8 :=
  (Closure.Audit.totalChromaticBound G 8).mp
    (planarEight G embedding ((Closure.Audit.maxDegreeIff G 6).mpr degree))

#print axioms PlanarTotal.planarEight
#print axioms PlanarTotal.planarTotalChromaticNumber_le_eight

end PlanarTotal
