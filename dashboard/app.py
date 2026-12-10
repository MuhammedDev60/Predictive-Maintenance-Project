"""Wind turbine SCADA monitoring dashboard and reported regression results.

Input: data/processed/scada_clean.csv, prepared by the team.
Model comparison: dashboard/regression_results.json (reported notebook outputs).
Run from the project root: python dashboard/app.py
"""
from pathlib import Path
import json

import joblib
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import Dash, Input, Output, dcc, html


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = PROJECT_ROOT / "data" / "processed" / "scada_clean.csv"
MODEL_PATH = PROJECT_ROOT / "models" / "rf_power_model.joblib"

# Matches the status_types table defined in Data.ipynb.
STATUS_NAMES = {
    0: "Normal", 1: "Derated", 2: "Idling",
    3: "Service", 4: "Downtime", 5: "Other",
}
REQUIRED_COLUMNS = {
    "asset_id", "time_stamp", "status_type_id", "train_test",
    "wind_speed", "power_output", "gearbox_temp",
}


def load_data(path: Path) -> pd.DataFrame:
    if not path.is_file():
        raise FileNotFoundError(
            f"Cleaned dataset not found: {path}\n"
            "Run Data.ipynb through cell 17 first to export scada_clean.csv."
        )
    df = pd.read_csv(path, parse_dates=["time_stamp"])
    missing = REQUIRED_COLUMNS.difference(df.columns)
    if missing:
        raise ValueError(f"Required columns missing from cleaned data: {sorted(missing)}")
    if df["time_stamp"].isna().any():
        raise ValueError("time_stamp contains invalid or missing dates.")
    df["status_name"] = df["status_type_id"].map(STATUS_NAMES).fillna("Unknown")
    return df



# Regression metrics are recorded outputs from the team's notebooks, not
# predictions calculated by this dashboard. They do not change with SCADA filters.
REGRESSION_PATH = Path(__file__).resolve().parent / "regression_results.json"
with REGRESSION_PATH.open(encoding="utf-8") as results_file:
    regression_report = json.load(results_file)
regression_models = pd.DataFrame(regression_report["models"])

CLASSIFICATION_PATH = Path(__file__).resolve().parent / "classification_results.json"
with CLASSIFICATION_PATH.open(encoding="utf-8") as clf_file:
    classification_report = json.load(clf_file)
classification_models = pd.DataFrame(classification_report["models"]).sort_values(
    "test_f1", ascending=False
).reset_index(drop=True)
classification_top5 = classification_models.head(5).copy()

# Helps confirm the running app is using the updated dashboard files.
print(f"Dashboard loaded: {Path(__file__).resolve()}")
print(f"Regression results loaded: {REGRESSION_PATH}")
print(f"Classification results loaded: {CLASSIFICATION_PATH}")

rf_bundle = joblib.load(MODEL_PATH) if MODEL_PATH.is_file() else None
if rf_bundle is not None:
    print(f"Random Forest model loaded: {MODEL_PATH}")
else:
    print(f"Random Forest model not found at {MODEL_PATH} — live predictor disabled.")


def regression_comparison_chart():
    order = regression_models.sort_values("rmse")["model"].tolist()
    fig = px.bar(
        regression_models, x="model", y="rmse", color="model",
        category_orders={"model": order},
        title="Test RMSE by regression model (lower is better)",
        labels={"model": "Model", "rmse": "Test RMSE (Watts)"},
        text="rmse",
    )
    fig.update_traces(texttemplate="%{text:,.0f}", textposition="outside")
    fig.update_layout(showlegend=False, xaxis_tickangle=-25, margin={"b": 100})
    return fig


