/-
Kernel speed test. The Lean kernel does 20000 steps with 16 whole-number multiplications each.
Each step is x ↦ (x * a₁ + ... + x * a₁₆) % m with 62-bit numbers, so each product has about 124 bits.
`decide +kernel` gives the work to the kernel and to nothing else.
-/
def step (x : Nat) : Nat := (x * 2624989531201712629 + x * 3699794560238578399 + x * 2596871869076782020 + x * 2849647038907036732 + x * 3509319858730095995 + x * 4483689775824492707 + x * 4056509224170998811 + x * 3274088667306116630 + x * 4555684730531950220 + x * 4119697690885998504 + x * 4103518836017640370 + x * 2801313311672095366 + x * 3537890141242968453 + x * 3208962713313740198 + x * 3534075908275365165 + x * 3697771462597728510) % 4611686018427387847

/-- Applies `step` n times. The test `Nat.ble` makes the kernel evaluate each value immediately. -/
def run (n : Nat) (x : Nat) : Bool :=
  Nat.rec (motive := fun _ => Nat → Bool) (fun x => Nat.ble x 4611686018427387847)
    (fun _ next x => cond (Nat.ble (step x) 4611686018427387847) (next (step x)) false) n x

theorem speed : run 20000 1 = true := by decide +kernel
