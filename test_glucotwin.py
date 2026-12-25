"""Digital twin consistency tests. Run with python -m pytest -q."""
from dataclasses import replace

import numpy as np

import model as m
from calibration import fit_patient, make_synthetic_cgm
from optimizer import auc_above_target, optimize_day


def test_no_meal_keeps_basal_glucose():
    res = m.simulate(m.Patient(), m.Scenario())
    assert np.allclose(res.glucose, m.Patient().g_basal, atol=0.5)


def test_meal_raises_then_returns_to_basal():
    sc = m.Scenario(meals=(m.Meal(12 * 60, 60),))
    res = m.simulate(m.Patient(), sc)
    assert 120 < res.glucose.max() < 200
    assert abs(res.glucose[-1] - m.Patient().g_basal) < 3


def test_more_carbs_higher_peak():
    peaks = [m.simulate(m.Patient(), m.Scenario(meals=(m.Meal(12 * 60, c),))).glucose.max()
             for c in (20, 50, 100)]
    assert peaks == sorted(peaks)


def test_walk_lowers_peak():
    meal = (m.Meal(12 * 60, 70),)
    no_walk = m.simulate(m.Patient(), m.Scenario(meal)).glucose.max()
    walk = m.simulate(m.Patient(), m.Scenario(meal, (m.Walk(12 * 60 + 15, 20),))).glucose.max()
    assert walk < no_walk


def test_short_sleep_worsens_peak():
    meal = (m.Meal(12 * 60, 70),)
    good = m.simulate(m.Patient(), m.Scenario(meal, (), 8.0)).glucose.max()
    bad = m.simulate(m.Patient(), m.Scenario(meal, (), 4.0)).glucose.max()
    assert bad > good


def test_insulin_resistance_worse_than_normal():
    day = m.default_day()
    normal = m.metrics(m.simulate(m.PROFILES["Normal sensitivity"], day))
    resistant = m.metrics(m.simulate(list(m.PROFILES.values())[2], day))
    assert resistant["peak"] > normal["peak"]


def test_glucose_never_negative_or_absurd():
    res = m.simulate(m.PROFILES["Normal sensitivity"], m.default_day().with_walks([m.Walk(0, 600, 2.0)]))
    assert res.glucose.min() > 50 and res.glucose.max() < 400


def test_calibration_recovers_curve():
    day = m.default_day()
    true = replace(m.Patient(), p1=0.017, p3=5e-5, meal_tmax=70.0)
    t, g = make_synthetic_cgm(true, day, noise_sd=4.0, seed=1)
    out = fit_patient(t, g, day, m.Patient())
    assert out.rmse_after < out.rmse_before
    assert out.rmse_after < 6.0          # Close to the sensor noise (4 mg/dL)


def test_optimizer_improves_on_baseline():
    patient = list(m.PROFILES.values())[2]
    base = m.default_day()
    best, table = optimize_day(patient, base)
    base_auc = auc_above_target(m.simulate(patient, base, end_min=m.DAY_MIN + 8 * 60, step_min=10.0))
    assert best.auc_above < base_auc
    assert 18 * 60 <= best.dinner_min <= 21 * 60
    assert len(table) > 100