def regression_table():
    header = html.Tr([html.Th(x, style={"textAlign": "left", "padding": "8px"}) for x in
                      ["Model", "MAE (W)", "RMSE (W)", "R²", "Train RMSE (W)"]])
    body = []
    for row in regression_models.itertuples():
        values = [row.model, f"{row.mae:,}", f"{row.rmse:,}", f"{row.r2:.3f}",
                  f"{row.train_rmse:,.2f}" if pd.notna(row.train_rmse) and row.model in {"Linear Regression", "Ridge Regression", "Lasso Regression"} else (f"{row.train_rmse:,.0f}" if pd.notna(row.train_rmse) else "Not reported")]
        body.append(html.Tr([html.Td(v, style={"padding": "8px", "borderBottom": "1px solid #dfe7ea"})
                             for v in values]))
    return html.Table([html.Thead(header), html.Tbody(body)], style={
        "width": "100%", "borderCollapse": "collapse", "fontSize": "14px"
    })


def classification_f1_chart():
    colors = ["#143628", "#245C44", "#3B7A5E", "#5A9279", "#7FA895", "#A6A197", "#B6B1A7", "#C8C3B9"]
    df_plot = classification_models.iloc[::-1]
    fig = go.Figure(go.Bar(
        x=df_plot["test_f1"],
        y=df_plot["model"],
        orientation="h",
        marker_color=colors[:len(df_plot)][::-1],
        text=[f"{v:.3f}" for v in df_plot["test_f1"]],
        textposition="outside",
    ))
    fig.update_layout(
        title="Fault Detection Test F1-Score — All 8 Models",
        xaxis_title="Test Fault F1-Score (239,350 unseen rows)",
        yaxis_title="",
        xaxis={"range": [0, 0.98]},
        margin={"l": 180, "r": 40, "t": 50, "b": 50},
        height=400,
    )
    return fig


def classification_top5_metrics_chart():
    fig = go.Figure()
    fig.add_trace(go.Bar(
        name="Precision", x=classification_top5["model"], y=classification_top5["precision"],
        marker_color="#245C44", text=[f"{v:.1%}" for v in classification_top5["precision"]],
        textposition="outside",
    ))
    fig.add_trace(go.Bar(
        name="Recall", x=classification_top5["model"], y=classification_top5["recall"],
        marker_color="#B85D19", text=[f"{v:.1%}" for v in classification_top5["recall"]],
        textposition="outside",
    ))
    fig.add_trace(go.Bar(
        name="Test F1", x=classification_top5["model"], y=classification_top5["test_f1"],
        marker_color="#143628", text=[f"{v:.3f}" for v in classification_top5["test_f1"]],
        textposition="outside",
    ))
    fig.update_layout(
        barmode="group",
        title="Top 5 — Precision, Recall & Test F1",
        yaxis_title="Score",
        yaxis={"range": [0, 1.08]},
        xaxis_tickangle=-18,
        margin={"b": 90},
        height=410,
    )
    return fig


def classification_top5_overfit_chart():
    fig = go.Figure()
    fig.add_trace(go.Bar(
        name="Train F1", x=classification_top5["model"], y=classification_top5["train_f1"],
        marker_color="#7FA895", text=[f"{v:.3f}" for v in classification_top5["train_f1"]],
        textposition="outside",
    ))
    fig.add_trace(go.Bar(
        name="Test F1", x=classification_top5["model"], y=classification_top5["test_f1"],
        marker_color="#143628", text=[f"{v:.3f}" for v in classification_top5["test_f1"]],
        textposition="outside",
    ))
    fig.update_layout(
        barmode="group",
        title="Top 5 — Train F1 vs. Test F1 (Gap)",
        yaxis_title="F1-Score",
        yaxis={"range": [0, 1.08]},
        xaxis_tickangle=-18,
        margin={"b": 90},
        height=410,
    )
    return fig


