import Std

set_option warningAsError true

namespace ZelioFormal

inductive Mode where
  | unpowered | disabled | active (position : Nat)
  deriving DecidableEq, Repr

def tick (period : Nat) (powered enabled : Bool) (state : Mode) (ms : Nat) : Mode :=
  if !powered then .unpowered
  else if !enabled then .disabled
  else match state with
    | .active position => .active ((position + ms) % period)
    | _ => .active (ms % period)

def valid (period : Nat) : Mode → Prop
  | .active position => position < period
  | _ => True

theorem valid_transition (period ms : Nat) (positive : 0 < period)
    (powered enabled : Bool) (state : Mode) :
    valid period (tick period powered enabled state ms) := by
  cases powered <;> cases enabled <;> cases state <;>
    simp [tick, valid, Nat.mod_lt _ positive]

theorem startup_clearance (period : Nat) :
    tick period true true .unpowered 0 = .active 0 := by simp [tick]

theorem disable (period ms : Nat) (state : Mode) :
    tick period true false state ms = .disabled := rfl

theorem power_loss (period ms : Nat) (enabled : Bool) (state : Mode) :
    tick period false enabled state ms = .unpowered := rfl

theorem restart_clearance (period : Nat) :
    tick period true true .disabled 0 = .active 0 := by simp [tick]

-- One whole period returns any valid phase position under sustained enable and power.
theorem eventual_cycling (period position : Nat) (bounded : position < period) :
    tick period true true (.active position) period = .active position := by
  simp [tick, Nat.add_mod, Nat.mod_eq_of_lt bounded]

-- The powered, enabled model has an active result after every positive tick.
theorem deadlock_freedom (period : Nat) (state : Mode) :
    ∃ position, tick period true true state 1 = .active position := by
  cases state <;> exact ⟨_, rfl⟩

theorem eventual_position (period current target : Nat)
    (current_bound : current < period) (target_bound : target < period) :
    ∃ ms, 0 < ms ∧ tick period true true (.active current) ms = .active target := by
  refine ⟨period + target - current, by omega, ?_⟩
  have sum : current + (period + target - current) = period + target := by omega
  simp [tick, sum, Nat.add_mod, Nat.mod_eq_of_lt target_bound]

#print axioms eventual_position
#print axioms valid_transition
#print axioms startup_clearance
#print axioms disable
#print axioms power_loss
#print axioms restart_clearance
#print axioms eventual_cycling
#print axioms deadlock_freedom

end ZelioFormal
