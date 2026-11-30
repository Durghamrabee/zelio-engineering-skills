import Std

set_option warningAsError true

namespace ZelioFormal

abbrev Image := String → Bool

inductive Contact where
  | no (address : String)
  | nc (address : String)
  | series (left right : Contact)
  | parallel (left right : Contact)

def Contact.eval (image : Image) : Contact → Bool
  | .no address => image address
  | .nc address => !image address
  | .series left right => left.eval image && right.eval image
  | .parallel left right => left.eval image || right.eval image

inductive Coil where
  | direct | set | reset

structure Row where
  condition : Contact
  target : String
  coil : Coil

def Row.evaluate (row : Row) (image : Image) : Image := fun address =>
  if address != row.target then image address
  else match row.coil with
    | .direct => row.condition.eval image
    | .set => image address || row.condition.eval image
    | .reset => image address && !row.condition.eval image

-- An explicit engineering abstraction with immediately visible writes.
def scan (rows : List Row) (image : Image) : Image :=
  rows.foldl (fun before row => row.evaluate before) image

def timer (preset elapsed increment : Nat) (enabled reset : Bool) : Nat :=
  if reset || !enabled then 0 else min preset (elapsed + increment)

def counter (limit count : Nat) (previous current reset : Bool) : Nat :=
  if reset then 0 else min limit (count + if !previous && current then 1 else 0)

inductive Port where
  | bit | word

abbrev Signal : Port → Type
  | .bit => Bool
  | .word => Int

-- Combinational expressions are acyclic by construction. Feedback crosses
-- an explicit previous-state port at the tick boundary.
inductive Block : Port → Type where
  | value {p} (value : Signal p) : Block p
  | previous {p} (value : Signal p) : Block p
  | invert (input : Block .bit) : Block .bit
  | both (left right : Block .bit) : Block .bit
  | either (left right : Block .bit) : Block .bit
  | greater (left right : Block .word) : Block .bit

def Block.eval {p : Port} (block : Block p) : Signal p :=
  match block with
  | .value payload => payload
  | .previous payload => payload
  | .invert input => !input.eval
  | .both left right => left.eval && right.eval
  | .either left right => left.eval || right.eval
  | .greater left right => decide ((left.eval : Int) > (right.eval : Int))

structure FbdMemory where
  latch : Bool
  elapsed : Nat
  count : Nat
  previousPulse : Bool
  deriving DecidableEq, Repr

def initialMemory : FbdMemory := ⟨false, 0, 0, false⟩

-- Reset-dominant FBD fixture. This ordering is an abstraction choice.
def fbdTick (before : FbdMemory) (set reset enabled pulse : Bool)
    (preset limit ms : Nat) : FbdMemory :=
  ⟨(before.latch || set) && !reset, timer preset before.elapsed ms enabled reset,
   counter limit before.count before.previousPulse pulse reset, pulse⟩

theorem fbd_reset (before : FbdMemory) (set enabled pulse : Bool)
    (preset limit ms : Nat) :
    fbdTick before set true enabled pulse preset limit ms =
      ⟨false, 0, 0, pulse⟩ := by simp [fbdTick, timer, counter]

def feedback {p : Port} (next : Signal p → Block p) (previous : Signal p) : Signal p :=
  (next previous).eval

theorem timer_bounded (preset elapsed increment : Nat) (enabled reset : Bool) :
    timer preset elapsed increment enabled reset ≤ preset := by
  unfold timer
  split <;> omega

theorem counter_bounded (limit count : Nat) (previous current reset : Bool) :
    counter limit count previous current reset ≤ limit := by
  unfold counter
  split <;> omega

theorem counter_held (limit count : Nat) (bounded : count ≤ limit) :
    counter limit count true true false = count := by
  simp [counter, Nat.min_eq_right bounded]

theorem ladder_order :
    scan [⟨.no "I1", "M1", .set⟩, ⟨.no "I1", "M1", .reset⟩,
      ⟨.parallel (.series (.nc "I1") (.no "M1")) (.no "M1"), "Q1", .direct⟩]
      (fun address => address == "I1") "Q1" = false := by decide

theorem fbd_feedback_tick :
    feedback (p := .bit) (fun before => Block.invert (.previous before)) false = true := rfl

#print axioms timer_bounded
#print axioms counter_bounded
#print axioms counter_held
#print axioms ladder_order
#print axioms fbd_feedback_tick
#print axioms fbd_reset

end ZelioFormal