def classification_table():
    cols = ["Rank", "Model", "Precision", "Recall", "Test F1", "Train F1", "Gap", "Threshold", "Parameters"]
    header = html.Tr([html.Th(x, style={"textAlign": "left", "padding": "8px", "borderBottom": "2px solid #143628"})
                      for x in cols])
    body = []
    for row in classification_models.itertuples():
        is_best = row.rank == 1
        row_style = {"backgroundColor": "#e7efea", "fontWeight": "600"} if is_best else {}
        values = [
            f"#{row.rank}",
            row.model,
            f"{row.precision:.1%}",
            f"{row.recall:.1%}",
            f"{row.test_f1:.3f}",
            f"{row.train_f1:.3f}",
            f"+{row.gap:.3f}",
            f"{row.threshold:.2f}",
            row.parameters,
        ]
        body.append(html.Tr(
            [html.Td(v, style={"padding": "8px", "borderBottom": "1px solid #dfe7ea"}) for v in values],
            style=row_style,
        ))
    return html.Table([html.Thead(header), html.Tbody(body)], style={
        "width": "100%", "borderCollapse": "collapse", "fontSize": "14px"
    })


data = load_data(DATA_PATH)
minimum_date = data["time_stamp"].min().date()
maximum_date = data["time_stamp"].max().date()

assets = sorted(data["asset_id"].dropna().unique().tolist())
statuses = sorted(data["status_name"].dropna().unique().tolist())
splits = sorted(data["train_test"].dropna().unique().tolist())

app = Dash(__name__)
app.title = "Wind Turbine Performance Dashboard"

CARD = {
    "backgroundColor": "#ffffff", "padding": "18px", "borderRadius": "10px",
    "boxShadow": "0 1px 5px #d9e4e6", "minWidth": "170px", "flex": "1",
}


def kpi_card(title, component_id):
    return html.Div([
        html.Div(title, style={"fontSize": "13px", "color": "#52636d"}),
        html.H2(id=component_id, style={"margin": "8px 0 0"}),
    ], style=CARD)


