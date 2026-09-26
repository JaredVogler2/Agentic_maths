/-
P05 — formal proof core (Lean 4 core only, no Mathlib).

Statement formalised: if the 351 finite base covers of `results/P05/verification/H351_manifest.sha256`
exist (N3 for 41..81, M3 for 109..326, P for 17..108), then for every n ≥ 17 there is an IRDCS of
[1, n] with every modulus ≥ 3.  `P05/Certs.lean` discharges the finite hypothesis by kernel evaluation.

Conventions (as in `research/P05_FINITE_LEMMA_SPEC.md`): a class is `(a, m)` with `2 ≤ m` and
`1 ≤ a ≤ m`; `x` lies in it iff `a ≤ x` and `m ∣ x - a`, i.e. `x ∈ {a, a + m, a + 2m, …}`.
-/
namespace P05

/-- A congruence class `(a, m)`: residue `a`, modulus `m`. -/
abbrev Cls := Nat × Nat

/-- `x` lies in the class `c = (a, m)`, i.e. `x ∈ {a, a + m, a + 2m, …}`. -/
def mem (x : Nat) (c : Cls) : Bool := Nat.ble c.1 x && Nat.beq ((x - c.1) % c.2) 0

/-- Number of classes of `L` containing `x`. -/
def count (L : List Cls) (x : Nat) : Nat := L.countP (mem x)

/-- `L` is an IRDCS of `[1, n]`: normalised classes, pairwise distinct moduli, every
`x ∈ [1, n]` in exactly one class, and every class hitting `[1, n]` at least twice
(`a + m ≤ n`; see `two_hits_iff`). -/
structure IsCover (n : Nat) (L : List Cls) : Prop where
  norm : ∀ c ∈ L, 2 ≤ c.2 ∧ 1 ≤ c.1 ∧ c.1 ≤ c.2
  hits : ∀ c ∈ L, c.1 + c.2 ≤ n
  nodup : (L.map Prod.snd).Nodup
  exact : ∀ x, 1 ≤ x → x ≤ n → count L x = 1

/-- The three families: P (every modulus ≥ 3), N3 (no modulus divisible by 3), M3 (all divisible by 3). -/
def HasP (n : Nat) : Prop := ∃ L, IsCover n L ∧ ∀ c ∈ L, 3 ≤ c.2
def HasN3 (n : Nat) : Prop := ∃ L, IsCover n L ∧ ∀ c ∈ L, c.2 % 3 ≠ 0
def HasM3 (n : Nat) : Prop := ∃ L, IsCover n L ∧ ∀ c ∈ L, c.2 % 3 = 0

theorem mem_iff (x : Nat) (c : Cls) : mem x c = true ↔ ∃ k, x = c.1 + c.2 * k := by
  unfold mem
  simp only [Bool.and_eq_true, Nat.ble_eq, Nat.beq_eq]
  constructor
  · rintro ⟨h1, h2⟩
    obtain ⟨k, hk⟩ := Nat.dvd_of_mod_eq_zero h2
    exact ⟨k, by omega⟩
  · rintro ⟨k, rfl⟩
    refine ⟨Nat.le_add_right _ _, ?_⟩
    rw [Nat.add_sub_cancel_left]
    exact Nat.mul_mod_right _ _

/-- For normalised classes, `mem` is the congruence `x ≡ a (mod m)` of `research/P05_FINITE_LEMMA_SPEC.md`. -/
theorem mem_iff_mod (x : Nat) (c : Cls) (hx : 1 ≤ x) (hc : 1 ≤ c.1 ∧ c.1 ≤ c.2) :
    mem x c = true ↔ x % c.2 = c.1 % c.2 := by
  rw [mem_iff]
  constructor
  · rintro ⟨k, rfl⟩; exact Nat.add_mul_mod_self_left _ _ _
  · intro h
    have hle : c.1 ≤ x := by
      apply Classical.byContradiction
      intro hlt
      have hxm : x < c.2 := by omega
      rw [Nat.mod_eq_of_lt hxm] at h
      by_cases heq : c.1 = c.2
      · rw [heq, Nat.mod_self] at h; omega
      · rw [Nat.mod_eq_of_lt (by omega)] at h; omega
    obtain ⟨k, hk⟩ := Nat.dvd_of_mod_eq_zero (Nat.sub_mod_eq_zero_of_mod_eq h)
    exact ⟨k, by omega⟩

