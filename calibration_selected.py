"""Optional parameter subset fitting using the original simulation."""
from dataclasses import replace
import numpy as np
from scipy.optimize import least_squares
from calibration import CalibrationResult, PARAM_NAMES, fit_patient
from model import simulate

BOUNDS = {"p1": (.005, .06), "p3": (1e-5, 5e-4), "meal_tmax": (20., 120.)}

def fit_selected(t, observed, scenario, start, names):
    names = tuple(n for n in PARAM_NAMES if n in names)
    if not names:
        raise ValueError("Select at least one parameter.")
    if len(names) == len(PARAM_NAMES):
        return fit_patient(t, observed, scenario, start)
    step = float(t[1] - t[0])
    def patient(x):
        return replace(start, **dict(zip(names, map(float, x))))
    def residual(x):
        return simulate(patient(x), scenario, step_min=step).glucose - observed
    x0 = [getattr(start, n) for n in names]
    lower, upper = zip(*(BOUNDS[n] for n in names))
    initial = residual(x0)
    sol = least_squares(residual, x0, bounds=(lower, upper), x_scale="jac")
    return CalibrationResult(patient(sol.x), float(np.sqrt(np.mean(initial**2))),
                             float(np.sqrt(np.mean(sol.fun**2))), bool(sol.success))
