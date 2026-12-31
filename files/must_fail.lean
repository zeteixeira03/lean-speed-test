/-
This statement is false. The check must fail. The Lean kernel does 1000 whole-number multiplications, one after the other.
Each step is x ↦ (x * a + c) % m with 62-bit numbers, so each product has about 124 bits.
`decide +kernel` gives the work to the kernel and to nothing else.
-/
def step (x : Nat) : Nat := (x * 3202034522624059733 + 1181783497276652981) % 4611686018427387847

/-- Applies `step` n times. The test `Nat.ble` makes the kernel evaluate each value immediately. -/
def run (n : Nat) (x : Nat) : Bool :=
  Nat.rec (motive := fun _ => Nat → Bool) (fun x => Nat.ble x 4611686018427387847)
    (fun _ next x => cond (Nat.ble (step x) 4611686018427387847) (next (step x)) false) n x

theorem speed : run 1000 1 = false := by decide +kernel
