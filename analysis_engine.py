"""Deterministic analysis of sampled model output. No clinical inference."""
import numpy as np
from scipy.signal import find_peaks


def clock(minutes):
    minutes = int(round(float(minutes)))
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def analyze(result, scenario):
    t, g = np.asarray(result.t), np.asarray(result.glucose)
    if len(t) < 2 or len(t) != len(g) or not np.all(np.isfinite(g)) or not np.all(np.diff(t) > 0):
        raise ValueError("Invalid simulation output")
    slopes = np.diff(g) / np.diff(t)
    # Flat segments are kept separate from rising and falling intervals.
    signs = np.where(slopes > 0.05, 1, np.where(slopes < -0.05, -1, 0))
    intervals = []
    start = 0
    for i in range(1, len(signs) + 1):
        if i == len(signs) or signs[i] != signs[start]:
            intervals.append({"direction": int(signs[start]), "start": float(t[start]),
                              "end": float(t[i]), "rate": float((g[i]-g[start])/(t[i]-t[start]))})
            start = i
    peaks, _ = find_peaks(g, prominence=2.0)
    events = []
    for meal in scenario.meals:
        candidates = [i for i in peaks if 0 <= t[i] - meal.time_min <= 180]
        idx = max(candidates, key=lambda i: g[i]) if candidates else None
        events.append({"kind": "meal", "time": float(meal.time_min), "grams": float(meal.carbs_g),
                       "peak_time": None if idx is None else float(t[idx]),
                       "peak_value": None if idx is None else float(g[idx])})
    for walk in scenario.walks:
        events.append({"kind": "activity", "time": float(walk.start_min),
                       "end": float(walk.start_min + walk.duration_min),
                       "change": float(np.interp(walk.start_min + walk.duration_min, t, g)
                                       - np.interp(walk.start_min, t, g))})
    hi, lo = int(np.argmax(g)), int(np.argmin(g))
    return {"max": float(g[hi]), "max_time": float(t[hi]), "min": float(g[lo]),
            "min_time": float(t[lo]), "mean": float(np.mean(g)),
            "range": float(np.ptp(g)), "max_rate": float(np.max(slopes)),
            "min_rate": float(np.min(slopes)), "intervals": intervals,
            "peaks": [{"time": float(t[i]), "value": float(g[i])} for i in peaks],
            "events": sorted(events, key=lambda x: x["time"])}
