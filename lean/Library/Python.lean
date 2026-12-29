import Library.Semantics

/-! The calculations of runtimes/python/cobolrt.py. Written by checks/python_library.py: do not change it by hand. -/

set_option linter.unusedVariables false

namespace Library

def QUOTIENT_DECIMALS : Int := 38

def MAX_EXPONENT : Int := 9999

def TO_EBCDIC : Octets := [0, 1, 2, 3, 55, 45, 46, 47, 22, 5, 37, 11, 12, 13, 14, 15, 16, 17, 18, 19, 60, 61, 50, 38, 24, 25, 63, 39, 28, 29, 30, 31, 64, 90, 127, 123, 91, 108, 80, 125, 77, 93, 92, 78, 107, 96, 75, 97, 240, 241, 242, 243, 244, 245, 246, 247, 248, 249, 122, 94, 76, 126, 110, 111, 124, 193, 194, 195, 196, 197, 198, 199, 200, 201, 209, 210, 211, 212, 213, 214, 215, 216, 217, 226, 227, 228, 229, 230, 231, 232, 233, 186, 224, 187, 176, 109, 121, 129, 130, 131, 132, 133, 134, 135, 136, 137, 145, 146, 147, 148, 149, 150, 151, 152, 153, 162, 163, 164, 165, 166, 167, 168, 169, 192, 79, 208, 161, 7, 32, 33, 34, 35, 36, 21, 6, 23, 40, 41, 42, 43, 44, 9, 10, 27, 48, 49, 26, 51, 52, 53, 54, 8, 56, 57, 58, 59, 4, 20, 62, 255, 65, 170, 74, 177, 159, 178, 106, 181, 189, 180, 154, 138, 95, 202, 175, 188, 144, 143, 234, 250, 190, 160, 182, 179, 157, 218, 155, 139, 183, 184, 185, 171, 100, 101, 98, 102, 99, 103, 158, 104, 116, 113, 114, 115, 120, 117, 118, 119, 172, 105, 237, 238, 235, 239, 236, 191, 128, 253, 254, 251, 252, 173, 174, 89, 68, 69, 66, 70, 67, 71, 156, 72, 84, 81, 82, 83, 88, 85, 86, 87, 140, 73, 205, 206, 203, 207, 204, 225, 112, 221, 222, 219, 220, 141, 142, 223]

def OF_EBCDIC : Octets := [0, 1, 2, 3, 156, 9, 134, 127, 151, 141, 142, 11, 12, 13, 14, 15, 16, 17, 18, 19, 157, 133, 8, 135, 24, 25, 146, 143, 28, 29, 30, 31, 128, 129, 130, 131, 132, 10, 23, 27, 136, 137, 138, 139, 140, 5, 6, 7, 144, 145, 22, 147, 148, 149, 150, 4, 152, 153, 154, 155, 20, 21, 158, 26, 32, 160, 226, 228, 224, 225, 227, 229, 231, 241, 162, 46, 60, 40, 43, 124, 38, 233, 234, 235, 232, 237, 238, 239, 236, 223, 33, 36, 42, 41, 59, 172, 45, 47, 194, 196, 192, 193, 195, 197, 199, 209, 166, 44, 37, 95, 62, 63, 248, 201, 202, 203, 200, 205, 206, 207, 204, 96, 58, 35, 64, 39, 61, 34, 216, 97, 98, 99, 100, 101, 102, 103, 104, 105, 171, 187, 240, 253, 254, 177, 176, 106, 107, 108, 109, 110, 111, 112, 113, 114, 170, 186, 230, 184, 198, 164, 181, 126, 115, 116, 117, 118, 119, 120, 121, 122, 161, 191, 208, 221, 222, 174, 94, 163, 165, 183, 169, 167, 182, 188, 189, 190, 91, 93, 175, 168, 180, 215, 123, 65, 66, 67, 68, 69, 70, 71, 72, 73, 173, 244, 246, 242, 243, 245, 125, 74, 75, 76, 77, 78, 79, 80, 81, 82, 185, 251, 252, 249, 250, 255, 92, 247, 83, 84, 85, 86, 87, 88, 89, 90, 178, 212, 214, 210, 211, 213, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 179, 219, 220, 217, 218, 159]

def PLUS : Octets := [123, 65, 66, 67, 68, 69, 70, 71, 72, 73]

def MINUS : Octets := [125, 74, 75, 76, 77, 78, 79, 80, 81, 82]

def SIGNED_LAST : List (Int × (Int × Int)) := [(48, (1, 0)), (49, (1, 1)), (50, (1, 2)), (51, (1, 3)), (52, (1, 4)), (53, (1, 5)), (54, (1, 6)), (55, (1, 7)), (56, (1, 8)), (57, (1, 9)), (112, (-1, 0)), (113, (-1, 1)), (114, (-1, 2)), (115, (-1, 3)), (116, (-1, 4)), (117, (-1, 5)), (118, (-1, 6)), (119, (-1, 7)), (120, (-1, 8)), (121, (-1, 9))]

def ZONE_LAST : List (Int × (Int × Int)) := [(48, (1, 0)), (49, (1, 1)), (50, (1, 2)), (51, (1, 3)), (52, (1, 4)), (53, (1, 5)), (54, (1, 6)), (55, (1, 7)), (56, (1, 8)), (57, (1, 9)), (123, (1, 0)), (65, (1, 1)), (66, (1, 2)), (67, (1, 3)), (68, (1, 4)), (69, (1, 5)), (70, (1, 6)), (71, (1, 7)), (72, (1, 8)), (73, (1, 9)), (125, (-1, 0)), (74, (-1, 1)), (75, (-1, 2)), (76, (-1, 3)), (77, (-1, 4)), (78, (-1, 5)), (79, (-1, 6)), (80, (-1, 7)), (81, (-1, 8)), (82, (-1, 9))]

