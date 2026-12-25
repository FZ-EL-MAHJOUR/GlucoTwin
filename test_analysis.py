from dataclasses import replace
import numpy as np
import pytest
from model import Patient, Scenario, Meal, Walk, SimResult, default_day, simulate
from analysis_engine import analyze
from interpretation import statements, select_topics
from calibration_selected import fit_selected
from calibration import make_synthetic_cgm
from charts import curve


def test_indicators_come_from_samples():
    t = np.array([0., 5., 10., 15., 20.])
    g = np.array([90., 110., 130., 105., 95.])
    result = SimResult(t, g, np.ones_like(t))
    a = analyze(result, Scenario(meals=(Meal(0, 20),), walks=(Walk(10, 5),)))
    assert a["max"] == 130 and a["max_time"] == 10
    assert a["min"] == 90 and a["mean"] == pytest.approx(g.mean())
    assert a["range"] == 40 and a["max_rate"] == 4 and a["min_rate"] == -5
    assert a["events"][1]["change"] == -25
    assert [i["direction"] for i in a["intervals"]] == [1, -1]
    assert a["peaks"][0]["time"] == 10


def test_flat_curve_and_local_fallback(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    sc = Scenario()
    a = analyze(simulate(Patient(), sc), sc)
    assert a["range"] == pytest.approx(0)
    topics, status = select_topics(a, "What is the peak?", enable_remote=True)
    assert "Local" in status and "peaks" in topics
    assert "limits" in statements(a)


def test_chart_uses_real_samples():
    sc = default_day()
    result = simulate(Patient(), sc)
    fig = curve({"Scenario": result}, sc)
    assert np.allclose(fig.data[0].y, result.glucose)


def test_subset_calibration():
    sc = default_day()
    t, g = make_synthetic_cgm(replace(Patient(), meal_tmax=70), sc, noise_sd=0)
    fitted = fit_selected(t, g, sc, Patient(), ["meal_tmax"])
    assert fitted.success and fitted.rmse_after < fitted.rmse_before
    assert fitted.fitted.p3 == Patient().p3
