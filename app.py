"""GlucoTwin metabolic simulation laboratory. Run: streamlit run app.py"""
from dataclasses import replace
from datetime import datetime
from uuid import uuid4

import pandas as pd
import streamlit as st

from model import Patient, Meal, Walk, Scenario, PROFILES, default_day, simulate, metrics
from optimizer import optimize_day, describe_plan
from calibration import make_synthetic_cgm, PARAM_NAMES
from calibration_selected import fit_selected
from analysis_engine import analyze, clock
from interpretation import statements, select_topics
from charts import curve, calibration_curve
from ui import CSS, brand, hero, heading, picture, icon, trust, navigation_css, workflow
import os
from pathlib import Path

st.set_page_config(page_title="GlucoTwin | Metabolic Lab",
                   page_icon=str(Path(__file__).parent / "assets/images/brand-mark.png"),
                   layout="wide", initial_sidebar_state="expanded")
st.markdown(CSS, unsafe_allow_html=True)
st.markdown(navigation_css(), unsafe_allow_html=True)

PAGES = {
    "Home Dashboard": ("home", "home"),
    "Simulation": ("simulation", "show_chart"),
    "AI Interpretation": ("assistant", "auto_awesome"),
    "Scenario Optimization": ("optimization", "trending_up"),
    "Model Calibration": ("calibration", "tune"),
    "About GlucoTwin": ("about", "info"),
}

@st.cache_data(show_spinner=False)
def run_model(patient, scenario):
    return simulate(patient, scenario)

def snapshot(patient, scenario, label):
    result = run_model(patient, scenario)
    return {"id": uuid4().hex, "label": label, "time": datetime.now().strftime("%d %b · %H:%M"),
            "patient": patient, "scenario": scenario, "result": result,
            "analysis": analyze(result, scenario), "metrics": metrics(result)}

def navigate(page):
    st.session_state.page = page

def add_snapshot(s):
    st.session_state.current = s
    st.session_state.history = [s] + st.session_state.history[:19]

if "current" not in st.session_state:
    initial = replace(default_day(), walks=(Walk(20*60+30, 20, 1.5),))
    s = snapshot(Patient(), initial, "Example scenario")
    st.session_state.current = s
    st.session_state.history = [s]
    st.session_state.page = "Home Dashboard"
    st.session_state.editor_version = 0

with st.sidebar:
    brand()
    st.markdown('<div class="nav-label">Workspace</div>', unsafe_allow_html=True)
    for page, (slug, _) in PAGES.items():
        st.button(page, key="nav_"+slug,
                  type="primary" if st.session_state.page == page else "secondary",
                  width="stretch", on_click=navigate, args=(page,))
    st.markdown("---")
    st.caption("METABOLIC LAB · EDUCATIONAL PROTOTYPE")

current = st.session_state.current
sc, patient = current["scenario"], current["patient"]
page = st.session_state.page

def go_chart(fig):
    st.plotly_chart(fig, width="stretch", config={"displaylogo": False, "scrollZoom": False})

def indicators(s):
    a = s["analysis"]
    cols = st.columns(4)
    for col, label, value, helptext in zip(cols,
        ["Average", "Maximum", "Minimum", "Range"],
        [f'{a["mean"]:.1f}', f'{a["max"]:.1f}', f'{a["min"]:.1f}', f'{a["range"]:.1f}'],
        ["Arithmetic mean of sampled values", "At " + clock(a["max_time"]),
         "At " + clock(a["min_time"]), "Maximum minus minimum"]):
        col.metric(label, value + " mg/dL", help=helptext)

def card(title, copy, kind, destination):
    with st.container(border=True):
        st.markdown(f'<div class="workspace-card {kind}"><span class="card-icon">{icon(kind)}</span>'
                    f'<div class="card-kicker">Workspace</div><div class="card-title">{title}</div>'
                    f'<div class="card-copy">{copy}</div></div>', unsafe_allow_html=True)
        st.button("Open " + title, key="card_"+kind, width="stretch",
                  on_click=navigate, args=(destination,))