/-- `_size` -/
def py_size (fuel : Nat) (digits : Int) (usage : String) : R Int := do
  let t10 ← (if ((usage == "disp" || usage == "lead" || usage == "zdisp" || usage == "zlead")) then (do pure (digits)) else (do let t9 ← (if ((usage == "sepT" || usage == "sepL")) then (do pure ((digits + (1 : Int)))) else (do let t8 ← (if ((usage == "comp3" || usage == "zcomp3")) then (do let t1 ← floordiv digits (2 : Int); pure ((t1 + (1 : Int)))) else (do let t7 ← (if ((usage == "zcomp" || usage == "zcomp5")) then (do let t3 ← (if (decide (digits ≤ (4 : Int))) then (do pure ((2 : Int))) else (do let t2 ← (if (decide (digits ≤ (9 : Int))) then (do pure ((4 : Int))) else (do pure ((8 : Int))) : R Int); pure (t2)) : R Int); pure (t3)) else (do let t6 ← (if (decide (digits ≤ (2 : Int))) then (do pure ((1 : Int))) else (do let t5 ← (if (decide (digits ≤ (4 : Int))) then (do pure ((2 : Int))) else (do let t4 ← (if (decide (digits ≤ (9 : Int))) then (do pure ((4 : Int))) else (do pure ((8 : Int))) : R Int); pure (t4)) : R Int); pure (t5)) : R Int); pure (t6)) : R Int); pure (t7)) : R Int); pure (t8)) : R Int); pure (t9)) : R Int)
  pure t10

/-- `_tdiv` -/
def py_tdiv (fuel : Nat) (a : Int) (b : Int) : R Int := do
  if ((decide (a ≥ (0 : Int))) && (decide (b > (0 : Int)))) then
    let t1 ← floordiv a b
    pure t1
  else
    let t2 ← floordiv (absolute a) (absolute b)
    let q := t2
    let t3 ← (if (decide ((decide (a < (0 : Int))) = (decide (b < (0 : Int))))) then (do pure (q)) else (do pure ((-q))) : R Int)
    pure t3

/-- `_chop` -/
def py_chop (fuel : Nat) (n : Int) (d : Int) : R Int := do
  let t1 ← floordiv (absolute n) (absolute d)
  let q := t1
  let t2 ← (if (decide ((decide (n < (0 : Int))) = (decide (d < (0 : Int))))) then (do pure (q)) else (do pure ((-q))) : R Int)
  pure t2

/-- `_tidy` -/
def py_tidy (fuel : Nat) (n : Int) (s : Int) : R (Int × Int) := do
  let z ← loop fuel (fun z => do
      let n := z.1
      let s := z.2
      let t2 ← (if (decide (s > (0 : Int))) then (do let t1 ← mod n (10 : Int); pure (decide (t1 = (0 : Int)))) else pure false : R Bool)
      pure t2)
    (fun z => do
      let n := z.1
      let s := z.2
      let t3 ← floordiv n (10 : Int)
      let n := t3
      let s := (s - (1 : Int))
      pure (n, s))
    (n, s)
  let n := z.1
  let s := z.2
  pure (n, s)

/-- `_near` -/
def py_near (fuel : Nat) (n : Int) (d : Int) : R Int := do
  let t1 ← floordiv (((2 : Int) * n) + d) ((2 : Int) * d)
  pure t1

/-- `_round` -/
def py_round (fuel : Nat) (n : Int) (s : Int) (t : Int) : R (Int × Int) := do
  if (decide (s ≤ t)) then
    pure (n, s)
  else
    let t1 ← pow (10 : Int) (s - t)
    let unit := t1
    let t2 ← py_near fuel (absolute n) unit
    let q := t2
    let t3 ← (if (decide (n < (0 : Int))) then (do pure ((-q))) else (do pure (q)) : R Int)
    pure (t3, t)

/-- `_fits` -/
def py_fits (fuel : Nat) (k : Format) (n : Int) : R Bool := do
  if ((k.usage == "comp5" || k.usage == "compx" || k.usage == "index" || k.usage == "zcomp5")) then
    let t1 ← (if k.signed then (do pure (n)) else (do pure ((absolute n))) : R Int)
    let m := t1
    pure (decide ((bitLength m) ≤ ((k.size * (8 : Int)) - (ofBool k.signed))))
  else
    let t2 ← pow (10 : Int) k.digits
    pure (decide ((absolute n) < t2))

/-- `_kept` -/
def py_kept (fuel : Nat) (k : Format) (n : Int) (s : Int) (mode : String) : R Int := do
  let neg := (decide (n < (0 : Int)))
  if ((mode == "rounded" || mode == "checked_rounded")) then
    let t1 ← py_round fuel n s k.scale
    let n := t1.1
    let s := t1.2
    let t5 ← (if (decide (s ≤ k.scale)) then (do let t2 ← pow (10 : Int) (k.scale - s); pure ((n * t2))) else (do let t3 ← pow (10 : Int) (s - k.scale); let t4 ← py_tdiv fuel n t3; pure (t4)) : R Int)
    let n := t5
    let t7 ← (if ((mode == "checked" || mode == "checked_rounded")) then (do let t6 ← py_fits fuel k n; pure (!t6)) else pure false : R Bool)
    if t7 then
      throw .size
    else
      let t12 ← (if neg then (do let t11 ← (if k.signed then (do let t10 ← (if (!(k.usage == "comp" || k.usage == "comp5" || k.usage == "compx" || k.usage == "index" || k.usage == "zcomp" || k.usage == "zcomp5")) then (do let t8 ← pow (10 : Int) k.digits; let t9 ← mod (absolute n) t8; pure (decide (t9 = (0 : Int)))) else pure false : R Bool); pure t10) else pure false : R Bool); pure t11) else pure false : R Bool)
      let lost := t12
      if (lost && ((decide (mode = "value")) || ((decide (mode = "rounded")) && (decide (n ≠ 0))))) then
        throw .cobol
      else
        let t15 ← (if ((k.usage == "comp" || k.usage == "compx")) then (do let t14 ← (if (decide (mode = "value")) then (do let t13 ← pow (2 : Int) (64 : Int); pure (decide ((absolute n) ≥ t13))) else pure false : R Bool); pure t14) else pure false : R Bool)
        if t15 then
          throw .cobol
        else
          pure n
  else
    let t19 ← (if (decide (s ≤ k.scale)) then (do let t16 ← pow (10 : Int) (k.scale - s); pure ((n * t16))) else (do let t17 ← pow (10 : Int) (s - k.scale); let t18 ← py_tdiv fuel n t17; pure (t18)) : R Int)
    let n := t19
    let t21 ← (if ((mode == "checked" || mode == "checked_rounded")) then (do let t20 ← py_fits fuel k n; pure (!t20)) else pure false : R Bool)
    if t21 then
      throw .size
    else
      let t26 ← (if neg then (do let t25 ← (if k.signed then (do let t24 ← (if (!(k.usage == "comp" || k.usage == "comp5" || k.usage == "compx" || k.usage == "index" || k.usage == "zcomp" || k.usage == "zcomp5")) then (do let t22 ← pow (10 : Int) k.digits; let t23 ← mod (absolute n) t22; pure (decide (t23 = (0 : Int)))) else pure false : R Bool); pure t24) else pure false : R Bool); pure t25) else pure false : R Bool)
      let lost := t26
      if (lost && ((decide (mode = "value")) || ((decide (mode = "rounded")) && (decide (n ≠ 0))))) then
        throw .cobol
      else
        let t29 ← (if ((k.usage == "comp" || k.usage == "compx")) then (do let t28 ← (if (decide (mode = "value")) then (do let t27 ← pow (2 : Int) (64 : Int); pure (decide ((absolute n) ≥ t27))) else pure false : R Bool); pure t28) else pure false : R Bool)
        if t29 then
          throw .cobol
        else
          pure n

