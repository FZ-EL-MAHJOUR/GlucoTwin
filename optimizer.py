"""Search a grid of daily scenarios.

The grid varies dinner time, the meal after which to walk, the delay and the
walk duration. Each candidate is simulated and scored by glucose excess.
Exhaustive search on a small grid is reproducible and avoids local minima.
"""
from __future__ import annotations

from dataclasses import dataclass
from itertools import product
from typing import List, Optional

import numpy as np
import pandas as pd

from model import (DAY_MIN, Meal, Patient, Scenario, Walk, TARGET_HIGH,
                   metrics, simulate)

EVAL_TAIL_MIN = 8 * 60   # Extra simulated minutes after midnight to evaluate dinner
PEAK_WEIGHT = 0.5        # Weight of peak excess in the cost


@dataclass
class Plan:
    dinner_min: float
    walk_after_meal: Optional[int]   # Meal index (0 = breakfast), None = no walk
    walk_delay_min: float
    walk_duration_min: float
    scenario: Scenario
    cost: float
    peak: float
    time_above_h: float
    auc_above: float


def auc_above_target(res, target: float = TARGET_HIGH) -> float:
    """Area above the target (mg/dL · h), combining magnitude and duration."""
    excess = np.clip(res.glucose - target, 0.0, None)
    step_h = (res.t[1] - res.t[0]) / 60.0
    return float(excess.sum() * step_h)


def build_scenario(base: Scenario, dinner_min: float, walk_after_meal: Optional[int],
                   delay: float, duration: float, intensity: float) -> Scenario:
    meals = list(base.meals)
    meals[-1] = Meal(dinner_min, meals[-1].carbs_g)  # The last meal is dinner
    walks = ()
    if walk_after_meal is not None and duration > 0:
        start = meals[walk_after_meal].time_min + delay
        walks = (Walk(start, duration, intensity),)
    return Scenario(meals=tuple(meals), walks=walks, sleep_hours=base.sleep_hours)


def optimize_day(patient: Patient, base: Scenario, walk_budget_min: float = 30.0,
                 intensity: float = 1.0, dinner_window=(18 * 60, 21 * 60),
                 dinner_step: float = 30.0, effort_weight: float = 0.5,
                 shift_weight: float = 0.002):
    """Return the best plan and a table of all evaluated plans.

    Cost = area above 140 mg/dL + peak penalty
           + effort_weight * walking hours
           + shift_weight * absolute dinner shift in minutes.
    """
    original_dinner = base.meals[-1].time_min
    dinners = np.arange(dinner_window[0], dinner_window[1] + 1, dinner_step)
    durations = [d for d in (10, 15, 20, 30, 45) if d <= walk_budget_min]
    options = [(None, 0.0, 0.0)] + [
        (k, delay, dur)
        for k, delay, dur in product(range(len(base.meals)), (0, 15, 30, 45), durations)
    ]

    plans: List[Plan] = []
    for dinner, (k, delay, dur) in product(dinners, options):
        sc = build_scenario(base, float(dinner), k, delay, dur, intensity)
        # Simulate 8 extra hours to capture late dinner peaks.
        # Otherwise a midnight dinner could appear artificially favorable.
        res = simulate(patient, sc, step_min=10.0, end_min=DAY_MIN + EVAL_TAIL_MIN)
        m = metrics(res)
        auc = auc_above_target(res)
        peak_excess = max(0.0, m["peak"] - TARGET_HIGH)
        cost = (auc + PEAK_WEIGHT * peak_excess + effort_weight * dur / 60.0
                + shift_weight * abs(dinner - original_dinner))
        plans.append(Plan(float(dinner), k, float(delay), float(dur), sc,
                          cost, m["peak"], m["time_above_h"], auc))
    plans.sort(key=lambda p: p.cost)
    return plans[0], plans_to_frame(plans)


def plans_to_frame(plans: List[Plan]) -> pd.DataFrame:
    names = {0: "breakfast", 1: "lunch", 2: "dinner"}
    rows = []
    for p in plans:
        rows.append({
            "dinner": f"{int(p.dinner_min // 60):02d}:{int(p.dinner_min % 60):02d}",
            "walk": "none" if p.walk_after_meal is None else
                      f"{int(p.walk_duration_min)} min after {names.get(p.walk_after_meal, 'meal')}"
                      f" (+{int(p.walk_delay_min)} min)",
            "peak (mg/dL)": round(p.peak, 1),
            "area > 140": round(p.auc_above, 1),
            "cost": round(p.cost, 2),
        })
    return pd.DataFrame(rows)


def describe_plan(plan: Plan) -> str:
    h, m = divmod(int(plan.dinner_min), 60)
    names = {0: "breakfast", 1: "lunch", 2: "dinner"}
    txt = f"Dinner at {h:02d}:{m:02d}"
    if plan.walk_after_meal is None:
        return txt + ", no walk in this candidate."
    return (txt + f", then walk for {int(plan.walk_duration_min)} min, "
            f"{int(plan.walk_delay_min)} min after {names[plan.walk_after_meal]}.")