if page == "Home Dashboard":
    st.markdown('<div class="dashboard-top"><span class="eyebrow">Metabolic Lab / Overview</span>'
                '<span class="status-pill">Educational workspace</span></div>', unsafe_allow_html=True)
    hero()
    st.button("Start a new simulation", key="home_start", type="primary",
              on_click=navigate, args=("Simulation",))
    st.markdown('<div class="section-label">Explore the lab</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Choose a workspace</div>', unsafe_allow_html=True)
    cards = [
        ("Simulation", "Build a day from meals, activity and sleep.", "simulation", "Simulation"),
        ("AI interpretation", "Read a grounded educational report.", "assistant", "AI Interpretation"),
        ("Optimization", "Explore the mathematical scenario search.", "optimization", "Scenario Optimization"),
        ("Calibration", "Estimate parameters from synthetic observations.", "calibration", "Model Calibration")]
    for offset in (0, 2):
        for col, data in zip(st.columns(2), cards[offset:offset+2]):
            with col:
                card(*data)
    st.markdown('<div class="section-label">Session activity</div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    c1.metric("Saved simulations", len(st.session_state.history))
    c2.metric("Meals in current scenario", len(sc.meals))
    c3.metric("Activity sessions", len(sc.walks))
    st.markdown("#### Recent simulations")
    for s in st.session_state.history[:5]:
        with st.container(border=True):
            left, right = st.columns([4,1])
            left.markdown(f'**{s["label"]}** · {s["time"]}')
            left.caption(f'Simulated mean {s["analysis"]["mean"]:.1f} mg/dL · '
                         f'peak at {clock(s["analysis"]["max_time"])}')
            if right.button("Open", key="open_"+s["id"], width="stretch"):
                st.session_state.current = s
                navigate("Simulation")
                st.session_state.editor_version += 1
                st.rerun()

elif page == "Simulation":
    heading("Workspace / 01", "Simulation studio", "Configure a synthetic day and inspect the model output.")
    version = st.session_state.editor_version
    with st.form("scenario_form_"+str(version)):
        st.markdown("### Model settings")
        names = list(PROFILES)
        matching = next((n for n in names if replace(PROFILES[n], weight_kg=patient.weight_kg) == patient), names[1])
        c1,c2 = st.columns(2)
        profile = c1.selectbox("Illustrative model profile", names, index=names.index(matching))
        weight = c2.number_input("Model weight (kg)", 40, 130, int(patient.weight_kg))
        use_fit = st.checkbox("Use calibrated parameters", value=False,
                              disabled="fitted_patient" not in st.session_state)
        st.divider()
        art, inputs = st.columns([1, 2])
        with art:
            st.markdown("### Nutrition")
            picture("repas.jpg", "Overhead view of a rice and vegetable bowl",
                    "Meal example · The photo does not represent the quantities entered.")
        with inputs:
            st.caption("Add meals with a 24-hour time and carbohydrate quantity.")
            meals = st.data_editor(pd.DataFrame(
                [{"Time": clock(m.time_min), "Carbohydrates (g)": float(m.carbs_g)} for m in sc.meals],
                columns=["Time", "Carbohydrates (g)"]), num_rows="dynamic", key="meals_"+str(version),
                column_config={"Time": st.column_config.TextColumn("Time (HH:MM)", required=True),
                               "Carbohydrates (g)": st.column_config.NumberColumn(min_value=0, max_value=300, required=True)},
                width="stretch", hide_index=True)
        st.divider()
        art, inputs = st.columns([1, 2])
        with art:
            st.markdown("### Physical activity")
            picture("activite.jpg", "People running in a park",
                    "Physical activity · Example of movement. Duration and intensity come from the inputs.")
        with inputs:
            st.caption("Add or remove activity sessions.")
            walks = st.data_editor(pd.DataFrame(
                [{"Time": clock(w.start_min), "Duration (min)": float(w.duration_min),
                  "Intensity": float(w.intensity)} for w in sc.walks],
                columns=["Time","Duration (min)","Intensity"]), num_rows="dynamic", key="walks_"+str(version),
                column_config={"Time": st.column_config.TextColumn("Time (HH:MM)", required=True),
                    "Duration (min)": st.column_config.NumberColumn(min_value=1, max_value=180, required=True),
                    "Intensity": st.column_config.SelectboxColumn(options=[1.0,1.5,2.0], required=True)},
                width="stretch", hide_index=True)
        st.divider()
        art, inputs = st.columns([1, 2])
        with art:
            st.markdown("### Sleep")
            picture("sommeil.jpg", "Person sleeping in a bed",
                    "Sleep · Duration of the previous night's sleep.")
        with inputs:
            sleep = st.slider("Previous night's sleep (hours)", 3.0, 10.0, float(sc.sleep_hours), .5)
        submit = st.form_submit_button("Run simulation", type="primary", width="stretch")
    def parse_time(value):
        dt = datetime.strptime(str(value).strip(), "%H:%M")
        return dt.hour * 60 + dt.minute
    if submit:
        try:
            ms = tuple(sorted((Meal(parse_time(r["Time"]), float(r["Carbohydrates (g)"]))
                for _,r in meals.iterrows()), key=lambda m:m.time_min))
            ws = tuple(Walk(parse_time(r["Time"]), float(r["Duration (min)"]), float(r["Intensity"]))
                       for _,r in walks.iterrows())
            if any(w.start_min + w.duration_min > 1440 for w in ws):
                raise ValueError("Activity must end within the day.")
            if any(m.carbs_g < 0 or m.carbs_g > 300 for m in ms):
                raise ValueError("Carbohydrates must be between 0 and 300 g.")
            p = replace(st.session_state.fitted_patient if use_fit else PROFILES[profile], weight_kg=float(weight))
            with st.spinner("Solving the metabolic model…"):
                s = snapshot(p, Scenario(ms, ws, sleep), "Custom scenario")
            add_snapshot(s)
            st.session_state.editor_version += 1
            st.rerun()
        except (ValueError, TypeError, KeyError, OverflowError) as exc:
            st.error("Check the meal and activity entries. Use HH:MM and valid numeric values. " + str(exc))
    st.markdown("### Simulation results")
    indicators(current)
    reference = Scenario(sc.meals, (), 8.0)
    ref_result = run_model(patient, reference)
    show_ref = st.checkbox("Compare with the same meals, no activity and 8 h sleep", value=True)
    curves = {"Current scenario": current["result"]}
    if show_ref:
        curves["Reference"] = ref_result
    go_chart(curve(curves, sc))
    st.caption("Dotted lines mark meals. Shaded violet bands mark activity. The teal band is an illustrative 70–140 mg/dL interval.")
    st.button("Interpret these results", type="primary", on_click=navigate, args=("AI Interpretation",))

elif page == "AI Interpretation":
    heading("Workspace / 02", "AI interpretation", "Explore a report grounded in the current simulation’s calculated indicators.")
    left,right = st.columns([2,1])
    with right:
        workflow()
        st.caption("The model simulates, the analysis calculates, and the assistant explains the results.")
    with left:
        st.markdown("### Scientific assistant")
        st.write("The analysis engine measures the curve first. The optional AI service selects relevant verified explanations. Numerical values are inserted locally.")
        remote = st.checkbox("Enable OpenAI-assisted selection for this request", value=False)
        if remote:
            st.caption("The verified summary and your question, if supplied, will be sent to OpenAI. Do not enter personal information.")
        if remote and not os.environ.get("OPENAI_API_KEY"):
            st.info("No API key is configured. Local analysis remains available.")
    a = current["analysis"]
    st.markdown("### Simulation report")
    indicators(current)
    facts = statements(a)
    if st.button("Generate report", type="primary"):
        with st.spinner("Preparing verified observations…"):
            topics, status = select_topics(a, enable_remote=remote)
        st.session_state.report = (current["id"], topics, status)
    report = st.session_state.get("report")
    topics, status = (report[1], report[2]) if report and report[0] == current["id"] else (
        ["overview","variation","peaks","meals","activity","limits"], "Local analysis · no AI service used")
    st.caption(status)
    titles = {"overview":"Curve overview", "variation":"Variation and rates", "peaks":"Local peaks",
              "meals":"Meals and timing", "activity":"Activity intervals", "limits":"Limitations"}
    for topic in topics:
        with st.container(border=True):
            st.markdown("**"+titles[topic]+"**")
            st.write(facts[topic])
    with st.expander("Increasing and decreasing intervals"):
        st.dataframe(pd.DataFrame([{"From":clock(i["start"]), "To":clock(i["end"]),
            "Direction": {1:"Rising", -1:"Falling", 0:"Near-flat"}[i["direction"]],
            "Rate (mg/dL/min)":round(i["rate"],3)} for i in a["intervals"]]), hide_index=True)
        st.caption("Intervals use sampled slopes with a ±0.05 mg/dL/min threshold.")
    st.markdown("### Ask about this simulation")
    with st.form("ask"):
        question = st.text_input("Question", placeholder="What happened after the meals?", max_chars=400)
        ask = st.form_submit_button("Ask assistant")
    if ask and question.strip():
        with st.spinner("Selecting relevant observations…"):
            topics, status = select_topics(a, question, remote)
        st.caption(status)
        for topic in topics:
            st.write(facts[topic])
    st.markdown("### Compare saved scenarios")
    history = st.session_state.history
    if len(history) < 2:
        st.info("Run another simulation to compare two saved scenarios.")
    else:
        labels = {s["id"]: f'{s["label"]} · {s["time"]} · {s["id"][:4]}' for s in history}
        ids = list(labels)
        l,r = st.columns(2)
        one = l.selectbox("Scenario A", ids, format_func=labels.get)
        two = r.selectbox("Scenario B", ids, index=1, format_func=labels.get)
        x,y = (next(s for s in history if s["id"]==v) for v in (one,two))
        go_chart(curve({"A":x["result"], "B":y["result"]}) if one != two else curve({"A":x["result"]}))
        st.write(f'B minus A: mean {y["analysis"]["mean"]-x["analysis"]["mean"]:+.1f} mg/dL; '
                 f'maximum {y["analysis"]["max"]-x["analysis"]["max"]:+.1f} mg/dL.')

elif page == "Scenario Optimization":
    heading("Workspace / 03", "Scenario optimization", "Compare candidates in a finite search over dinner timing and activity.")
    st.markdown("### Objective and search")
    st.write("The original optimizer evaluates a grid of dinner times, walking delays and durations. "
             "Its cost combines area above 140 mg/dL, peak excess, walking duration and dinner shift. "
             "The search includes an eight-hour tail after midnight.")
    st.caption("This is a mathematical objective for synthetic scenarios. It is not a recommended plan.")
    if not sc.meals:
        st.warning("Add at least one meal in Simulation before running the search.")
    else:
        budget = st.slider("Maximum walking duration (min)", 10, 45, 30, 5)
        intensity = st.select_slider("Candidate activity intensity", [1.0,1.5,2.0])
        st.caption("The last chronological meal is treated as dinner by the search.")
        if st.button("Evaluate candidates", type="primary"):
            with st.spinner("Evaluating the scenario grid. This may take a few minutes…"):
                best, table = optimize_day(patient, sc, walk_budget_min=float(budget), intensity=float(intensity))
                best_s = snapshot(patient, best.scenario, "Optimized scenario")
                st.session_state.optimization = (current["id"], best, table, best_s)
        opt = st.session_state.get("optimization")
        if opt and opt[0] == current["id"]:
            _, best, table, best_s = opt
            st.markdown("### Lowest-cost candidate")
            st.write(describe_plan(best))
            c1,c2,c3=st.columns(3)
            c1.metric("Objective cost", f"{best.cost:.2f}")
            c2.metric("Simulated peak", f"{best.peak:.1f} mg/dL")
            c3.metric("Candidates evaluated", len(table))
            go_chart(curve({"Current":current["result"], "Candidate":best_s["result"]}, best.scenario))
            st.dataframe(table.head(15), hide_index=True, width="stretch")
            if st.button("Open candidate in simulation"):
                add_snapshot(best_s)
                st.session_state.editor_version += 1
                navigate("Simulation")
                st.rerun()

elif page == "Model Calibration":
    heading("Workspace / 04", "Model calibration", "Estimate selected parameters against synthetic observations.")
    st.info("All observations here are generated by the model with optional noise. They do not represent a real person.")
    selected = st.multiselect("Parameters to estimate", list(PARAM_NAMES), default=list(PARAM_NAMES))
    c1,c2,c3 = st.columns(3)
    true_p3 = c1.slider("Synthetic p3 × 10⁵", 2.0, 20.0, 5.0, .5)
    true_tmax = c2.slider("Synthetic absorption peak (min)", 30, 110, 70, 5)
    noise = c3.slider("Synthetic noise (mg/dL)", 0, 12, 4)
    if st.button("Estimate parameters", type="primary", disabled=not selected):
        with st.spinner("Fitting the selected parameters…"):
            start = Patient()
            hidden = replace(start, p3=true_p3*1e-5, meal_tmax=float(true_tmax), p1=.017)
            t,g = make_synthetic_cgm(hidden, sc, noise_sd=float(noise), seed=1)
            out = fit_selected(t, g, sc, start, selected)
            before, after = run_model(start, sc), run_model(out.fitted, sc)
            st.session_state.calibration = (current["id"], t,g,out,before,after,selected)
            if out.success:
                st.session_state.fitted_patient = out.fitted
    cal = st.session_state.get("calibration")
    if cal and cal[0] == current["id"]:
        _,t,g,out,before,after,selected = cal
        st.markdown("### Estimation results")
        c1,c2,c3=st.columns(3)
        c1.metric("RMSE before", f"{out.rmse_before:.2f} mg/dL")
        c2.metric("RMSE after", f"{out.rmse_after:.2f} mg/dL")
        c3.metric("Solver", "Converged" if out.success else "Stopped")
        go_chart(calibration_curve(t,g,before,after))
        st.dataframe(pd.DataFrame([{"Parameter":n,"Estimated":getattr(out.fitted,n)} for n in selected]),
                     hide_index=True, width="stretch")
        st.caption("Least squares fits the sampled curve. Parameters may compensate for one another.")

else:
    heading("Reference / About", "About GlucoTwin", "An educational metabolic simulation workspace.")
    hero()
    st.write("GlucoTwin brings together a glucose–insulin model, numerical analysis, scenario search and synthetic calibration.")
    st.write("The illustrations are conceptual. The glucose charts use the actual numerical model output.")

trust()
st.markdown('<div class="foot">GlucoTwin · Metabolic Lab &nbsp; / &nbsp; Educational use only</div>',
            unsafe_allow_html=True)