/-- `_put_num` -/
def py_put_num (fuel : Nat) (k : Format) (n : Int) : R Octets := do
  let neg := ((decide (n < (0 : Int))) && k.signed)
  if (decide (k.usage = "zcomp5")) then
    let t1 ← (if k.signed then (do pure (n)) else (do pure ((absolute n))) : R Int)
    let t2 ← pow (256 : Int) k.size
    let t3 ← mod t1 t2
    let m := t3
    let t4 ← toBytes m k.size "big" false
    let t5 ← translate t4 OF_EBCDIC
    pure t5
  else
    if ((k.usage == "comp5" || k.usage == "compx" || k.usage == "index")) then
      let t6 ← (if k.signed then (do pure (n)) else (do pure ((absolute n))) : R Int)
      let t7 ← pow (256 : Int) k.size
      let t8 ← mod t6 t7
      let m := t8
      let t9 ← (if (decide (k.usage = "compx")) then (do pure ("big")) else (do pure ("little")) : R String)
      let t10 ← toBytes m k.size t9 false
      pure t10
    else
      let t11 ← pow (10 : Int) k.digits
      let t12 ← mod (absolute n) t11
      let m := t12
      if (decide (k.usage = "comp")) then
        let t13 ← (if neg then (do pure ((-m))) else (do pure (m)) : R Int)
        let t14 ← toBytes t13 k.size "big" k.signed
        pure t14
      else
        if (decide (k.usage = "zcomp")) then
          let t15 ← (if neg then (do pure ((-m))) else (do pure (m)) : R Int)
          let t16 ← toBytes t15 k.size "big" k.signed
          let t17 ← translate t16 OF_EBCDIC
          pure t17
        else
          if ((k.usage == "comp3" || k.usage == "zcomp3")) then
            let neg := (neg && (decide (m ≠ (0 : Int))))
            let t19 ← (if neg then (do pure ("d")) else (do let t18 ← (if k.signed then (do pure ("c")) else (do pure ("f")) : R String); pure (t18)) : R String)
            let t20 ← fromHex ((rjust (str m) ((k.size * (2 : Int)) - (1 : Int)) '0') ++ t19.toList)
            let b := t20
            let t22 ← (if (decide (k.usage = "zcomp3")) then (do let t21 ← translate b OF_EBCDIC; pure (t21)) else (do pure (b)) : R Octets)
            pure t22
          else
            let neg := (neg && (decide (m ≠ (0 : Int))))
            let d := (rjust (str m) k.digits '0')
            if (decide (k.usage = "sepT")) then
              let t23 ← (if neg then (do pure ("-")) else (do pure ("+")) : R String)
              let t24 ← encode (d ++ t23.toList)
              pure t24
            else
              if (decide (k.usage = "sepL")) then
                let t25 ← (if neg then (do pure ("-")) else (do pure ("+")) : R String)
                let t26 ← encode (t25.toList ++ d)
                pure t26
              else
                let t27 ← encode d
                let b := t27
                if ((k.usage == "zdisp" || k.usage == "zlead")) then
                  if k.signed then
                    let t28 ← (if (decide (k.usage = "zlead")) then (do pure ((0 : Int))) else (do pure ((-(1 : Int)))) : R Int)
                    let i := t28
                    let t29 ← (if neg then (do pure (MINUS)) else (do pure (PLUS)) : R Octets)
                    let t30 ← byteAt b i
                    let t31 ← byteAt t29 (t30 - (48 : Int))
                    let b ← setByte b i t31
                    pure b
                  else
                    pure b
                else
                  if neg then
                    let t32 ← (if (decide (k.usage = "lead")) then (do pure ((0 : Int))) else (do pure ((-(1 : Int)))) : R Int)
                    let t33 ← byteAt b t32
                    let t34 ← (if (decide (k.usage = "lead")) then (do pure ((0 : Int))) else (do pure ((-(1 : Int)))) : R Int)
                    let b ← setByte b t34 (t33 + (64 : Int))
                    pure b
                  else
                    pure b