app.layout = html.Div([
    html.H1("Wind Turbine Performance Monitoring"),
    html.P("Interactive exploration of cleaned Wind Farm A SCADA readings."),
    html.Div([
        html.Div([
            html.Label("Turbine(s)"),
            dcc.Dropdown(
                id="asset-filter",
                options=[{"label": str(a), "value": a} for a in assets],
                value=assets, multi=True,
            ),
        ], style={"flex": "1", "minWidth": "180px"}),
        html.Div([
            html.Label("Date range"),
            dcc.DatePickerRange(
                id="date-filter", min_date_allowed=minimum_date,
                max_date_allowed=maximum_date, start_date=minimum_date,
                end_date=maximum_date, display_format="YYYY-MM-DD",
            ),
        ], style={"flex": "1", "minWidth": "280px"}),
        html.Div([
            html.Label("Turbine status"),
            dcc.Dropdown(
                id="status-filter",
                options=[{"label": s, "value": s} for s in statuses],
                value=statuses, multi=True,
            ),
        ], style={"flex": "1", "minWidth": "180px"}),
        html.Div([
            html.Label("Data split"),
            dcc.Dropdown(
                id="split-filter",
                options=[{"label": s, "value": s} for s in splits],
                value=splits, multi=True,
            ),
        ], style={"flex": "1", "minWidth": "180px"}),
    ], style={"display": "flex", "gap": "18px", "flexWrap": "wrap", "marginBottom": "20px"}),
    html.Div(id="empty-message", style={"color": "#a33b33", "marginBottom": "10px"}),
    html.Div([
        kpi_card("SCADA readings", "readings-kpi"),
        kpi_card("Turbines", "turbines-kpi"),
        kpi_card("Average power output (source units)", "power-kpi"),
        kpi_card("Average wind speed (source units)", "wind-kpi"),
        kpi_card("Average gearbox temperature (source units)", "gearbox-kpi"),
    ], style={"display": "flex", "flexWrap": "wrap", "gap": "12px"}),
    html.Div([
        dcc.Graph(id="power-trend"),
        dcc.Graph(id="asset-power"),
        dcc.Graph(id="status-distribution"),
        dcc.Graph(id="wind-band-power"),
    ], style={"display": "grid", "gridTemplateColumns": "repeat(auto-fit, minmax(360px, 1fr))"}),
    html.P(
        "KPIs summarize filtered SCADA rows, not unique failure events or energy generated. "
        "Measurement units are not assumed because the notebook's data dictionary does not specify them.",
        style={"fontSize": "12px", "color": "#52636d"},
    ),
    html.H2("Power Output Prediction — Regression Model Comparison",
            style={"marginTop": "35px"}),
    html.P(
        "Test results are reported in the six regression notebooks; Train RMSE for Linear, "
        "Ridge and Lasso was calculated from the supplied SCADA CSV using the original "
        "notebook methods (80/20 random train/test split, random_state=42). "
        "These evaluation metrics are fixed and are NOT recalculated "
        "when dashboard filters change.",
    ),
    html.Div([
        html.Div([html.Div("Selected model (lowest test RMSE)"), html.H3("Random Forest")], style=CARD),
        html.Div([html.Div("Best test RMSE (W)"), html.H3("8,676")], style=CARD),
        html.Div([html.Div("Best test R²"), html.H3("0.994")], style=CARD),
    ], style={"display": "flex", "flexWrap": "wrap", "gap": "12px", "marginBottom": "16px"}),
    dcc.Graph(id="regression-rmse-chart", figure=regression_comparison_chart()),
    html.H3("Regression Model Comparison Table"),
    html.P("Train RMSE values updated for all 6 models.",
           style={"color": "#146c43", "fontWeight": "600"}),
    html.Div(regression_table(), style={"overflowX": "auto", "backgroundColor": "white",
                                        "padding": "12px", "borderRadius": "10px"}),
    html.P(
        "Random Forest has the lowest reported test RMSE (8,676 W), versus "
        "43,446 W for the Linear Regression baseline.",
        style={"fontSize": "13px", "color": "#52636d", "marginTop": "12px"},
    ),
    html.H2("Fault Detection — Classification Model Comparison (8 Models & Top 5)",
            style={"marginTop": "40px"}),
    html.P(
        "Evaluated on all 1,196,747 Wind Farm A SCADA readings with 19 engineered features "
        "(80/20 stratified split, 239,350 unseen test rows, 3,313 fault rows). "
        "These evaluation metrics are fixed and are NOT recalculated when dashboard filters change.",
    ),
    html.Div([
        html.Div([html.Div("Selected model (highest Test F1)"), html.H3("XGBoost (600t, d12, w5)")], style=CARD),
        html.Div([html.Div("Best Test F1-Score"), html.H3("0.843")], style=CARD),
        html.Div([html.Div("Recall / Precision"), html.H3("88.6% / 80.3%")], style=CARD),
        html.Div([html.Div("Train–Test F1 Gap"), html.H3("+0.081")], style=CARD),
    ], style={"display": "flex", "flexWrap": "wrap", "gap": "12px", "marginBottom": "16px"}),
    dcc.Graph(id="classification-f1-chart", figure=classification_f1_chart()),
    html.Div([
        dcc.Graph(id="classification-top5-metrics", figure=classification_top5_metrics_chart()),
        dcc.Graph(id="classification-top5-overfit", figure=classification_top5_overfit_chart()),
    ], style={"display": "grid", "gridTemplateColumns": "repeat(auto-fit, minmax(420px, 1fr))",
              "gap": "16px", "marginTop": "12px"}),
    html.H3("Classification Model Comparison Table (All 8 Models — Top 5 Highlighted in Charts)"),
    html.Div(classification_table(), style={"overflowX": "auto", "backgroundColor": "white",
                                            "padding": "12px", "borderRadius": "10px"}),
    html.P(
        "XGBoost (600t, d12, w5) leads all 8 models with 0.843 Test F1, 88.6% recall, 80.3% precision, "
        "and the smallest generalization gap (+0.081) among the Top 5 models.",
        style={"fontSize": "13px", "color": "#52636d", "marginTop": "12px"},
    ),
    html.Div([
        html.H2("Live Power Output Predictor (Random Forest)", style={"margin": "0"}),
        html.Button(
            "Randomize Real Sample",
            id="randomize-btn",
            n_clicks=0,
            style={
                "backgroundColor": "#0b5ed7", "color": "#ffffff", "border": "none",
                "padding": "10px 16px", "borderRadius": "8px", "cursor": "pointer",
                "fontSize": "14px", "fontWeight": "600",
            },
        ),
    ], style={"display": "flex", "alignItems": "center", "justifyContent": "space-between",
              "flexWrap": "wrap", "gap": "12px", "marginTop": "35px", "marginBottom": "8px"}),
    html.P(
        "Enter your own sensor readings or click 'Randomize Real Sample' to pull a random row "
        "from scada_clean.csv and compare the Random Forest prediction against the actual power output."
    ),
    html.Div([
        html.Div([
            html.Div([
                html.Label("Wind Speed"),
                dcc.Input(id="pred-wind-speed", type="number", value=8.5, step="any",
                          style={"width": "100%", "padding": "6px"}),
            ]),
            html.Div([
                html.Label("Ambient Temp"),
                dcc.Input(id="pred-ambient-temp", type="number", value=18.0, step="any",
                          style={"width": "100%", "padding": "6px"}),
            ]),
            html.Div([
                html.Label("Wind Direction (°)"),
                dcc.Input(id="pred-wind-dir", type="number", value=180.0, min=0, max=360, step="any",
                          style={"width": "100%", "padding": "6px"}),
            ]),
            html.Div([
                html.Label("Gearbox Temp"),
                dcc.Input(id="pred-gearbox-temp", type="number", value=55.0, step="any",
                          style={"width": "100%", "padding": "6px"}),
            ]),
            html.Div([
                html.Label("Nacelle Temp"),
                dcc.Input(id="pred-nacelle-temp", type="number", value=30.0, step="any",
                          style={"width": "100%", "padding": "6px"}),
            ]),
            html.Div([
                html.Label("Turbine Status"),
                dcc.Dropdown(
                    id="pred-status",
                    options=[{"label": s, "value": s} for s in statuses],
                    value="Normal", clearable=False,
                ),
            ]),
            html.Div([
                html.Label("Hour (0–23)"),
                dcc.Input(id="pred-hour", type="number", value=12, min=0, max=23, step=1,
                          style={"width": "100%", "padding": "6px"}),
            ]),
            html.Div([
                html.Label("Month (1–12)"),
                dcc.Input(id="pred-month", type="number", value=6, min=1, max=12, step=1,
                          style={"width": "100%", "padding": "6px"}),
            ]),
            html.Div([
                html.Label("Day of Week (0=Mon, 6=Sun)"),
                dcc.Input(id="pred-dow", type="number", value=2, min=0, max=6, step=1,
                          style={"width": "100%", "padding": "6px"}),
            ]),
        ], style={
            "display": "grid", "gridTemplateColumns": "repeat(auto-fit, minmax(170px, 1fr))",
            "gap": "14px", "flex": "3", "minWidth": "300px",
        }),
        html.Div([
            dcc.Store(id="randomized-sample"),
            html.Div("Predicted Power Output", style={"fontSize": "14px", "color": "#52636d"}),
            html.H2(id="predicted-power-output", style={"margin": "10px 0 6px", "color": "#0b5ed7"}),
            html.Div(id="prediction-note", style={"fontSize": "12px", "color": "#52636d"}),
            html.Div(id="actual-sample-note", style={"fontSize": "13px", "color": "#146c43",
                                                     "fontWeight": "600", "marginTop": "8px"}),
        ], style={**CARD, "flex": "1", "minWidth": "240px", "alignSelf": "center"}),
    ], style={
        "display": "flex", "flexWrap": "wrap", "gap": "20px", "backgroundColor": "#ffffff",
        "padding": "20px", "borderRadius": "10px", "boxShadow": "0 1px 5px #d9e4e6",
    }),
], style={
    "backgroundColor": "#f2f6f7", "padding": "24px", "minHeight": "100vh",
    "fontFamily": "Arial, sans-serif", "color": "#18323b",
})


