import Spec.Digits

/-! The table from bytes to EBCDIC undoes the one from EBCDIC. In a file of its own: the kernel needs several seconds. -/

namespace Spec
open Core

theorem ebcdic_table : (List.range 256).all (fun i => ebcdicTable[(latinTable[i]!).toNat]! == UInt8.ofNat i) = true := by
  decide +kernel

theorem ebcdic_back (b : Bytes) : toEbcdic (ofEbcdic b) = b := by
  unfold toEbcdic ofEbcdic
  rw [List.map_map]; conv => rhs; rw [← List.map_id b]
  apply List.map_congr_left
  intro c _
  have := List.all_eq_true.mp ebcdic_table c.toNat (List.mem_range.mpr c.toNat_lt)
  simpa using this

theorem ebcdic_digits : (List.range 10).all (fun d => (ebcdicTable[(chr d).toNat]!).toNat == 0xF0 + d &&
    (ebcdicTable[(zoneDigit true (chr d)).toNat]!).toNat == 0xD0 + d &&
    (ebcdicTable[(zoneDigit false (chr d)).toNat]!).toNat == 0xC0 + d) = true := by decide +kernel

theorem ebcdic_digit {d : Nat} (h : d ≤ 9) : (ebcdicTable[(chr d).toNat]!).toNat = 0xF0 + d := by
  have := List.all_eq_true.mp ebcdic_digits d (List.mem_range.mpr (by omega))
  simp only [Bool.and_eq_true, beq_iff_eq] at this; exact this.1.1

theorem ebcdic_zone {d : Nat} (h : d ≤ 9) (neg : Bool) :
    (ebcdicTable[(zoneDigit neg (chr d)).toNat]!).toNat = (if neg then 0xD0 else 0xC0) + d := by
  have := List.all_eq_true.mp ebcdic_digits d (List.mem_range.mpr (by omega))
  simp only [Bool.and_eq_true, beq_iff_eq] at this
  cases neg
  · exact this.2
  · exact this.1.2

/-- Which character has a zone and a digit in EBCDIC. -/
theorem ebcdic_only : (List.range 256).all (fun c => (List.range 10).all fun d =>
    ((ebcdicTable[c]!).toNat != 0xF0 + d || UInt8.ofNat c == chr d) &&
    ((ebcdicTable[c]!).toNat != 0xD0 + d || UInt8.ofNat c == zoneDigit true (chr d)) &&
    ((ebcdicTable[c]!).toNat != 0xC0 + d || UInt8.ofNat c == zoneDigit false (chr d))) = true := by decide +kernel

theorem of_ebcdic {c : UInt8} {d : Nat} (h : d ≤ 9) :
    ((ebcdicTable[c.toNat]!).toNat = 0xF0 + d → c = chr d) ∧
    (∀ neg : Bool, (ebcdicTable[c.toNat]!).toNat = (if neg then 0xD0 else 0xC0) + d → c = zoneDigit neg (chr d)) := by
  have := List.all_eq_true.mp (List.all_eq_true.mp ebcdic_only c.toNat (List.mem_range.mpr c.toNat_lt)) d (List.mem_range.mpr (by omega))
  simp only [Bool.and_eq_true, Bool.or_eq_true, bne_iff_ne, beq_iff_eq, UInt8.ofNat_toNat] at this
  obtain ⟨⟨a, b⟩, e⟩ := this
  refine ⟨fun h => a.resolve_left (fun n => n h), fun neg h => ?_⟩
  cases neg
  · exact e.resolve_left fun n => n h
  · exact b.resolve_left fun n => n h

end Spec