/-- `_get_num` -/
def py_get_num (fuel : Nat) (k : Format) (b : Octets) : R Int := do
  if (!true) then
    throw .cobol
  else
    if ((k.usage == "zcomp" || k.usage == "zcomp5")) then
      let t1 ← translate b TO_EBCDIC
      let t2 ← fromBytes t1 "big" k.signed
      let n := t2
      let t4 ← (if (decide (k.usage = "zcomp")) then (do let t3 ← pow (10 : Int) k.digits; pure (decide ((absolute n) ≥ t3))) else pure false : R Bool)
      if t4 then
        throw .cobol
      else
        pure n
    else
      if ((k.usage == "comp" || k.usage == "comp5" || k.usage == "compx" || k.usage == "index")) then
        let t5 ← (if ((k.usage == "comp" || k.usage == "compx")) then (do pure ("big")) else (do pure ("little")) : R String)
        let t6 ← fromBytes b t5 k.signed
        pure t6
      else
        if ((k.usage == "comp3" || k.usage == "zcomp3")) then
          let t8 ← (if (decide (k.usage = "zcomp3")) then (do let t7 ← translate b TO_EBCDIC; pure (t7)) else (do pure (b)) : R Octets)
          let h := (hex t8)
          let t11 ← (if (!(textDigits (slice h none (some (-(1 : Int)))))) then pure true else (do let t9 ← textAt h (-(1 : Int)); let t10 ← charIn t9 ['c', 'd', 'f']; pure (!t10)) : R Bool)
          if t11 then
            throw .cobol
          else
            let t12 ← mod k.digits (2 : Int)
            let t14 ← (if (decide (t12 = (0 : Int))) then (do let t13 ← textAt h (0 : Int); pure (decide (t13 ≠ ['0']))) else pure false : R Bool)
            if t14 then
              throw .cobol
            else
              let t15 ← textAt h (-(1 : Int))
              if ((decide (t15 = ['d'])) && (!k.signed)) then
                throw .cobol
              else
                let t16 ← textAt h (-(1 : Int))
                let t19 ← (if (decide (t16 = ['d'])) then (do let t17 ← textInt (slice h none (some (-(1 : Int)))); pure ((-t17))) else (do let t18 ← textInt (slice h none (some (-(1 : Int)))); pure (t18)) : R Int)
                pure t19
        else
          let neg := false
          let b := b
          if ((k.usage == "sepT" || k.usage == "sepL")) then
            let t20 ← (if (decide (k.usage = "sepT")) then (do pure ((-(1 : Int)))) else (do pure ((0 : Int))) : R Int)
            let t21 ← popByte b t20
            let c := t21.1
            let b := t21.2
            let t22 ← byteIn c ([43, 45] : Octets)
            if (!t22) then
              throw .cobol
            else
              let neg := (decide (c = (45 : Int)))
              if (!(byteDigits b)) then
                throw .cobol
              else
                let t25 ← (if neg then (do let t23 ← bytesInt b; pure ((-t23))) else (do let t24 ← bytesInt b; pure (t24)) : R Int)
                pure t25
          else
            if ((k.usage == "zdisp" || k.usage == "zlead")) then
              let t26 ← (if (decide (k.usage = "zlead")) then (do pure ((0 : Int))) else (do pure ((-(1 : Int)))) : R Int)
              let i := t26
              let t29 ← (if k.signed then (do let t27 ← byteAt b i; let t28 ← byteIn t27 (PLUS ++ MINUS); pure (t28)) else pure false : R Bool)
              if t29 then
                let t30 ← byteAt b i
                let t31 ← byteIn t30 MINUS
                let neg := (t31)
                let t32 ← (if neg then (do pure (MINUS)) else (do pure (PLUS)) : R Octets)
                let t33 ← byteAt b i
                let t34 ← placeOf t32 t33
                let b ← setByte b i ((48 : Int) + t34)
                if (!(byteDigits b)) then
                  throw .cobol
                else
                  let t37 ← (if neg then (do let t35 ← bytesInt b; pure ((-t35))) else (do let t36 ← bytesInt b; pure (t36)) : R Int)
                  pure t37
              else
                if (!(byteDigits b)) then
                  throw .cobol
                else
                  let t40 ← (if neg then (do let t38 ← bytesInt b; pure ((-t38))) else (do let t39 ← bytesInt b; pure (t39)) : R Int)
                  pure t40
            else
              if k.signed then
                let t41 ← (if (decide (k.usage = "lead")) then (do pure ((0 : Int))) else (do pure ((-(1 : Int)))) : R Int)
                let i := t41
                let t42 ← byteAt b i
                if ((decide ((112 : Int) ≤ t42)) && (decide (t42 ≤ (121 : Int)))) then
                  let neg := true
                  let t43 ← byteAt b i
                  let b ← setByte b i (t43 - (64 : Int))
                  if (!(byteDigits b)) then
                    throw .cobol
                  else
                    let t46 ← (if neg then (do let t44 ← bytesInt b; pure ((-t44))) else (do let t45 ← bytesInt b; pure (t45)) : R Int)
                    pure t46
                else
                  if (!(byteDigits b)) then
                    throw .cobol
                  else
                    let t49 ← (if neg then (do let t47 ← bytesInt b; pure ((-t47))) else (do let t48 ← bytesInt b; pure (t48)) : R Int)
                    pure t49
              else
                if (!(byteDigits b)) then
                  throw .cobol
                else
                  let t52 ← (if neg then (do let t50 ← bytesInt b; pure ((-t50))) else (do let t51 ← bytesInt b; pure (t51)) : R Int)
                  pure t52

