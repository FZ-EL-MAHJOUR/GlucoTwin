"""GlucoTwin - digital glucose twin.

The minimal Bergman glucose/insulin model extended with meal carbohydrate
absorption (gamma curve), insulin-independent glucose uptake during walking,
and reduced insulin sensitivity after short sleep.

Educational tool only. This is not a medical device. Parameters are illustrative
and have no clinical validation.

Units: time in minutes since midnight, glucose G in mg/dL, insulin I in uU/mL.
"""
from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import List

import numpy as np
from scipy.integrate import solve_ivp

DAY_MIN = 24 * 60
TARGET_LOW = 70.0
TARGET_HIGH = 140.0


# --------------------------------------------------------------------------
# Inputs: patient and daily events
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class Patient:
    """Illustrative physiological parameters of the digital twin."""

    weight_kg: float = 70.0
    g_basal: float = 90.0        # Fasting glucose (mg/dL)
    i_basal: float = 8.0         # Fasting insulin (uU/mL)
    p1: float = 0.02             # Glucose effectiveness (1/min)
    p2: float = 0.025            # Insulin action decay rate (1/min)
    p3: float = 8e-5             # Insulin sensitivity (1/min^2 per uU/mL)
    n: float = 0.09              # Insulin clearance (1/min)
    gamma: float = 0.008         # Pancreatic response ((uU/mL)/min per mg/dL)
    meal_tmax: float = 55.0      # Time to absorption peak after a meal (min)
    meal_bioavail: float = 0.9   # Fraction of carbohydrates absorbed
    vg_dl_per_kg: float = 1.9    # Glucose distribution volume (dL/kg)

    @property
    def vg(self) -> float:
        return self.vg_dl_per_kg * self.weight_kg


@dataclass(frozen=True)
class Meal:
    time_min: float   # Minutes since midnight
    carbs_g: float


@dataclass(frozen=True)
class Walk:
    start_min: float
    duration_min: float
    intensity: float = 1.0   # 1.0 = normal walking, 2.0 = brisk walking


@dataclass(frozen=True)
class Scenario:
    meals: tuple = ()
    walks: tuple = ()
    sleep_hours: float = 8.0

    def with_meals(self, meals) -> "Scenario":
        return replace(self, meals=tuple(meals))

    def with_walks(self, walks) -> "Scenario":
        return replace(self, walks=tuple(walks))


# --------------------------------------------------------------------------
# External effects
# --------------------------------------------------------------------------
K_EXERCISE = 0.0075     # Glucose uptake per unit of intensity (1/min)
TAU_EXERCISE = 45.0     # Persistence of the walking effect (min)
SLEEP_LOSS_SENS = 0.07  # Relative sensitivity loss per hour of sleep lost
CIRCADIAN_AMPLITUDE = 0.25  # Insulin sensitivity is higher in the morning than in the evening
CIRCADIAN_PEAK_H = 9.0


def circadian_factor(t_min: float) -> float:
    """Time-of-day insulin sensitivity, highest in the morning and lowest in the evening."""
    phase = 2 * np.pi * (t_min / 60.0 - CIRCADIAN_PEAK_H) / 24.0
    return 1.0 + CIRCADIAN_AMPLITUDE * np.cos(phase)


def sleep_sensitivity_factor(sleep_hours: float) -> float:
    """Multiplier for insulin sensitivity (1.0 = 8 hours of sleep or more)."""
    lost = max(0.0, 8.0 - sleep_hours)
    return max(0.4, 1.0 - SLEEP_LOSS_SENS * lost)


def meal_rate(t: float, meal: Meal, patient: Patient) -> float:
    """Glucose appearance in blood (mg/dL/min) for one meal.

The second-order gamma curve integrates to carbohydrates times bioavailability.
"""
    dt = t - meal.time_min
    if dt <= 0:
        return 0.0
    tmax = patient.meal_tmax
    total_mg = meal.carbs_g * 1000.0 * patient.meal_bioavail
    ra_mg_min = total_mg * dt * np.exp(-dt / tmax) / tmax**2
    return ra_mg_min / patient.vg


def exercise_level(t: float, walks) -> float:
    """Exercise effect at time t, active during walking and decaying afterward."""
    level = 0.0
    for w in walks:
        end = w.start_min + w.duration_min
        if t < w.start_min:
            continue
        if t <= end:
            level += w.intensity
        else:
            level += w.intensity * np.exp(-(t - end) / TAU_EXERCISE)
    return level


# --------------------------------------------------------------------------
# Simulation
# --------------------------------------------------------------------------
@dataclass
class SimResult:
    t: np.ndarray          # minutes
    glucose: np.ndarray    # mg/dL
    insulin: np.ndarray    # uU/mL

    @property
    def hours(self) -> np.ndarray:
        return self.t / 60.0


def simulate(patient: Patient, scenario: Scenario, step_min: float = 5.0,
             start_min: float = 0.0, end_min: float = DAY_MIN) -> SimResult:
    """Simulate glucose over the day for a given scenario."""
    p3_eff = patient.p3 * sleep_sensitivity_factor(scenario.sleep_hours)
    gb, ib = patient.g_basal, patient.i_basal
    meals, walks = scenario.meals, scenario.walks

    def rhs(t, y):
        g, x, i = y
        ra = sum(meal_rate(t, m, patient) for m in meals)
        ex = exercise_level(t, walks)
        dg = -patient.p1 * (g - gb) - x * g - K_EXERCISE * ex * (g - 0.6 * gb) * (g > 0.6 * gb) + ra
        dx = -patient.p2 * x + p3_eff * circadian_factor(t) * (i - ib)
        di = -patient.n * (i - ib) + patient.gamma * max(g - gb, 0.0)
        return [dg, dx, di]

    t_eval = np.arange(start_min, end_min + 1e-9, step_min)
    sol = solve_ivp(rhs, (start_min, end_min), [gb, 0.0, ib], t_eval=t_eval,
                    method="LSODA", rtol=1e-6, atol=1e-6, max_step=10.0)
    return SimResult(t=sol.t, glucose=sol.y[0], insulin=sol.y[2])


# --------------------------------------------------------------------------
# Indicateurs
# --------------------------------------------------------------------------
def metrics(res: SimResult) -> dict:
    g = res.glucose
    step_h = (res.t[1] - res.t[0]) / 60.0 if len(res.t) > 1 else 0.0
    above = g > TARGET_HIGH
    in_range = (g >= TARGET_LOW) & (g <= TARGET_HIGH)
    return {
        "peak": float(g.max()),
        "peak_time_h": float(res.hours[int(g.argmax())]),
        "mean": float(g.mean()),
        "time_above_h": float(above.sum() * step_h),
        "time_in_range_pct": float(100.0 * in_range.mean()),
        "min": float(g.min()),
    }


PROFILES = {
    "Normal sensitivity": Patient(p3=1.5e-4, gamma=0.012),
    "Moderate sensitivity": Patient(),
    "Insulin resistance (illustrative)": Patient(p3=3.5e-5, gamma=0.006),
}


def default_day(dinner_min: float = 20 * 60) -> Scenario:
    """Typical day with breakfast, lunch and dinner."""
    return Scenario(
        meals=(Meal(8 * 60, 50), Meal(13 * 60, 70), Meal(dinner_min, 80)),
        walks=(),
        sleep_hours=8.0,
    )