/-- The hit condition `a + m ≤ n` says exactly that the class has at least two points in `[1, n]`. -/
theorem two_hits_iff (n : Nat) (c : Cls) (h : 2 ≤ c.2 ∧ 1 ≤ c.1) :
    c.1 + c.2 ≤ n ↔ ∃ x y, 1 ≤ x ∧ x < y ∧ y ≤ n ∧ mem x c = true ∧ mem y c = true := by
  constructor
  · intro hn
    refine ⟨c.1, c.1 + c.2, by omega, by omega, hn, (mem_iff _ _).2 ⟨0, by simp⟩,
      (mem_iff _ _).2 ⟨1, by simp⟩⟩
  · rintro ⟨x, y, _, hxy, hy, hx, hy'⟩
    obtain ⟨k, rfl⟩ := (mem_iff _ _).1 hx
    obtain ⟨j, rfl⟩ := (mem_iff _ _).1 hy'
    have : k < j := by
      apply Classical.byContradiction
      intro hkj
      have : c.2 * j ≤ c.2 * k := Nat.mul_le_mul_left _ (by omega)
      omega
    have : c.2 * 1 ≤ c.2 * j := Nat.mul_le_mul_left _ (by omega)
    omega

/-! ## Lane lifting -/

/-- Copy the class `(c, d)` of `[1, ℓ]` onto the lane `r (mod q)`: `(r + q (c - 1), q d)`. -/
def lift (q r : Nat) (c : Cls) : Cls := (r + q * (c.1 - 1), q * c.2)

theorem mem_lift (q r t : Nat) (c : Cls) (hq : 0 < q) (ht : 1 ≤ t) (hc : 1 ≤ c.1) :
    mem (r + q * (t - 1)) (lift q r c) = mem t c := by
  apply Bool.eq_iff_iff.2
  rw [mem_iff, mem_iff]
  simp only [lift]
  constructor
  · rintro ⟨k, hk⟩
    refine ⟨k, ?_⟩
    have h : q * (t - 1) = q * (c.1 - 1 + c.2 * k) := by
      rw [Nat.mul_add, ← Nat.mul_assoc]; omega
    have := Nat.eq_of_mul_eq_mul_left hq h
    omega
  · rintro ⟨k, hk⟩
    refine ⟨k, ?_⟩
    have h : t - 1 = c.1 - 1 + c.2 * k := by omega
    rw [h, Nat.mul_add, ← Nat.mul_assoc]; omega

/-- A lifted class only contains points of its own lane. -/
theorem mem_lift_mod (q r x : Nat) (c : Cls) (h : mem x (lift q r c) = true) : x % q = r % q := by
  obtain ⟨k, rfl⟩ := (mem_iff _ _).1 h
  simp only [lift]
  rw [Nat.add_assoc, Nat.mul_assoc, ← Nat.mul_add, Nat.add_mul_mod_self_left]

theorem count_lift (q r t : Nat) (L : List Cls) (hq : 0 < q) (ht : 1 ≤ t)
    (hL : ∀ c ∈ L, 1 ≤ c.1) : count (L.map (lift q r)) (r + q * (t - 1)) = count L t := by
  unfold count
  rw [List.countP_map]
  apply List.countP_congr
  intro c hc
  simp only [Function.comp_apply]
  rw [mem_lift q r t c hq ht (hL c hc)]