/-- `div` -/
def py_div (fuel : Nat) (a : Dec) (b : Dec) : R Dec := do
  -- a faster way is left out here: see `div_shortcut` in Correct.lean
  let v1 := (num a)
  let v2 := (num b)
  let n := v1.1
  let s := v1.2
  let m := v2.1
  let t := v2.2
  if (decide (m = (0 : Int))) then
    throw .size
  else
    if (decide (n = (0 : Int))) then
      pure (whole' (0 : Int))
    else
      let scale := (QUOTIENT_DECIMALS + (max (0 : Int) (s - t)))
      let t3 ← pow (10 : Int) ((scale + t) - s)
      let t4 ← py_chop fuel (n * t3) m
      pure (dec t4 scale)

/-- `argument_quotient` -/
def py_argument_quotient (fuel : Nat) (a : Dec) (b : Dec) (results : Int) : R Dec := do
  let v1 := (num a)
  let v2 := (num b)
  let n := v1.1
  let s := v1.2
  let m := v2.1
  let t := v2.2
  if (decide (m = (0 : Int))) then
    pure (whole' (0 : Int))
  else
    let t3 ← mod results (2 : Int)
    if (decide (t3 = (1 : Int))) then
      let t4 ← py_tidy fuel n s
      let n := t4.1
      let s := t4.2
      if (decide (results ≥ (2 : Int))) then
        let t5 ← py_tidy fuel m t
        let m := t5.1
        let t := t5.2
        let t6 ← py_div fuel (dec n s) (dec m t)
        pure t6
      else
        let t7 ← py_div fuel (dec n s) (dec m t)
        pure t7
    else
      if (decide (results ≥ (2 : Int))) then
        let t8 ← py_tidy fuel m t
        let m := t8.1
        let t := t8.2
        let t9 ← py_div fuel (dec n s) (dec m t)
        pure t9
      else
        let t10 ← py_div fuel (dec n s) (dec m t)
        pure t10

/-- `quotient` -/
def py_quotient (fuel : Nat) (a : Dec) (b : Dec) (decimals : Int) : R Dec := do
  let v1 := (num a)
  let v2 := (num b)
  let x := v1.1
  let s := v1.2
  let y := v2.1
  let t := v2.2
  if (decide (y = (0 : Int))) then
    throw .size
  else
    let t3 ← pow (10 : Int) (decimals + t)
    let t4 ← pow (10 : Int) s
    let t5 ← py_tdiv fuel (x * t3) (y * t4)
    pure (dec t5 decimals)

/-- `_low_digits` -/
def py_low_digits (fuel : Nat) (n : Int) (digits : Int) (decimals : Int) : R Dec := do
  let t1 ← pow (10 : Int) digits
  let t2 ← mod (absolute n) t1
  let kept := t2
  let t3 ← (if (decide (n < (0 : Int))) then (do pure ((-kept))) else (do pure (kept)) : R Int)
  pure (dec t3 decimals)

/-- `as_picture` -/
def py_as_picture (fuel : Nat) (a : Dec) (digits : Int) (decimals : Int) : R Dec := do
  let v1 := (num a)
  let n := v1.1
  let s := v1.2
  let t2 ← pow (10 : Int) decimals
  let t3 ← pow (10 : Int) s
  let t4 ← floordiv ((absolute n) * t2) t3
  let q := t4
  let t5 ← (if (decide (n < (0 : Int))) then (do pure ((-q))) else (do pure (q)) : R Int)
  let t6 ← py_low_digits fuel t5 digits decimals
  pure t6

/-- `as_picture_rounded` -/
def py_as_picture_rounded (fuel : Nat) (a : Dec) (digits : Int) (decimals : Int) : R Dec := do
  let v1 := (num a)
  let n := v1.1
  let s := v1.2
  let t2 ← pow (10 : Int) decimals
  let t3 ← pow (10 : Int) s
  let t4 ← pow (10 : Int) s
  let t5 ← floordiv ((((2 : Int) * (absolute n)) * t2) + t3) ((2 : Int) * t4)
  let q := t5
  let t6 ← (if (decide (n < (0 : Int))) then (do pure ((-q))) else (do pure (q)) : R Int)
  let t7 ← py_low_digits fuel t6 digits decimals
  pure t7

/-- `cut` -/
def py_cut (fuel : Nat) (a : Dec) (digits : Int) (decimals : Int) : R Dec := do
  let v1 := (num a)
  let n := v1.1
  let s := v1.2
  let t5 ← (if (decide (s ≤ decimals)) then (do let t2 ← pow (10 : Int) (decimals - s); pure ((n * t2))) else (do let t3 ← pow (10 : Int) (s - decimals); let t4 ← py_tdiv fuel n t3; pure (t4)) : R Int)
  let n := t5
  let t6 ← pow (10 : Int) (digits + decimals)
  if (decide ((absolute n) ≥ t6)) then
    throw .cobol
  else
    pure (dec n decimals)

/-- `remainder` -/
def py_remainder (fuel : Nat) (a : Dec) (b : Dec) (scale : Int) : R Dec := do
  let t1 ← py_div fuel a b
  let q := (num t1).1
  let u := (num t1).2
  let v2 := (num a)
  let v3 := (num b)
  let n := v2.1
  let s := v2.2
  let m := v3.1
  let t := v3.2
  if (decide (u > scale)) then
    let t5 ← pow (10 : Int) (u - scale)
    let t6 ← py_chop fuel q t5
    let v6 := t6
    let v7 := scale
    let q := v6
    let u := v7
    let out := (max s (u + t))
    let t8 ← pow (10 : Int) (out - s)
    let t9 ← pow (10 : Int) ((out - u) - t)
    pure (dec ((n * t8) - ((q * m) * t9)) out)
  else
    let out := (max s (u + t))
    let t10 ← pow (10 : Int) (out - s)
    let t11 ← pow (10 : Int) ((out - u) - t)
    pure (dec ((n * t10) - ((q * m) * t11)) out)

/-- `power` -/
def py_power (fuel : Nat) (a : Dec) (b : Dec) : R Dec := do
  let v1 := (num a)
  let v2 := (num b)
  let n := v1.1
  let s := v1.2
  let e := v2.1
  let t := v2.2
  if ((decide (n = (0 : Int))) && (decide (e ≠ (0 : Int)))) then
    pure (whole' (0 : Int))
  else
    let t3 ← py_tidy fuel e t
    let e := t3.1
    let t := t3.2
    if ((decide (t ≠ 0)) || ((decide (e < (0 : Int))) || (decide (e > MAX_EXPONENT)))) then
      throw .cobol
    else
      if (decide (e = (0 : Int))) then
        if (decide (n = (0 : Int))) then
          throw .cobol
        else
          pure (whole' (1 : Int))
      else
        let t4 ← py_tidy fuel n s
        let n := t4.1
        let s := t4.2
        let t5 ← pow n e
        pure (dec t5 (s * e))

/-- `_cmpdec` -/
def py_cmpdec (fuel : Nat) (a : Dec) (b : Dec) : R Int := do
  let v1 := (num a)
  let v2 := (num b)
  let x := v1.1
  let s := v1.2
  let y := v2.1
  let t := v2.2
  let m := (max s t)
  let t4 ← pow (10 : Int) (m - s)
  let v4 := (x * t4)
  let t6 ← pow (10 : Int) (m - t)
  let v6 := (y * t6)
  let x := v4
  let y := v6
  pure ((ofBool (decide (x > y))) - (ofBool (decide (x < y))))

/-- `floor` -/
def py_floor (fuel : Nat) (a : Dec) : R Dec := do
  let v1 := (num a)
  let n := v1.1
  let s := v1.2
  let t2 ← pow (10 : Int) s
  let t3 ← floordiv n t2
  pure (whole' t3)

/-- `intpart` -/
def py_intpart (fuel : Nat) (a : Dec) : R Dec := do
  let v1 := (num a)
  let n := v1.1
  let s := v1.2
  let t2 ← pow (10 : Int) s
  let t3 ← py_tdiv fuel n t2
  pure (whole' t3)

/-- `round_to` -/
def py_round_to (fuel : Nat) (a : Dec) (scale : Int) (mode : String) : R Dec := do
  let v1 := (num a)
  let n := v1.1
  let s := v1.2
  if (decide (s ≤ scale)) then
    pure a
  else
    let t2 ← pow (10 : Int) (s - scale)
    let unit := t2
    let t3 ← divmod (absolute n) unit
    let q := t3.1
    let r := t3.2
    let t6 ← (if (decide (((2 : Int) * r) > unit)) then pure true else (do let t5 ← (if (decide (((2 : Int) * r) = unit)) then (do let t4 ← mod q (2 : Int); pure (decide (t4 = (1 : Int)))) else pure false : R Bool); pure t5) : R Bool)
    let t7 ← lookup mode [("even", t6), ("near-zero", (decide (((2 : Int) * r) > unit))), ("away", (decide (r > (0 : Int)))), ("up", ((decide (r > (0 : Int))) && (decide (n > (0 : Int))))), ("down", ((decide (r > (0 : Int))) && (decide (n < (0 : Int)))))]
    let more := t7
    let t8 ← (if (decide (n < (0 : Int))) then (do pure ((-(1 : Int)))) else (do pure ((1 : Int))) : R Int)
    pure (dec ((q + (ofBool more)) * t8) scale)

/-- `within` -/
def py_within (fuel : Nat) (a : Dec) (digits : Int) : R Dec := do
  let v1 := (num a)
  let n := v1.1
  let s := v1.2
  let t2 ← pow (10 : Int) (digits + s)
  if (decide ((absolute n) ≥ t2)) then
    throw .cobol
  else
    pure a

/-- `whole_within` -/
def py_whole_within (fuel : Nat) (a : Dec) (digits : Int) (negative : Int) : R Dec := do
  let v1 := (num a)
  let n := v1.1
  let s := v1.2
  let t2 ← pow (10 : Int) s
  let t3 ← divmod n t2
  let whole := t3.1
  let rest := t3.2
  let t5 ← (if (decide (rest ≠ 0)) then pure true else (do let t4 ← pow (10 : Int) digits; pure ((decide ((absolute whole) ≥ t4)) || ((decide (whole < (0 : Int))) && (!(decide (negative ≠ 0)))))) : R Bool)
  if t5 then
    throw .cobol
  else
    pure (whole' whole)

/-- `fabs` -/
def py_fabs (fuel : Nat) (a : Dec) : R Dec := do
  let v1 := (num a)
  let n := v1.1
  let s := v1.2
  pure (dec (absolute n) s)

/-- `fmod` -/
def py_fmod (fuel : Nat) (a : Dec) (b : Dec) : R Dec := do
  -- a faster way is left out here: see `fmod_shortcut` in Correct.lean
  let v1 := (num a)
  let v2 := (num b)
  let x := v1.1
  let s := v1.2
  let y := v2.1
  let t := v2.2
  let u := (max s t)
  let t4 ← pow (10 : Int) (u - s)
  let v4 := (x * t4)
  let t6 ← pow (10 : Int) (u - t)
  let v6 := (y * t6)
  let x := v4
  let y := v6
  if (decide (y = (0 : Int))) then
    throw .cobol
  else
    let t7 ← floordiv x y
    let t8 ← py_tidy fuel (x - (y * t7)) u
    pure (dec t8.1 t8.2)

/-- `frem` -/
def py_frem (fuel : Nat) (a : Dec) (b : Dec) : R Dec := do
  let v1 := (num a)
  let v2 := (num b)
  let x := v1.1
  let s := v1.2
  let y := v2.1
  let t := v2.2
  let u := (max s t)
  let t4 ← pow (10 : Int) (u - s)
  let v4 := (x * t4)
  let t6 ← pow (10 : Int) (u - t)
  let v6 := (y * t6)
  let x := v4
  let y := v6
  if (decide (y = (0 : Int))) then
    throw .cobol
  else
    let t7 ← py_tdiv fuel x y
    let t8 ← py_tidy fuel (x - (y * t7)) u
    pure (dec t8.1 t8.2)

/-- `_value_of` -/
def py_value_of (fuel : Nat) (k : Format) : R (Option (Octets → R Value)) := do
  let v1 := k.size
  let v2 := k.scale
  let size := v1
  let scale := v2
  let t3 ← (if (decide (scale > (0 : Int))) then (do pure ((some (['E', '-'] ++ str scale)))) else (do pure (none)) : R (Option Text))
  let exponent := t3
  if ((k.usage == "comp3" || k.usage == "zcomp3")) then
    let t5 ← mod k.digits (2 : Int)
    let v5 := (decide (t5 = (0 : Int)))
    let t7 ← (if (decide (k.usage = "zcomp3")) then (do pure ((some TO_EBCDIC))) else (do pure (none)) : R (Option Octets))
    let v7 := t7
    let pad := v5
    let order := v7
    let t8 ← (if k.signed then (do pure ("cdf")) else (do pure ("cf")) : R String)
    let signs := t8
    let whole : Octets → R Value := fun b => do
        let t11 ← (if (order.any fun x => !x.isEmpty) then (do let t9 ← held order; let t10 ← translate b t9; pure (t10)) else (do pure (b)) : R Octets)
        let h := (hex t11)
        let v12 := (slice h none (some (-(1 : Int))))
        let t14 ← textAt h (-(1 : Int))
        let v14 := t14
        let d := v12
        let sign := v14
        let t19 ← (if (!(textDigits d)) then pure true else (do let t16 ← (if pad then (do let t15 ← textAt d (0 : Int); pure (decide (t15 ≠ ['0']))) else pure false : R Bool); let t18 ← (if t16 then pure true else (do let t17 ← charIn sign signs.toList; pure (!t17)) : R Bool); pure t18) : R Bool)
        if t19 then
          let t20 ← py_get_num fuel k b
          pure (Value.int t20)
        else
          if ((exponent.any fun x => !x.isEmpty) && (decide (sign ≠ ['d']))) then
            let t21 ← held exponent
            let t22 ← decimalText (d ++ t21)
            pure t22
          else
            let t25 ← (if (decide (sign = ['d'])) then (do let t23 ← textInt d; pure ((-t23))) else (do let t24 ← textInt d; pure (t24)) : R Int)
            pure (Value.int t25)
    if (!(decide (scale ≠ 0))) then
      pure (some whole)
    else
      let value : Octets → R Value := fun b => do
          let t26 ← whole b
          let n := t26
          let t29 ← (if ((isInt n)) then (do let t27 ← decimal n; let t28 ← scaleb t27 (-scale); pure (t28)) else (do pure (n)) : R Value)
          pure t29
      pure (some value)
  else
    if ((k.usage == "comp" || k.usage == "comp5" || k.usage == "compx" || k.usage == "index")) then
      let t30 ← (if ((k.usage == "comp" || k.usage == "compx")) then (do pure ("big")) else (do pure ("little")) : R String)
      let whole : Octets → R Value := fun b => do pure (Value.int (← fromBytes b t30 k.signed))
      if (!(decide (scale ≠ 0))) then
        pure (some whole)
      else
        let value : Octets → R Value := fun b => do
            let t31 ← whole b
            let n := t31
            let t34 ← (if ((isInt n)) then (do let t32 ← decimal n; let t33 ← scaleb t32 (-scale); pure (t33)) else (do pure (n)) : R Value)
            pure t34
        pure (some value)
    else
      if ((k.usage == "disp" || k.usage == "zdisp" || k.usage == "lead" || k.usage == "zlead")) then
        let t36 ← (if ((!k.signed) || (decide ((slice k.usage.toList (some (-(4 : Int))) none) = ['l', 'e', 'a', 'd']))) then (do pure (([] : List (Int × (Int × Int))))) else (do let t35 ← (if (decide (k.usage = "disp")) then (do pure (SIGNED_LAST)) else (do pure (ZONE_LAST)) : R (List (Int × (Int × Int)))); pure (t35)) : R (List (Int × (Int × Int))))
        let lasts := t36
        let whole : Octets → R Value := fun b => do
            if (byteDigits b) then
              let t45 ← (if (exponent.any fun x => !x.isEmpty) then (do let t41 ← decode b; let t42 ← held exponent; let t43 ← decimalText (t41 ++ t42); pure (t43)) else (do let t44 ← bytesInt b; pure ((Value.int t44))) : R Value)
              pure t45
            else
              let t46 ← byteAt b (-(1 : Int))
              let last := (get t46 lasts)
              if (last.isSome && ((decide (size = (1 : Int))) || (byteDigits (slice b none (some (-(1 : Int))))))) then
                let t47 ← held last
                let t48 ← bytesInt (if (slice b none (some (-(1 : Int)))).isEmpty then ([48] : Octets) else (slice b none (some (-(1 : Int)))))
                let t49 ← held last
                pure (Value.int (t47.1 * ((t48 * (10 : Int)) + t49.2)))
              else
                let t50 ← py_get_num fuel k b
                pure (Value.int t50)
        if (!(decide (scale ≠ 0))) then
          pure (some whole)
        else
          let value : Octets → R Value := fun b => do
              let t51 ← whole b
              let n := t51
              let t54 ← (if ((isInt n)) then (do let t52 ← decimal n; let t53 ← scaleb t52 (-scale); pure (t53)) else (do pure (n)) : R Value)
              pure t54
          pure (some value)
      else
        pure none

/-- `_reader` -/
def py_reader (fuel : Nat) (k : Format) : R (Option (Int → W Value)) := do
  let t2 ← py_value_of fuel k
  let v2 := t2
  let v3 := k.size
  let value := v2
  let size := v3
  if (value.isNone) then
    pure none
  else
    let load : Int → W Value := fun off => do
        let t4 ← memory off (off + size)
        let b := t4
        let t5 ← lastBytes
        if (decide (b ≠ t5)) then
          let t6 ← lift (held value)
          let t7 ← lift (t6 b)
          let _ ← setLastValue t7
          let _ ← setLastBytes b
          let t8 ← lastValue
          pure t8
        else
          let t9 ← lastValue
          pure t9
    pure (some load)

/-- `_binary_writer` -/
def py_binary_writer (fuel : Nat) (k : Format) (slow : Value → Int → W Unit) : R (Option (Value → Int → W Unit)) := do
  let size := k.size
  let t2 ← (if ((k.usage == "comp" || k.usage == "compx")) then (do pure ("big")) else (do pure ("little")) : R String)
  let v2 := t2
  let t6 ← (if (decide (k.usage = "comp")) then (do let t4 ← pow (10 : Int) k.digits; pure (t4)) else (do let t5 ← pow (2 : Int) (((8 : Int) * size) - (ofBool k.signed)); pure (t5)) : R Int)
  let v6 := t6
  let order := v2
  let room := v6
  let store : Value → Int → W Unit := fun v off => do
      let t8 ← lift ((if ((isInt v)) then (do let t7 ← asInt v; pure ((decide ((0 : Int) ≤ t7)) && (decide (t7 < room)))) else pure false : R Bool))
      if t8 then
        let t9 ← lift (asInt v)
        let t10 ← lift (toBytes t9 size order false)
        let _ ← setMemory off (off + size) t10
        let _ ← setLastBytes t10
        let _ ← setLastValue v
        pure ()
      else
        let _ ← slow v off
        pure ()
  pure (some store)

/-- `_writer` -/
def py_writer (fuel : Nat) (k : Format) (mode : String) (slow : Value → Int → W Unit) : R (Option (Value → Int → W Unit)) := do
  let v1 := k.size
  let v2 := k.scale
  let v3 := k.digits
  let v4 := k.signed
  let size := v1
  let scale := v2
  let digits := v3
  let signed := v4
  if (((k.usage == "comp" || k.usage == "comp5" || k.usage == "compx" || k.usage == "index")) && (!(decide (scale ≠ 0)))) then
    let t5 ← py_binary_writer fuel k slow
    pure t5
  else
    if ((!(k.usage == "disp" || k.usage == "zdisp" || k.usage == "comp3")) || (decide (scale < (0 : Int)))) then
      pure none
    else
      let plain : Value → R Text := if (decide (scale ≤ (6 : Int))) then strValue else fixed
      let v6 := (decide (k.usage = "comp3"))
      let v7 := ((decide (k.usage = "zdisp")) && signed)
      let v8 := (((2 : Int) * size) - (1 : Int))
      let packed := v6
      let zoned := v7
      let width := v8
      let t10 ← (if signed then (do pure ("c")) else (do pure ("f")) : R String)
      let v10 := t10
      let t12 ← decimal (Value.int (1 : Int))
      let t13 ← scaleb t12 (-scale)
      let v13 := t13
      let v14 := ((-scale) - (1 : Int))
      let plus := v10
      let unit := v13
      let cut := v14
      let t15 ← (if (decide ((slice mode.toList (some (-(7 : Int))) none) = ['r', 'o', 'u', 'n', 'd', 'e', 'd'])) then (do pure ("ROUND_HALF_UP")) else (do pure ("ROUND_DOWN")) : R String)
      let rounding := t15
      let store : Value → Int → W Unit := fun v off => do
          if (decide (scale ≠ 0)) then
            if ((isInt v)) then
              let t16 ← lift (decimal v)
              let v := t16
              let t17 ← lift (quantize v unit rounding)
              let n := t17
              let t18 ← lift (plain n)
              let d := t18
              let t19 ← lift (textAt d (0 : Int))
              let neg := (decide (t19 = "-".toList))
              let d := ((lstrip (slice d (some (ofBool neg)) (some cut)) '0') ++ (slice d (some (-scale)) none))
              if ((decide ((d.length : Int) > digits)) || (neg && (!(signed && (truthy n))))) then
                slow v off
              else
                if packed then
                  let t20 ← lift (zfill d width)
                  let t21 ← lift ((if neg then (do pure ("d")) else (do pure (plus)) : R String))
                  let t22 ← lift (fromHex (t20 ++ t21.toList))
                  let b := t22
                  let _ ← setMemory off (off + size) b
                  let _ ← setLastBytes b
                  let _ ← setLastValue n
                  pure ()
                else
                  let t23 ← lift (zfill d size)
                  let t24 ← lift (encode t23)
                  let b := t24
                  if zoned then
                    let t25 ← lift ((if neg then (do pure (MINUS)) else (do pure (PLUS)) : R Octets))
                    let t26 ← lift (byteAt b (-(1 : Int)))
                    let t27 ← lift (byteAt b (-(1 : Int)))
                    let b := ((slice b none (some (-(1 : Int)))) ++ (slice t25 (some (t26 - (48 : Int))) (some (t27 - (47 : Int)))))
                    let _ ← setMemory off (off + size) b
                    let _ ← setLastBytes b
                    let _ ← setLastValue n
                    pure ()
                  else
                    if neg then
                      let t28 ← lift (byteAt b (-(1 : Int)))
                      let t29 ← lift (oneByte (t28 + (64 : Int)))
                      let b := ((slice b none (some (-(1 : Int)))) ++ t29)
                      let _ ← setMemory off (off + size) b
                      let _ ← setLastBytes b
                      let _ ← setLastValue n
                      pure ()
                    else
                      let _ ← setMemory off (off + size) b
                      let _ ← setLastBytes b
                      let _ ← setLastValue n
                      pure ()
            else
              if (!(isDecimal v)) then
                slow v off
              else
                let t30 ← lift (quantize v unit rounding)
                let n := t30
                let t31 ← lift (plain n)
                let d := t31
                let t32 ← lift (textAt d (0 : Int))
                let neg := (decide (t32 = "-".toList))
                let d := ((lstrip (slice d (some (ofBool neg)) (some cut)) '0') ++ (slice d (some (-scale)) none))
                if ((decide ((d.length : Int) > digits)) || (neg && (!(signed && (truthy n))))) then
                  slow v off
                else
                  if packed then
                    let t33 ← lift (zfill d width)
                    let t34 ← lift ((if neg then (do pure ("d")) else (do pure (plus)) : R String))
                    let t35 ← lift (fromHex (t33 ++ t34.toList))
                    let b := t35
                    let _ ← setMemory off (off + size) b
                    let _ ← setLastBytes b
                    let _ ← setLastValue n
                    pure ()
                  else
                    let t36 ← lift (zfill d size)
                    let t37 ← lift (encode t36)
                    let b := t37
                    if zoned then
                      let t38 ← lift ((if neg then (do pure (MINUS)) else (do pure (PLUS)) : R Octets))
                      let t39 ← lift (byteAt b (-(1 : Int)))
                      let t40 ← lift (byteAt b (-(1 : Int)))
                      let b := ((slice b none (some (-(1 : Int)))) ++ (slice t38 (some (t39 - (48 : Int))) (some (t40 - (47 : Int)))))
                      let _ ← setMemory off (off + size) b
                      let _ ← setLastBytes b
                      let _ ← setLastValue n
                      pure ()
                    else
                      if neg then
                        let t41 ← lift (byteAt b (-(1 : Int)))
                        let t42 ← lift (oneByte (t41 + (64 : Int)))
                        let b := ((slice b none (some (-(1 : Int)))) ++ t42)
                        let _ ← setMemory off (off + size) b
                        let _ ← setLastBytes b
                        let _ ← setLastValue n
                        pure ()
                      else
                        let _ ← setMemory off (off + size) b
                        let _ ← setLastBytes b
                        let _ ← setLastValue n
                        pure ()
          else
            if ((isInt v)) then
              let v43 := v
              let t45 ← lift (asInt v)
              let v45 := (decide (t45 < (0 : Int)))
              let n := v43
              let neg := v45
              let t46 ← lift (strValue v)
              let d := (slice t46 (some (ofBool neg)) none)
              if ((decide ((d.length : Int) > digits)) || (neg && (!(signed && (truthy n))))) then
                slow v off
              else
                if packed then
                  let t47 ← lift (zfill d width)
                  let t48 ← lift ((if neg then (do pure ("d")) else (do pure (plus)) : R String))
                  let t49 ← lift (fromHex (t47 ++ t48.toList))
                  let b := t49
                  let _ ← setMemory off (off + size) b
                  let _ ← setLastBytes b
                  let _ ← setLastValue n
                  pure ()
                else
                  let t50 ← lift (zfill d size)
                  let t51 ← lift (encode t50)
                  let b := t51
                  if zoned then
                    let t52 ← lift ((if neg then (do pure (MINUS)) else (do pure (PLUS)) : R Octets))
                    let t53 ← lift (byteAt b (-(1 : Int)))
                    let t54 ← lift (byteAt b (-(1 : Int)))
                    let b := ((slice b none (some (-(1 : Int)))) ++ (slice t52 (some (t53 - (48 : Int))) (some (t54 - (47 : Int)))))
                    let _ ← setMemory off (off + size) b
                    let _ ← setLastBytes b
                    let _ ← setLastValue n
                    pure ()
                  else
                    if neg then
                      let t55 ← lift (byteAt b (-(1 : Int)))
                      let t56 ← lift (oneByte (t55 + (64 : Int)))
                      let b := ((slice b none (some (-(1 : Int)))) ++ t56)
                      let _ ← setMemory off (off + size) b
                      let _ ← setLastBytes b
                      let _ ← setLastValue n
                      pure ()
                    else
                      let _ ← setMemory off (off + size) b
                      let _ ← setLastBytes b
                      let _ ← setLastValue n
                      pure ()
            else
              slow v off
      pure (some store)

end Library