def blank_chart(title):
    fig = px.scatter(title=title)
    fig.update_layout(annotations=[dict(
        text="No data for the selected filters", x=0.5, y=0.5,
        xref="paper", yref="paper", showarrow=False,
    )])
    return fig


@app.callback(
    Output("readings-kpi", "children"),
    Output("turbines-kpi", "children"),
    Output("power-kpi", "children"),
    Output("wind-kpi", "children"),
    Output("gearbox-kpi", "children"),
    Output("power-trend", "figure"),
    Output("asset-power", "figure"),
    Output("status-distribution", "figure"),
    Output("wind-band-power", "figure"),
    Output("empty-message", "children"),
    Input("asset-filter", "value"),
    Input("date-filter", "start_date"),
    Input("date-filter", "end_date"),
    Input("status-filter", "value"),
    Input("split-filter", "value"),
)
def update_dashboard(selected_assets, start_date, end_date, selected_statuses, selected_splits):
    selected_assets = selected_assets or []
    selected_statuses = selected_statuses or []
    selected_splits = selected_splits or []
    if not start_date or not end_date:
        filtered = data.iloc[0:0]
    else:
        # Inclusive end date, regardless of the reading's time of day.
        start = pd.Timestamp(start_date).normalize()
        end_exclusive = pd.Timestamp(end_date).normalize() + pd.Timedelta(days=1)
        filtered = data.loc[
            data["asset_id"].isin(selected_assets)
            & data["status_name"].isin(selected_statuses)
            & data["train_test"].isin(selected_splits)
            & data["time_stamp"].ge(start)
            & data["time_stamp"].lt(end_exclusive)
        ]

    if filtered.empty:
        titles = ["Average power by month", "Average power by turbine",
                  "SCADA readings by status", "Average power by wind-speed band"]
        return ("0", "0", "N/A", "N/A", "N/A",
                *(blank_chart(t) for t in titles),
                "No readings match the selected filters.")

    monthly = (filtered.assign(month=filtered["time_stamp"].dt.to_period("M").dt.to_timestamp())
               .groupby("month", as_index=False)["power_output"].mean())
    trend = px.line(monthly, x="month", y="power_output",
                    markers=True, title="Average power by month",
                    labels={"month": "Month", "power_output": "Average power (source units)"})

    by_asset = filtered.groupby("asset_id", as_index=False)["power_output"].mean()
    by_asset["asset_id"] = by_asset["asset_id"].astype(str)
    asset_chart = px.bar(by_asset, x="asset_id", y="power_output",
                         title="Average power by turbine",
                         labels={"asset_id": "Turbine ID", "power_output": "Average power (source units)"})

    by_status = filtered.groupby("status_name", as_index=False).size()
    status_chart = px.pie(by_status, names="status_name", values="size",
                          title="SCADA readings by status")

    # Same 4/10 wind-speed thresholds used in notebook SQL query 7.
    wind_bands = filtered.assign(wind_band=np.select(
        [filtered["wind_speed"] < 4, filtered["wind_speed"] <= 10],
        ["Low Wind", "Medium Wind"], default="High Wind",
    ))
    band_summary = (wind_bands.groupby("wind_band", observed=True, as_index=False)
                    ["power_output"].mean())
    wind_chart = px.bar(band_summary, x="wind_band", y="power_output",
                        title="Average power by wind-speed band",
                        labels={"wind_band": "Wind-speed band", "power_output": "Average power (source units)"})

    return (
        f"{len(filtered):,}",
        f"{filtered['asset_id'].nunique():,}",
        f"{filtered['power_output'].mean():,.2f}",
        f"{filtered['wind_speed'].mean():,.2f}",
        f"{filtered['gearbox_temp'].mean():,.2f}",
        trend, asset_chart, status_chart, wind_chart, "",
    )


