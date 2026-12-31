import Mathlib

/-- Small test that Mathlib works. -/
theorem mathlib_ok (x : ℝ) : 2 * x ≤ 1 + x ^ 2 := by nlinarith [sq_nonneg (x - 1)]
