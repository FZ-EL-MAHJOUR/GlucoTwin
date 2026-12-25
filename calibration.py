"""Calibration : le jumeau apprend les paramètres d'une personne à partir de données.

On génère des mesures de glycémie SYNTHÉTIQUES (capteur continu simulé, avec du
bruit) pour un patient « caché », puis on retrouve ses paramètres en minimisant
l'erreur entre le modèle et les mesures (moindres carrés non linéaires).

Remarque d'honnêteté : sur une seule journée, la sensibilité à l'insuline (p3)
et la réponse du pancréas (gamma) sont partiellement interchangeables. On ajuste
donc p3, p1 et la vitesse d'absorption, et on juge la qualité sur la COURBE
reconstruite (RMSE), pas seulement sur les paramètres.
"""
from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np
from scipy.optimize import least_squares

from model import Patient, Scenario, simulate

PARAM_NAMES = ("p1", "p3", "meal_tmax")


@dataclass
class CalibrationResult:
    fitted: Patient
    rmse_before: float
    rmse_after: float
    success: bool


def make_synthetic_cgm(true_patient: Patient, scenario: Scenario,
                       noise_sd: float = 4.0, sample_min: float = 5.0, seed: int = 0):
    """Mesures simulées d'un capteur de glycémie continu (temps, valeurs bruitées)."""
    res = simulate(true_patient, scenario, step_min=sample_min)
    rng = np.random.default_rng(seed)
    return res.t, res.glucose + rng.normal(0.0, noise_sd, size=res.glucose.shape)


def _patient_from_vector(start: Patient, v) -> Patient:
    return replace(start, p1=float(v[0]), p3=float(np.exp(v[1])), meal_tmax=float(v[2]))


def fit_patient(t_obs, g_obs, scenario: Scenario, start: Patient) -> CalibrationResult:
    sample_min = float(t_obs[1] - t_obs[0])

    def residuals(v):
        res = simulate(_patient_from_vector(start, v), scenario, step_min=sample_min)
        return res.glucose - g_obs

    x0 = np.array([start.p1, np.log(start.p3), start.meal_tmax])
    lower = np.array([0.005, np.log(1e-5), 20.0])
    upper = np.array([0.06, np.log(5e-4), 120.0])
    r0 = residuals(x0)
    sol = least_squares(residuals, x0, bounds=(lower, upper), x_scale=[0.01, 1.0, 20.0])
    return CalibrationResult(
        fitted=_patient_from_vector(start, sol.x),
        rmse_before=float(np.sqrt(np.mean(r0 ** 2))),
        rmse_after=float(np.sqrt(np.mean(sol.fun ** 2))),
        success=bool(sol.success),
    )