@app.callback(
    Output("pred-wind-speed", "value"),
    Output("pred-ambient-temp", "value"),
    Output("pred-wind-dir", "value"),
    Output("pred-gearbox-temp", "value"),
    Output("pred-nacelle-temp", "value"),
    Output("pred-status", "value"),
    Output("pred-hour", "value"),
    Output("pred-month", "value"),
    Output("pred-dow", "value"),
    Output("randomized-sample", "data"),
    Input("randomize-btn", "n_clicks"),
    prevent_initial_call=True,
)
def randomize_sample(_n_clicks):
    sample = data.sample(1).iloc[0]
    ts = sample["time_stamp"]
    vals = [
        round(float(sample["wind_speed"]), 2),
        round(float(sample["ambient_temp"]), 1),
        round(float(sample["wind_direction"]), 1),
        round(float(sample["gearbox_temp"]), 1),
        round(float(sample["nacelle_temp"]), 1),
        sample["status_name"],
        int(ts.hour),
        int(ts.month),
        int(ts.dayofweek),
    ]
    actual_label = f"Actual (Turbine {int(sample['asset_id'])}, {ts.strftime('%Y-%m-%d %H:%M')}): {sample['power_output']:,.0f} W"
    return (*vals, {"vals": vals, "actual": float(sample["power_output"]), "label": actual_label})


