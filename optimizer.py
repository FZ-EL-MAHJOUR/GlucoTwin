"""Agent d'optimisation : cherche le meilleur plan de la journée.

On explore une grille de décisions (heure du dîner, marche après quel repas,
délai avant la marche, durée de la marche) et on simule chaque plan avec le
jumeau numérique. On garde celui qui minimise l'excès de glycémie.

Recherche exhaustive sur une petite grille : c'est robuste, reproductible et
facile à expliquer (pas de minimum local), pour un coût de quelques secondes.
"""
from __future__ import annotations

from dataclasses import dataclass
from itertools import product
from typing import List, Optional

import numpy as np
import pandas as pd

from model import (DAY_MIN, Meal, Patient, Scenario, Walk, TARGET_HIGH,
                   metrics, simulate)

EVAL_TAIL_MIN = 8 * 60   # minutes simulées après minuit pour juger le dîner
PEAK_WEIGHT = 0.5        # poids du dépassement du pic dans le coût


@dataclass
class Plan:
    dinner_min: float
    walk_after_meal: Optional[int]   # indice du repas (0 = petit-déj), None = pas de marche
    walk_delay_min: float
    walk_duration_min: float
    scenario: Scenario
    cost: float
    peak: float
    time_above_h: float
    auc_above: float


def auc_above_target(res, target: float = TARGET_HIGH) -> float:
    """Aire au-dessus de la cible (mg/dL . h) : mesure combinée de hauteur et de durée."""
    excess = np.clip(res.glucose - target, 0.0, None)
    step_h = (res.t[1] - res.t[0]) / 60.0
    return float(excess.sum() * step_h)


def build_scenario(base: Scenario, dinner_min: float, walk_after_meal: Optional[int],
                   delay: float, duration: float, intensity: float) -> Scenario:
    meals = list(base.meals)
    meals[-1] = Meal(dinner_min, meals[-1].carbs_g)  # le dernier repas = le dîner
    walks = ()
    if walk_after_meal is not None and duration > 0:
        start = meals[walk_after_meal].time_min + delay
        walks = (Walk(start, duration, intensity),)
    return Scenario(meals=tuple(meals), walks=walks, sleep_hours=base.sleep_hours)


def optimize_day(patient: Patient, base: Scenario, walk_budget_min: float = 30.0,
                 intensity: float = 1.0, dinner_window=(18 * 60, 21 * 60),
                 dinner_step: float = 30.0, effort_weight: float = 0.5,
                 shift_weight: float = 0.002):
    """Retourne (meilleur plan, tableau de tous les plans testés).

    cost = aire au-dessus de 140 mg/dL
           + effort_weight * heures de marche
           + shift_weight * minutes de décalage du dîner (on préfère ne pas trop bouger)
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
        # On simule 8 h de plus que la journée pour ne pas « couper » le pic d'un
        # dîner tardif (sinon l'optimiseur croirait qu'un dîner à minuit est idéal).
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
    names = {0: "petit-déjeuner", 1: "déjeuner", 2: "dîner"}
    rows = []
    for p in plans:
        rows.append({
            "dîner": f"{int(p.dinner_min // 60):02d}:{int(p.dinner_min % 60):02d}",
            "marche": "aucune" if p.walk_after_meal is None else
                      f"{int(p.walk_duration_min)} min après {names.get(p.walk_after_meal, 'repas')}"
                      f" (+{int(p.walk_delay_min)} min)",
            "pic (mg/dL)": round(p.peak, 1),
            "aire > 140": round(p.auc_above, 1),
            "coût": round(p.cost, 2),
        })
    return pd.DataFrame(rows)


def describe_plan(plan: Plan) -> str:
    h, m = divmod(int(plan.dinner_min), 60)
    names = {0: "le petit-déjeuner", 1: "le déjeuner", 2: "le dîner"}
    txt = f"Dîner à {h:02d}:{m:02d}"
    if plan.walk_after_meal is None:
        return txt + ", aucune marche nécessaire."
    return (txt + f", puis marcher {int(plan.walk_duration_min)} min, "
            f"{int(plan.walk_delay_min)} min après {names[plan.walk_after_meal]}.")
