"""Plotly visualizations of actual model and calibration outputs."""
import plotly.graph_objects as go
from model import TARGET_LOW, TARGET_HIGH

COLORS = ("#127f92", "#6c63b5", "#94a5b9")

def style(fig, height=420):
    fig.update_layout(height=height, margin=dict(l=12, r=14, t=30, b=12),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="#ffffff",
        font=dict(family="Segoe UI, Arial, sans-serif", color="#30445d", size=13),
        legend=dict(orientation="h", y=1.15, x=0), hovermode="x unified",
        xaxis_title="Time of day", yaxis_title="Simulated glucose (mg/dL)")
    fig.update_xaxes(gridcolor="#e6edf3", range=[0,24], dtick=3, tickformat=".0f")
    fig.update_yaxes(gridcolor="#e6edf3", zeroline=False)
    return fig

def curve(curves, scenario=None, band=True):
    fig = go.Figure()
    if band:
        fig.add_hrect(y0=TARGET_LOW, y1=TARGET_HIGH, fillcolor="#39a69c", opacity=.10,
                      line_width=0, layer="below")
    for i, (name, result) in enumerate(curves.items()):
        fig.add_trace(go.Scatter(x=result.hours, y=result.glucose, name=name, mode="lines",
            line=dict(color=COLORS[i % len(COLORS)], width=3),
            hovertemplate="%{y:.1f} mg/dL<extra>" + name + "</extra>"))
    if scenario:
        for meal in scenario.meals:
            fig.add_vline(x=meal.time_min/60, line_dash="dot", line_color="#859ab0",
                          annotation_text=f"{meal.carbs_g:g} g", annotation_position="bottom")
        for walk in scenario.walks:
            fig.add_vrect(x0=walk.start_min/60, x1=(walk.start_min+walk.duration_min)/60,
                          fillcolor="#6c63b5", opacity=.13, line_width=0, layer="below")
    return style(fig)

def calibration_curve(times, observed, before, after):
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=times/60, y=observed, mode="markers", name="Synthetic observations",
                             marker=dict(color="#8093a9", size=5)))
    for name, res, color, dash in [("Before fit", before, "#6c63b5", "dash"),
                                   ("After fit", after, "#127f92", "solid")]:
        fig.add_trace(go.Scatter(x=res.hours, y=res.glucose, mode="lines", name=name,
                                 line=dict(color=color, width=2.5, dash=dash)))
    return style(fig)