@app.callback(
    Output("predicted-power-output", "children"),
    Output("prediction-note", "children"),
    Output("actual-sample-note", "children"),
    Input("pred-wind-speed", "value"),
    Input("pred-ambient-temp", "value"),
    Input("pred-wind-dir", "value"),
    Input("pred-gearbox-temp", "value"),
    Input("pred-nacelle-temp", "value"),
    Input("pred-status", "value"),
    Input("pred-hour", "value"),
    Input("pred-month", "value"),
    Input("pred-dow", "value"),
    Input("randomized-sample", "data"),
)
def predict_power(wind_speed, ambient_temp, wind_dir, gearbox_temp, nacelle_temp,
                  status_name, hour, month, day_of_week, rand_data):
    if rf_bundle is None:
        return "Model not found", "Run Random_Forest.ipynb to save models/rf_power_model.joblib.", ""
    inputs = [wind_speed, ambient_temp, wind_dir, gearbox_temp, nacelle_temp, hour, month, day_of_week]
    if any(v is None for v in inputs):
        return "—", "Fill in all input fields to predict.", ""

    row = {col: 0.0 for col in rf_bundle["feature_cols"]}
    row["wind_speed"] = float(wind_speed)
    row["ambient_temp"] = float(ambient_temp)
    row["wind_direction"] = float(wind_dir)
    row["gearbox_temp"] = float(gearbox_temp)
    row["nacelle_temp"] = float(nacelle_temp)
    row["hour"] = int(hour)
    row["month"] = int(month)
    row["day_of_week"] = int(day_of_week)
    row["temp_diff"] = float(gearbox_temp) - float(ambient_temp)
    row["nacelle_temp_diff"] = float(nacelle_temp) - float(ambient_temp)
    row["wind_dir_sin"] = float(np.sin(np.deg2rad(float(wind_dir))))
    row["wind_dir_cos"] = float(np.cos(np.deg2rad(float(wind_dir))))

    status_col = f"status_name_{status_name}"
    if status_col in row:
        row[status_col] = 1

    X_input = pd.DataFrame([row])[rf_bundle["feature_cols"]]
    num_cols = rf_bundle["num_cols"]
    X_input[num_cols] = rf_bundle["scaler"].transform(X_input[num_cols])

    pred = float(rf_bundle["model"].predict(X_input)[0])

    current_vals = [
        round(float(wind_speed), 2), round(float(ambient_temp), 1), round(float(wind_dir), 1),
        round(float(gearbox_temp), 1), round(float(nacelle_temp), 1),
        status_name, int(hour), int(month), int(day_of_week),
    ]
    actual_note = ""
    if rand_data and rand_data.get("vals") == current_vals:
        actual = float(rand_data["actual"])
        diff = abs(pred - actual)
        actual_note = [
            html.Div(rand_data["label"]),
            html.Div(f"Difference: {diff:,.0f} W"),
        ]

    return f"{pred:,.0f} W", f"Status: {status_name} | Temp diff: {row['temp_diff']:.1f}", actual_note


if __name__ == "__main__":
    app.run(debug=False)