theorem count_lift_off (q r x : Nat) (L : List Cls) (h : x % q ≠ r % q) :
    count (L.map (lift q r)) x = 0 := by
  unfold count
  rw [List.countP_eq_zero]
  intro c hc hm
  simp only [List.mem_map] at hc
  obtain ⟨c', _, rfl⟩ := hc
  exact h (mem_lift_mod q r x c' hm)

theorem nodup_map_mul (q : Nat) (hq : 0 < q) (M : List Nat) (h : M.Nodup) : (M.map (q * ·)).Nodup := by
  unfold List.Nodup at *
  rw [List.pairwise_map]
  refine h.imp ?_
  intro a b hab heq
  exact hab (Nat.eq_of_mul_eq_mul_left hq heq)

theorem map_snd_lift (q r : Nat) (L : List Cls) :
    (L.map (lift q r)).map Prod.snd = (L.map Prod.snd).map (q * ·) := by
  simp [List.map_map, Function.comp_def, lift]

/-! ## The N3 doubling step -/

theorem n3_step (a : Nat) (ha : 6 ≤ a) (h : HasN3 (a / 2)) : HasN3 a := by
  obtain ⟨L, hL, hf⟩ := h
  refine ⟨(1, 2) :: L.map (lift 2 2), ⟨?_, ?_, ?_, ?_⟩, ?_⟩
  · intro c hc
    simp only [List.mem_cons, List.mem_map] at hc
    rcases hc with rfl | ⟨c', hc', rfl⟩
    · decide
    · have := hL.norm c' hc'; simp only [lift]; omega
  · intro c hc
    simp only [List.mem_cons, List.mem_map] at hc
    rcases hc with rfl | ⟨c', hc', rfl⟩
    · simp; omega
    · have := hL.hits c' hc'; have := hL.norm c' hc'; simp only [lift]; omega
  · rw [List.map_cons, map_snd_lift]
    refine List.nodup_cons.2 ⟨?_, nodup_map_mul 2 (by decide) _ hL.nodup⟩
    intro hm
    simp only [List.mem_map] at hm
    obtain ⟨d, hd, hd2⟩ := hm
    obtain ⟨c', hc', rfl⟩ := hd
    have := hL.norm c' hc'
    omega
  · intro x hx1 hxn
    unfold count
    rw [List.countP_cons]
    have hc : ∀ c ∈ L, 1 ≤ c.1 := fun c hc => (hL.norm c hc).2.1
    by_cases hodd : x % 2 = 1
    · have h0 := count_lift_off 2 2 x L (by omega)
      unfold count at h0
      have hm : mem x (1, 2) = true := (mem_iff _ _).2 ⟨x / 2, by simp; omega⟩
      simp [h0, hm]
    · have hx : x = 2 + 2 * (x / 2 - 1) := by omega
      have h1 := count_lift 2 2 (x / 2) L (by decide) (by omega) hc
      rw [← hx, hL.exact (x / 2) (by omega) (by omega)] at h1
      unfold count at h1
      have hm : mem x (1, 2) = false := by
        cases hmx : mem x (1, 2)
        · rfl
        · obtain ⟨k, hk⟩ := (mem_iff _ _).1 hmx; simp at hk; omega
      simp [h1, hm]
  · intro c hc
    simp only [List.mem_cons, List.mem_map] at hc
    rcases hc with rfl | ⟨c', hc', rfl⟩
    · decide
    · have := hf c' hc'; simp only [lift]; omega

theorem n3_all (base : ∀ a, 41 ≤ a → a ≤ 81 → HasN3 a) : ∀ a, 41 ≤ a → HasN3 a
  | a, ha =>
    if h : a ≤ 81 then base a ha h
    else n3_step a (by omega) (n3_all base (a / 2) (by omega))
termination_by a => a
decreasing_by omega

/-! ## The M3 three-lane step -/

theorem m3_step (n : Nat) (hn : 6 ≤ n)
    (h1 : HasM3 ((n - 1) / 3 + 1)) (h2 : HasN3 ((n - 2) / 3 + 1)) : HasM3 n := by
  obtain ⟨L1, hL1, hf1⟩ := h1
  obtain ⟨L2, hL2, hf2⟩ := h2
  refine ⟨L1.map (lift 3 1) ++ L2.map (lift 3 2) ++ [(3, 3)], ⟨?_, ?_, ?_, ?_⟩, ?_⟩
  · intro c hc
    simp only [List.mem_append, List.mem_map, List.mem_singleton] at hc
    rcases hc with (⟨c', hc', rfl⟩ | ⟨c', hc', rfl⟩) | rfl
    · have := hL1.norm c' hc'; simp only [lift]; omega
    · have := hL2.norm c' hc'; simp only [lift]; omega
    · decide
  · intro c hc
    simp only [List.mem_append, List.mem_map, List.mem_singleton] at hc
    rcases hc with (⟨c', hc', rfl⟩ | ⟨c', hc', rfl⟩) | rfl
    · have := hL1.hits c' hc'; have := hL1.norm c' hc'; simp only [lift]; omega
    · have := hL2.hits c' hc'; have := hL2.norm c' hc'; simp only [lift]; omega
    · simp; omega
  · rw [List.map_append, List.map_append, map_snd_lift, map_snd_lift]
    unfold List.Nodup
    rw [List.pairwise_append, List.pairwise_append]
    refine ⟨⟨nodup_map_mul 3 (by decide) _ hL1.nodup, nodup_map_mul 3 (by decide) _ hL2.nodup, ?_⟩,
      List.pairwise_singleton _ _, ?_⟩
    · intro a ha b hb hab
      obtain ⟨d1, hd1, rfl⟩ := List.mem_map.1 ha
      obtain ⟨d2, hd2, rfl⟩ := List.mem_map.1 hb
      obtain ⟨c1, hc1, rfl⟩ := List.mem_map.1 hd1
      obtain ⟨c2, hc2, rfl⟩ := List.mem_map.1 hd2
      have := hf1 c1 hc1; have := hf2 c2 hc2
      omega
    · intro a ha b hb hab
      simp only [List.map_cons, List.map_nil, List.mem_singleton] at hb
      subst hb
      simp only [List.mem_append, List.mem_map] at ha
      rcases ha with ⟨d, hd, rfl⟩ | ⟨d, hd, rfl⟩
      · obtain ⟨c, hc, rfl⟩ := hd
        have := hL1.norm c hc; omega
      · obtain ⟨c, hc, rfl⟩ := hd
        have := hL2.norm c hc; omega
  · intro x hx1 hxn
    unfold count
    rw [List.countP_append, List.countP_append]
    have hc1 : ∀ c ∈ L1, 1 ≤ c.1 := fun c hc => (hL1.norm c hc).2.1
    have hc2 : ∀ c ∈ L2, 1 ≤ c.1 := fun c hc => (hL2.norm c hc).2.1
    have e3 : ∀ b, mem x (3, 3) = b → (x % 3 = 0 ↔ b = true) := by
      intro b hb
      subst hb
      rw [mem_iff]
      constructor
      · intro h; exact ⟨x / 3 - 1, by simp; omega⟩
      · rintro ⟨k, hk⟩; simp at hk; omega
    have h3 := e3 _ rfl
    have c3 : List.countP (mem x) [(3, 3)] = if x % 3 = 0 then 1 else 0 := by
      simp only [List.countP_cons, List.countP_nil]
      by_cases h : x % 3 = 0
      · simp [h3.1 h, h]
      · have : mem x (3, 3) = false := by
          cases hb : mem x (3, 3)
          · rfl
          · exact absurd (h3.2 hb) h
        simp [this, h]
    rw [c3]
    have o1 := count_lift_off 3 1 x L1
    have o2 := count_lift_off 3 2 x L2
    unfold count at o1 o2
    by_cases r1 : x % 3 = 1
    · have hx : x = 1 + 3 * ((x - 1) / 3 + 1 - 1) := by omega
      have h1 := count_lift 3 1 ((x - 1) / 3 + 1) L1 (by decide) (by omega) hc1
      rw [← hx, hL1.exact _ (by omega) (by omega)] at h1
      unfold count at h1
      rw [h1, o2 (by omega)]; simp [r1]
    · by_cases r2 : x % 3 = 2
      · have hx : x = 2 + 3 * ((x - 2) / 3 + 1 - 1) := by omega
        have h2 := count_lift 3 2 ((x - 2) / 3 + 1) L2 (by decide) (by omega) hc2
        rw [← hx, hL2.exact _ (by omega) (by omega)] at h2
        unfold count at h2
        rw [h2, o1 (by omega)]; simp [r2]
      · have r0 : x % 3 = 0 := by omega
        rw [o1 (by omega), o2 (by omega)]; simp [r0]
  · intro c hc
    simp only [List.mem_append, List.mem_map, List.mem_singleton] at hc
    rcases hc with (⟨c', hc', rfl⟩ | ⟨c', hc', rfl⟩) | rfl
    · simp only [lift]; omega
    · simp only [lift]; omega
    · decide

theorem m3_all (baseN3 : ∀ a, 41 ≤ a → a ≤ 81 → HasN3 a)
    (baseM3 : ∀ n, 109 ≤ n → n ≤ 326 → HasM3 n) : ∀ n, 109 ≤ n → HasM3 n
  | n, hn =>
    if h : n ≤ 326 then baseM3 n hn h
    else m3_step n (by omega) (m3_all baseN3 baseM3 ((n - 1) / 3 + 1) (by omega))
      (n3_all baseN3 _ (by omega))
termination_by n => n
decreasing_by omega

/-- **Main theorem, conditional on the finite hypothesis H351.** -/
theorem main_of_bases (baseN3 : ∀ a, 41 ≤ a → a ≤ 81 → HasN3 a)
    (baseM3 : ∀ n, 109 ≤ n → n ≤ 326 → HasM3 n)
    (baseP : ∀ n, 17 ≤ n → n ≤ 108 → HasP n) : ∀ n, 17 ≤ n → HasP n := by
  intro n hn
  by_cases h : n ≤ 108
  · exact baseP n hn h
  · obtain ⟨L, hL, hf⟩ := m3_all baseN3 baseM3 n (by omega)
    refine ⟨L, hL, fun c hc => ?_⟩
    have := hf c hc; have := (hL.norm c hc).1
    omega

/-! ## Executable checker, proved sound

Written with `Nat.ble`/`Nat.beq` and structural recursion so that the kernel (`decide +kernel`) evaluates
it with its built-in GMP arithmetic. -/

def cnt : List Cls → Nat → Nat
  | [], _ => 0
  | c :: L, x => bif mem x c then cnt L x + 1 else cnt L x

theorem cnt_eq (L : List Cls) (x : Nat) : cnt L x = count L x := by
  induction L with
  | nil => rfl
  | cons c L ih =>
    unfold cnt count; rw [List.countP_cons, ← count, ← ih]
    cases mem x c <;> simp

/-- Every `y ∈ [x, x + k)` lies in exactly one class of `L`. -/
def allX (L : List Cls) : Nat → Nat → Bool
  | 0, _ => true
  | k + 1, x => Nat.beq (cnt L x) 1 && allX L k (x + 1)

theorem allX_sound (L : List Cls) : ∀ k x, allX L k x = true → ∀ y, x ≤ y → y < x + k → count L y = 1
  | 0, _, _, _, _, _ => by omega
  | k + 1, x, h, y, h1, h2 => by
    simp only [allX, Bool.and_eq_true, Nat.beq_eq] at h
    by_cases hy : y = x
    · subst hy; rw [← cnt_eq]; exact h.1
    · exact allX_sound L k (x + 1) h.2 y (by omega) (by omega)

def distinct : List Nat → Bool
  | [] => true
  | a :: l => l.all (fun b => !Nat.beq a b) && distinct l

theorem distinct_sound : ∀ l : List Nat, distinct l = true → l.Nodup
  | [], _ => List.nodup_nil
  | a :: l, h => by
    simp only [distinct, Bool.and_eq_true, List.all_eq_true, Bool.not_eq_true'] at h
    refine List.nodup_cons.2 ⟨fun ha => ?_, distinct_sound l h.2⟩
    have := h.1 a ha
    rw [Nat.beq_refl] at this
    exact Bool.noConfusion this

def checkCover (n : Nat) (L : List Cls) (fam : Nat → Bool) : Bool :=
  L.all (fun c => Nat.ble 2 c.2 && Nat.ble 1 c.1 && Nat.ble c.1 c.2 && Nat.ble (c.1 + c.2) n && fam c.2) &&
    distinct (L.map Prod.snd) && allX L n 1

theorem checkCover_sound (n : Nat) (L : List Cls) (fam : Nat → Bool)
    (h : checkCover n L fam = true) : IsCover n L ∧ ∀ c ∈ L, fam c.2 = true := by
  simp only [checkCover, Bool.and_eq_true, List.all_eq_true, Nat.ble_eq] at h
  obtain ⟨⟨hall, hnd⟩, hex⟩ := h
  refine ⟨⟨fun c hc => ?_, fun c hc => ?_, distinct_sound _ hnd,
    fun x h1 h2 => allX_sound L n 1 hex x h1 (by omega)⟩, fun c hc => ?_⟩
  · have := hall c hc; exact ⟨this.1.1.1.1, this.1.1.1.2, this.1.1.2⟩
  · exact (hall c hc).1.2
  · exact (hall c hc).2

def n3fam (m : Nat) : Bool := !Nat.beq (m % 3) 0
def m3fam (m : Nat) : Bool := Nat.beq (m % 3) 0
def pfam (m : Nat) : Bool := Nat.ble 3 m

theorem n3fam_iff (m : Nat) : n3fam m = true ↔ m % 3 ≠ 0 := by
  unfold n3fam
  cases h : Nat.beq (m % 3) 0
  · simp only [Bool.not_false, true_iff]; intro h'; rw [h', Nat.beq_refl] at h; exact Bool.noConfusion h
  · simp only [Bool.not_true, Bool.false_eq_true, false_iff, Classical.not_not]; exact Nat.eq_of_beq_eq_true h

theorem m3fam_iff (m : Nat) : m3fam m = true ↔ m % 3 = 0 := by
  unfold m3fam; rw [Nat.beq_eq]

theorem pfam_iff (m : Nat) : pfam m = true ↔ 3 ≤ m := by
  unfold pfam; rw [Nat.ble_eq]

/-- `table` holds a valid certificate of family `fam` for every length in `[lo, lo + k)`. -/
def checkRange (table : List (Nat × List Cls)) (fam : Nat → Bool) : Nat → Nat → Bool
  | _, 0 => true
  | lo, k + 1 =>
    (match table.lookup lo with
     | some L => checkCover lo L fam
     | none => false) && checkRange table fam (lo + 1) k

theorem checkRange_append (table : List (Nat × List Cls)) (fam : Nat → Bool) :
    ∀ a lo b, checkRange table fam lo a = true → checkRange table fam (lo + a) b = true →
      checkRange table fam lo (a + b) = true
  | 0, lo, b, _, h => by simpa using h
  | a + 1, lo, b, h1, h2 => by
    rw [Nat.add_right_comm]
    simp only [checkRange, Bool.and_eq_true] at h1 ⊢
    exact ⟨h1.1, checkRange_append table fam a (lo + 1) b h1.2 (by rw [Nat.add_right_comm, Nat.add_assoc]; exact h2)⟩

theorem checkRange_sound (table : List (Nat × List Cls)) (fam : Nat → Bool) :
    ∀ k lo, checkRange table fam lo k = true → ∀ n, lo ≤ n → n < lo + k →
      ∃ L, IsCover n L ∧ ∀ c ∈ L, fam c.2 = true
  | 0, _, _, _, _, _ => by omega
  | k + 1, lo, h, n, h1, h2 => by
    simp only [checkRange, Bool.and_eq_true] at h
    by_cases hn : n = lo
    · subst hn
      revert h
      cases hl : table.lookup n with
      | none => simp
      | some L => intro h; exact ⟨L, checkCover_sound n L fam h.1⟩
    · exact checkRange_sound table fam k (lo + 1) h.2 n (by omega) (by omega)

end P05
