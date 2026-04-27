import pandas as pd
import streamlit as st
import altair as alt

from simulator import (
    simulate_no_battery,
    simulate_single_battery,
    simulate_hybrid_battery
)


# ------------------------------------------------------------
# Page setup
# ------------------------------------------------------------

st.set_page_config(
    page_title="Hybrid Battery Dashboard",
    layout="wide"
)

st.title("Hybrid Battery Dashboard")

st.write(
    "This dashboard compares a residential solar system with no battery, "
    "a single battery, and a hybrid battery system using sodium-ion and "
    "second-life lithium batteries."
)


# ------------------------------------------------------------
# Base profiles
# ------------------------------------------------------------

base_hourly_load = [
    0.5, 0.4, 0.3, 0.3, 0.4, 0.6, 0.8, 1.0, 1.2, 1.1, 1.0, 0.9,
    1.1, 1.3, 1.4, 1.5, 1.6, 1.8, 2.0, 2.2, 2.5, 2.3, 2.0, 1.5
]

base_hourly_solar = [
    0.0, 0.0, 0.0, 0.0, 0.0, 0.1, 0.5, 1.2, 2.0, 2.8, 3.2, 3.5,
    3.8, 3.5, 3.0, 2.2, 1.5, 0.8, 0.3, 0.1, 0.0, 0.0, 0.0, 0.0
]

base_hourly_tariff = [
    0.12, 0.12, 0.12, 0.12, 0.12, 0.12,
    0.15, 0.15, 0.15, 0.15, 0.15, 0.15,
    0.20, 0.20, 0.20, 0.20, 0.20, 0.20,
    0.15, 0.15, 0.15, 0.12, 0.12, 0.12
]


# ------------------------------------------------------------
# Chart helper functions
# ------------------------------------------------------------

def make_line_chart(df, x_col, y_cols, y_axis_title, chart_title):
    """
    Creates a line chart with proper axis labels and full legend names.
    """

    long_df = df.melt(
        id_vars=[x_col],
        value_vars=y_cols,
        var_name="Parameter",
        value_name="Value"
    )

    chart = (
        alt.Chart(long_df)
        .mark_line(point=True)
        .encode(
            x=alt.X(
                f"{x_col}:Q",
                title="Hour of Day",
                scale=alt.Scale(domain=[0, 23]),
                axis=alt.Axis(values=list(range(0, 24, 1)))
            ),
            y=alt.Y(
                "Value:Q",
                title=y_axis_title
            ),
            color=alt.Color(
                "Parameter:N",
                title="Legend",
                legend=alt.Legend(
                    orient="bottom",
                    columns=1,
                    labelLimit=1000,
                    symbolLimit=1000,
                    titleLimit=1000
                )
            ),
            tooltip=[
                alt.Tooltip(f"{x_col}:Q", title="Hour"),
                alt.Tooltip("Parameter:N", title="Line"),
                alt.Tooltip("Value:Q", title=y_axis_title, format=".2f")
            ]
        )
        .properties(
            title=chart_title,
            height=430
        )
        .interactive()
    )

    return chart


def make_bar_chart(df, x_col, y_col, y_axis_title, chart_title):
    """
    Creates a bar chart with proper axis labels and readable text.
    """

    chart = (
        alt.Chart(df)
        .mark_bar()
        .encode(
            x=alt.X(
                f"{x_col}:N",
                title="Battery Setup",
                sort=["No Battery", "Single Battery", "Hybrid Battery"]
            ),
            y=alt.Y(
                f"{y_col}:Q",
                title=y_axis_title
            ),
            tooltip=[
                alt.Tooltip(f"{x_col}:N", title="Setup"),
                alt.Tooltip(f"{y_col}:Q", title=y_axis_title, format=".2f")
            ]
        )
        .properties(
            title=chart_title,
            height=430
        )
    )

    return chart


# ------------------------------------------------------------
# Helper functions
# ------------------------------------------------------------

def build_live_profiles(load_scale, peak_hour, peak_boost, solar_scale):
    """
    Builds updated hourly load and solar profiles based on slider values.
    The tariff profile is kept fixed.
    """

    hourly_load = [x * load_scale for x in base_hourly_load]

    for offset, weight in [(-1, 0.5), (0, 1.0), (1, 0.5)]:
        idx = peak_hour + offset
        if 0 <= idx < 24:
            hourly_load[idx] += peak_boost * weight

    hourly_solar = [x * solar_scale for x in base_hourly_solar]
    hourly_tariff = base_hourly_tariff.copy()

    return hourly_load, hourly_solar, hourly_tariff


def run_all_simulations(
    hourly_load,
    hourly_solar,
    hourly_tariff,
    single_battery_capacity,
    single_battery_max_charge,
    single_battery_max_discharge,
    sodium_capacity,
    sodium_max_charge,
    sodium_max_discharge,
    lithium_capacity,
    lithium_max_charge,
    lithium_max_discharge
):
    """
    Runs no-battery, single-battery, and hybrid-battery simulations.
    """

    no_battery_results = simulate_no_battery(
        hourly_load,
        hourly_solar,
        hourly_tariff
    )

    single_battery_results = simulate_single_battery(
        hourly_load,
        hourly_solar,
        hourly_tariff,
        battery_capacity=single_battery_capacity,
        initial_soc=max(0.2 * single_battery_capacity, 2.0),
        min_soc=max(0.2 * single_battery_capacity, 1.0),
        max_soc=single_battery_capacity,
        charge_efficiency=0.95,
        discharge_efficiency=0.95,
        max_charge_per_hour=single_battery_max_charge,
        max_discharge_per_hour=single_battery_max_discharge
    )

    hybrid_results = simulate_hybrid_battery(
        hourly_load,
        hourly_solar,
        hourly_tariff,

        sodium_capacity=sodium_capacity,
        sodium_initial_soc=max(0.25 * sodium_capacity, 2.0),
        sodium_min_soc=max(0.25 * sodium_capacity, 1.0),
        sodium_max_soc=sodium_capacity,
        sodium_charge_efficiency=0.90,
        sodium_discharge_efficiency=0.90,
        sodium_max_charge_per_hour=sodium_max_charge,
        sodium_max_discharge_per_hour=sodium_max_discharge,

        lithium_capacity=lithium_capacity,
        lithium_initial_soc=max(0.25 * lithium_capacity, 1.0),
        lithium_min_soc=max(0.25 * lithium_capacity, 0.5),
        lithium_max_soc=lithium_capacity,
        lithium_charge_efficiency=0.95,
        lithium_discharge_efficiency=0.95,
        lithium_max_charge_per_hour=lithium_max_charge,
        lithium_max_discharge_per_hour=lithium_max_discharge
    )

    return no_battery_results, single_battery_results, hybrid_results


# ------------------------------------------------------------
# Default values
# ------------------------------------------------------------

DEFAULT_LOAD_SCALE = 1.0
DEFAULT_PEAK_HOUR = 20
DEFAULT_PEAK_BOOST = 1.5
DEFAULT_SOLAR_SCALE = 1.0

DEFAULT_SINGLE_CAPACITY = 10.0
DEFAULT_SINGLE_CHARGE = 2.0
DEFAULT_SINGLE_DISCHARGE = 2.0

DEFAULT_SODIUM_CAPACITY = 8.0
DEFAULT_SODIUM_CHARGE = 2.0
DEFAULT_SODIUM_DISCHARGE = 2.0

DEFAULT_LITHIUM_CAPACITY = 4.0
DEFAULT_LITHIUM_CHARGE = 1.5
DEFAULT_LITHIUM_DISCHARGE = 1.5


# ------------------------------------------------------------
# Section 1: Load vs Solar graph
# ------------------------------------------------------------

st.divider()
st.header("1. Load and Solar Profile")

st.write(
    "This graph shows the household demand and solar generation across 24 hours."
)

load_solar_load, load_solar_solar, load_solar_tariff = build_live_profiles(
    st.session_state.get("load_solar_load_scale", DEFAULT_LOAD_SCALE),
    st.session_state.get("load_solar_peak_hour", DEFAULT_PEAK_HOUR),
    st.session_state.get("load_solar_peak_boost", DEFAULT_PEAK_BOOST),
    st.session_state.get("load_solar_solar_scale", DEFAULT_SOLAR_SCALE)
)

load_solar_df = pd.DataFrame({
    "Hour": list(range(24)),
    "Load Demand (kWh)": load_solar_load,
    "Solar Generation (kWh)": load_solar_solar,
    "Tariff ($/kWh)": load_solar_tariff
}).round(2)

load_solar_chart = make_line_chart(
    load_solar_df,
    x_col="Hour",
    y_cols=["Load Demand (kWh)", "Solar Generation (kWh)"],
    y_axis_title="Energy (kWh)",
    chart_title="Hourly Load Demand vs Solar Generation"
)

st.altair_chart(load_solar_chart, use_container_width=True)

st.subheader("Controls for Load and Solar Graph")

c1, c2, c3 = st.columns(3)

with c1:
    st.slider(
        "Overall Load Multiplier",
        0.5,
        2.0,
        DEFAULT_LOAD_SCALE,
        0.1,
        key="load_solar_load_scale"
    )

with c2:
    st.slider(
        "Peak Hour",
        0,
        23,
        DEFAULT_PEAK_HOUR,
        1,
        key="load_solar_peak_hour"
    )

with c3:
    st.slider(
        "Peak Boost (kWh)",
        0.0,
        3.0,
        DEFAULT_PEAK_BOOST,
        0.1,
        key="load_solar_peak_boost"
    )

st.slider(
    "Solar Multiplier",
    0.2,
    2.0,
    DEFAULT_SOLAR_SCALE,
    0.1,
    key="load_solar_solar_scale"
)

st.subheader("Table for Load and Solar Graph")
st.dataframe(load_solar_df, use_container_width=True)


# ------------------------------------------------------------
# Section 2: Hourly grid import graph
# ------------------------------------------------------------

st.divider()
st.header("2. Hourly Grid Import Comparison")

st.write(
    "This graph shows how much electricity is imported from the grid every hour. "
    "The sliders below this graph let you test how demand spikes and battery limits affect grid import."
)

grid_load, grid_solar, grid_tariff = build_live_profiles(
    st.session_state.get("grid_load_scale", DEFAULT_LOAD_SCALE),
    st.session_state.get("grid_peak_hour", DEFAULT_PEAK_HOUR),
    st.session_state.get("grid_peak_boost", DEFAULT_PEAK_BOOST),
    st.session_state.get("grid_solar_scale", DEFAULT_SOLAR_SCALE)
)

grid_no_battery, grid_single, grid_hybrid = run_all_simulations(
    grid_load,
    grid_solar,
    grid_tariff,

    st.session_state.get("grid_single_capacity", DEFAULT_SINGLE_CAPACITY),
    st.session_state.get("grid_single_charge", DEFAULT_SINGLE_CHARGE),
    st.session_state.get("grid_single_discharge", DEFAULT_SINGLE_DISCHARGE),

    st.session_state.get("grid_sodium_capacity", DEFAULT_SODIUM_CAPACITY),
    DEFAULT_SODIUM_CHARGE,
    st.session_state.get("grid_sodium_discharge", DEFAULT_SODIUM_DISCHARGE),

    st.session_state.get("grid_lithium_capacity", DEFAULT_LITHIUM_CAPACITY),
    DEFAULT_LITHIUM_CHARGE,
    st.session_state.get("grid_lithium_discharge", DEFAULT_LITHIUM_DISCHARGE)
)

grid_import_df = pd.DataFrame({
    "Hour": grid_no_battery["hours"],
    "No Battery Grid Import (kWh)": grid_no_battery["grid_import_results"],
    "Single Battery Grid Import (kWh)": grid_single["grid_import_results"],
    "Hybrid Battery Grid Import (kWh)": grid_hybrid["grid_import_results"]
}).round(2)

grid_import_chart = make_line_chart(
    grid_import_df,
    x_col="Hour",
    y_cols=[
        "No Battery Grid Import (kWh)",
        "Single Battery Grid Import (kWh)",
        "Hybrid Battery Grid Import (kWh)"
    ],
    y_axis_title="Grid Import (kWh)",
    chart_title="Hourly Grid Import Comparison"
)

st.altair_chart(grid_import_chart, use_container_width=True)

st.subheader("Controls for Grid Import Graph")

g1, g2, g3 = st.columns(3)

with g1:
    st.slider(
        "Grid Graph: Load Multiplier",
        0.5,
        2.0,
        DEFAULT_LOAD_SCALE,
        0.1,
        key="grid_load_scale"
    )

with g2:
    st.slider(
        "Grid Graph: Peak Hour",
        0,
        23,
        DEFAULT_PEAK_HOUR,
        1,
        key="grid_peak_hour"
    )

with g3:
    st.slider(
        "Grid Graph: Peak Boost (kWh)",
        0.0,
        3.0,
        DEFAULT_PEAK_BOOST,
        0.1,
        key="grid_peak_boost"
    )

g4, g5, g6 = st.columns(3)

with g4:
    st.slider(
        "Grid Graph: Solar Multiplier",
        0.2,
        2.0,
        DEFAULT_SOLAR_SCALE,
        0.1,
        key="grid_solar_scale"
    )

with g5:
    st.slider(
        "Grid Graph: Single Battery Capacity (kWh)",
        4.0,
        20.0,
        DEFAULT_SINGLE_CAPACITY,
        1.0,
        key="grid_single_capacity"
    )

with g6:
    st.slider(
        "Grid Graph: Single Battery Discharge (kWh/hr)",
        0.5,
        5.0,
        DEFAULT_SINGLE_DISCHARGE,
        0.1,
        key="grid_single_discharge"
    )

g7, g8, g9 = st.columns(3)

with g7:
    st.slider(
        "Grid Graph: Sodium Capacity (kWh)",
        4.0,
        20.0,
        DEFAULT_SODIUM_CAPACITY,
        1.0,
        key="grid_sodium_capacity"
    )

with g8:
    st.slider(
        "Grid Graph: Sodium Discharge (kWh/hr)",
        0.5,
        5.0,
        DEFAULT_SODIUM_DISCHARGE,
        0.1,
        key="grid_sodium_discharge"
    )

with g9:
    st.slider(
        "Grid Graph: Lithium Capacity (kWh)",
        2.0,
        12.0,
        DEFAULT_LITHIUM_CAPACITY,
        1.0,
        key="grid_lithium_capacity"
    )

g10, g11 = st.columns(2)

with g10:
    st.slider(
        "Grid Graph: Lithium Discharge (kWh/hr)",
        0.5,
        5.0,
        DEFAULT_LITHIUM_DISCHARGE,
        0.1,
        key="grid_lithium_discharge"
    )

with g11:
    st.slider(
        "Grid Graph: Single Battery Charge (kWh/hr)",
        0.5,
        5.0,
        DEFAULT_SINGLE_CHARGE,
        0.1,
        key="grid_single_charge"
    )

st.subheader("Table for Grid Import Graph")
st.dataframe(grid_import_df, use_container_width=True)


# ------------------------------------------------------------
# Section 3: Battery SOC graph
# ------------------------------------------------------------

st.divider()
st.header("3. Battery State of Charge")

st.write(
    "This graph shows how much energy remains stored in the batteries over time. "
    "The sliders below this graph mainly affect battery capacity, charge rate, and discharge rate."
)

soc_load, soc_solar, soc_tariff = build_live_profiles(
    st.session_state.get("soc_load_scale", DEFAULT_LOAD_SCALE),
    st.session_state.get("soc_peak_hour", DEFAULT_PEAK_HOUR),
    st.session_state.get("soc_peak_boost", DEFAULT_PEAK_BOOST),
    st.session_state.get("soc_solar_scale", DEFAULT_SOLAR_SCALE)
)

soc_no_battery, soc_single, soc_hybrid = run_all_simulations(
    soc_load,
    soc_solar,
    soc_tariff,

    st.session_state.get("soc_single_capacity", DEFAULT_SINGLE_CAPACITY),
    st.session_state.get("soc_single_charge", DEFAULT_SINGLE_CHARGE),
    st.session_state.get("soc_single_discharge", DEFAULT_SINGLE_DISCHARGE),

    st.session_state.get("soc_sodium_capacity", DEFAULT_SODIUM_CAPACITY),
    st.session_state.get("soc_sodium_charge", DEFAULT_SODIUM_CHARGE),
    st.session_state.get("soc_sodium_discharge", DEFAULT_SODIUM_DISCHARGE),

    st.session_state.get("soc_lithium_capacity", DEFAULT_LITHIUM_CAPACITY),
    st.session_state.get("soc_lithium_charge", DEFAULT_LITHIUM_CHARGE),
    st.session_state.get("soc_lithium_discharge", DEFAULT_LITHIUM_DISCHARGE)
)

soc_df = pd.DataFrame({
    "Hour": soc_hybrid["hours"],
    "Single Battery SOC (kWh)": soc_single["battery_soc_results"],
    "Hybrid Sodium-ion Battery SOC (kWh)": soc_hybrid["sodium_soc_results"],
    "Hybrid Second-life Lithium Battery SOC (kWh)": soc_hybrid["lithium_soc_results"]
}).round(2)

soc_chart = make_line_chart(
    soc_df,
    x_col="Hour",
    y_cols=[
        "Single Battery SOC (kWh)",
        "Hybrid Sodium-ion Battery SOC (kWh)",
        "Hybrid Second-life Lithium Battery SOC (kWh)"
    ],
    y_axis_title="Battery State of Charge (kWh)",
    chart_title="Battery State of Charge Over Time"
)

st.altair_chart(soc_chart, use_container_width=True)

st.subheader("Controls for Battery SOC Graph")

s1, s2, s3 = st.columns(3)

with s1:
    st.slider(
        "SOC Graph: Single Battery Capacity (kWh)",
        4.0,
        20.0,
        DEFAULT_SINGLE_CAPACITY,
        1.0,
        key="soc_single_capacity"
    )

with s2:
    st.slider(
        "SOC Graph: Single Battery Charge (kWh/hr)",
        0.5,
        5.0,
        DEFAULT_SINGLE_CHARGE,
        0.1,
        key="soc_single_charge"
    )

with s3:
    st.slider(
        "SOC Graph: Single Battery Discharge (kWh/hr)",
        0.5,
        5.0,
        DEFAULT_SINGLE_DISCHARGE,
        0.1,
        key="soc_single_discharge"
    )

s4, s5, s6 = st.columns(3)

with s4:
    st.slider(
        "SOC Graph: Sodium Capacity (kWh)",
        4.0,
        20.0,
        DEFAULT_SODIUM_CAPACITY,
        1.0,
        key="soc_sodium_capacity"
    )

with s5:
    st.slider(
        "SOC Graph: Sodium Charge (kWh/hr)",
        0.5,
        5.0,
        DEFAULT_SODIUM_CHARGE,
        0.1,
        key="soc_sodium_charge"
    )

with s6:
    st.slider(
        "SOC Graph: Sodium Discharge (kWh/hr)",
        0.5,
        5.0,
        DEFAULT_SODIUM_DISCHARGE,
        0.1,
        key="soc_sodium_discharge"
    )

s7, s8, s9 = st.columns(3)

with s7:
    st.slider(
        "SOC Graph: Lithium Capacity (kWh)",
        2.0,
        12.0,
        DEFAULT_LITHIUM_CAPACITY,
        1.0,
        key="soc_lithium_capacity"
    )

with s8:
    st.slider(
        "SOC Graph: Lithium Charge (kWh/hr)",
        0.5,
        5.0,
        DEFAULT_LITHIUM_CHARGE,
        0.1,
        key="soc_lithium_charge"
    )

with s9:
    st.slider(
        "SOC Graph: Lithium Discharge (kWh/hr)",
        0.5,
        5.0,
        DEFAULT_LITHIUM_DISCHARGE,
        0.1,
        key="soc_lithium_discharge"
    )

s10, s11, s12 = st.columns(3)

with s10:
    st.slider(
        "SOC Graph: Load Multiplier",
        0.5,
        2.0,
        DEFAULT_LOAD_SCALE,
        0.1,
        key="soc_load_scale"
    )

with s11:
    st.slider(
        "SOC Graph: Peak Hour",
        0,
        23,
        DEFAULT_PEAK_HOUR,
        1,
        key="soc_peak_hour"
    )

with s12:
    st.slider(
        "SOC Graph: Peak Boost (kWh)",
        0.0,
        3.0,
        DEFAULT_PEAK_BOOST,
        0.1,
        key="soc_peak_boost"
    )

st.slider(
    "SOC Graph: Solar Multiplier",
    0.2,
    2.0,
    DEFAULT_SOLAR_SCALE,
    0.1,
    key="soc_solar_scale"
)

st.subheader("Table for Battery SOC Graph")
st.dataframe(soc_df, use_container_width=True)


# ------------------------------------------------------------
# Section 4: Combined energy flow graph
# ------------------------------------------------------------

st.divider()
st.header("4. Combined Hourly Energy Flow")

st.write(
    "This graph combines load, solar generation, and grid import. "
    "It is useful for showing how the batteries reduce grid dependence."
)

combined_load, combined_solar, combined_tariff = build_live_profiles(
    st.session_state.get("combined_load_scale", DEFAULT_LOAD_SCALE),
    st.session_state.get("combined_peak_hour", DEFAULT_PEAK_HOUR),
    st.session_state.get("combined_peak_boost", DEFAULT_PEAK_BOOST),
    st.session_state.get("combined_solar_scale", DEFAULT_SOLAR_SCALE)
)

combined_no_battery, combined_single, combined_hybrid = run_all_simulations(
    combined_load,
    combined_solar,
    combined_tariff,

    DEFAULT_SINGLE_CAPACITY,
    DEFAULT_SINGLE_CHARGE,
    st.session_state.get("combined_single_discharge", DEFAULT_SINGLE_DISCHARGE),

    DEFAULT_SODIUM_CAPACITY,
    DEFAULT_SODIUM_CHARGE,
    st.session_state.get("combined_sodium_discharge", DEFAULT_SODIUM_DISCHARGE),

    DEFAULT_LITHIUM_CAPACITY,
    DEFAULT_LITHIUM_CHARGE,
    st.session_state.get("combined_lithium_discharge", DEFAULT_LITHIUM_DISCHARGE)
)

combined_df = pd.DataFrame({
    "Hour": combined_no_battery["hours"],
    "Load Demand (kWh)": combined_load,
    "Solar Generation (kWh)": combined_solar,
    "No Battery Grid Import (kWh)": combined_no_battery["grid_import_results"],
    "Single Battery Grid Import (kWh)": combined_single["grid_import_results"],
    "Hybrid Battery Grid Import (kWh)": combined_hybrid["grid_import_results"]
}).round(2)

combined_chart = make_line_chart(
    combined_df,
    x_col="Hour",
    y_cols=[
        "Load Demand (kWh)",
        "Solar Generation (kWh)",
        "No Battery Grid Import (kWh)",
        "Single Battery Grid Import (kWh)",
        "Hybrid Battery Grid Import (kWh)"
    ],
    y_axis_title="Energy (kWh)",
    chart_title="Combined Hourly Energy Flow"
)

st.altair_chart(combined_chart, use_container_width=True)

st.subheader("Controls for Combined Energy Flow Graph")

co1, co2, co3 = st.columns(3)

with co1:
    st.slider(
        "Combined Graph: Load Multiplier",
        0.5,
        2.0,
        DEFAULT_LOAD_SCALE,
        0.1,
        key="combined_load_scale"
    )

with co2:
    st.slider(
        "Combined Graph: Peak Hour",
        0,
        23,
        DEFAULT_PEAK_HOUR,
        1,
        key="combined_peak_hour"
    )

with co3:
    st.slider(
        "Combined Graph: Peak Boost (kWh)",
        0.0,
        3.0,
        DEFAULT_PEAK_BOOST,
        0.1,
        key="combined_peak_boost"
    )

co4, co5, co6 = st.columns(3)

with co4:
    st.slider(
        "Combined Graph: Solar Multiplier",
        0.2,
        2.0,
        DEFAULT_SOLAR_SCALE,
        0.1,
        key="combined_solar_scale"
    )

with co5:
    st.slider(
        "Combined Graph: Single Battery Discharge",
        0.5,
        5.0,
        DEFAULT_SINGLE_DISCHARGE,
        0.1,
        key="combined_single_discharge"
    )

with co6:
    st.slider(
        "Combined Graph: Sodium Discharge",
        0.5,
        5.0,
        DEFAULT_SODIUM_DISCHARGE,
        0.1,
        key="combined_sodium_discharge"
    )

st.slider(
    "Combined Graph: Lithium Discharge",
    0.5,
    5.0,
    DEFAULT_LITHIUM_DISCHARGE,
    0.1,
    key="combined_lithium_discharge"
)

st.subheader("Table for Combined Energy Flow Graph")
st.dataframe(combined_df, use_container_width=True)


# ------------------------------------------------------------
# Section 5: Final performance comparison graph
# ------------------------------------------------------------

st.divider()
st.header("5. Final Performance Comparison")

st.write(
    "This section compares total cost, grid import, and excess solar for the three setups."
)

final_load, final_solar, final_tariff = build_live_profiles(
    st.session_state.get("final_load_scale", DEFAULT_LOAD_SCALE),
    st.session_state.get("final_peak_hour", DEFAULT_PEAK_HOUR),
    st.session_state.get("final_peak_boost", DEFAULT_PEAK_BOOST),
    st.session_state.get("final_solar_scale", DEFAULT_SOLAR_SCALE)
)

final_no_battery, final_single, final_hybrid = run_all_simulations(
    final_load,
    final_solar,
    final_tariff,

    st.session_state.get("final_single_capacity", DEFAULT_SINGLE_CAPACITY),
    DEFAULT_SINGLE_CHARGE,
    st.session_state.get("final_single_discharge", DEFAULT_SINGLE_DISCHARGE),

    st.session_state.get("final_sodium_capacity", DEFAULT_SODIUM_CAPACITY),
    DEFAULT_SODIUM_CHARGE,
    st.session_state.get("final_sodium_discharge", DEFAULT_SODIUM_DISCHARGE),

    st.session_state.get("final_lithium_capacity", DEFAULT_LITHIUM_CAPACITY),
    DEFAULT_LITHIUM_CHARGE,
    st.session_state.get("final_lithium_discharge", DEFAULT_LITHIUM_DISCHARGE)
)

comparison_df = pd.DataFrame({
    "Setup": ["No Battery", "Single Battery", "Hybrid Battery"],
    "Total Cost ($)": [
        final_no_battery["total_cost"],
        final_single["total_cost"],
        final_hybrid["total_cost"]
    ],
    "Grid Import (kWh)": [
        final_no_battery["total_grid_import"],
        final_single["total_grid_import"],
        final_hybrid["total_grid_import"]
    ],
    "Excess Solar (kWh)": [
        final_no_battery["total_excess_solar"],
        final_single["total_excess_solar"],
        final_hybrid["total_excess_solar"]
    ]
}).round(2)

selected_metric = st.session_state.get("final_selected_metric", "Total Cost ($)")

if selected_metric == "Total Cost ($)":
    y_axis_title = "Total Electricity Cost ($)"
elif selected_metric == "Grid Import (kWh)":
    y_axis_title = "Total Grid Import (kWh)"
else:
    y_axis_title = "Total Excess Solar (kWh)"

final_chart = make_bar_chart(
    comparison_df,
    x_col="Setup",
    y_col=selected_metric,
    y_axis_title=y_axis_title,
    chart_title=f"{selected_metric} Comparison"
)

st.altair_chart(final_chart, use_container_width=True)

st.subheader("Controls for Final Performance Comparison Graph")

f1, f2, f3 = st.columns(3)

with f1:
    st.radio(
        "Metric to Compare",
        ["Total Cost ($)", "Grid Import (kWh)", "Excess Solar (kWh)"],
        key="final_selected_metric"
    )

with f2:
    st.slider(
        "Final Graph: Load Multiplier",
        0.5,
        2.0,
        DEFAULT_LOAD_SCALE,
        0.1,
        key="final_load_scale"
    )

with f3:
    st.slider(
        "Final Graph: Peak Boost (kWh)",
        0.0,
        3.0,
        DEFAULT_PEAK_BOOST,
        0.1,
        key="final_peak_boost"
    )

f4, f5, f6 = st.columns(3)

with f4:
    st.slider(
        "Final Graph: Peak Hour",
        0,
        23,
        DEFAULT_PEAK_HOUR,
        1,
        key="final_peak_hour"
    )

with f5:
    st.slider(
        "Final Graph: Solar Multiplier",
        0.2,
        2.0,
        DEFAULT_SOLAR_SCALE,
        0.1,
        key="final_solar_scale"
    )

with f6:
    st.slider(
        "Final Graph: Single Battery Capacity",
        4.0,
        20.0,
        DEFAULT_SINGLE_CAPACITY,
        1.0,
        key="final_single_capacity"
    )

f7, f8, f9 = st.columns(3)

with f7:
    st.slider(
        "Final Graph: Sodium Capacity",
        4.0,
        20.0,
        DEFAULT_SODIUM_CAPACITY,
        1.0,
        key="final_sodium_capacity"
    )

with f8:
    st.slider(
        "Final Graph: Lithium Capacity",
        2.0,
        12.0,
        DEFAULT_LITHIUM_CAPACITY,
        1.0,
        key="final_lithium_capacity"
    )

with f9:
    st.slider(
        "Final Graph: Single Battery Discharge",
        0.5,
        5.0,
        DEFAULT_SINGLE_DISCHARGE,
        0.1,
        key="final_single_discharge"
    )

f10, f11 = st.columns(2)

with f10:
    st.slider(
        "Final Graph: Sodium Discharge",
        0.5,
        5.0,
        DEFAULT_SODIUM_DISCHARGE,
        0.1,
        key="final_sodium_discharge"
    )

with f11:
    st.slider(
        "Final Graph: Lithium Discharge",
        0.5,
        5.0,
        DEFAULT_LITHIUM_DISCHARGE,
        0.1,
        key="final_lithium_discharge"
    )

st.subheader("Table for Final Performance Comparison Graph")
st.dataframe(comparison_df, use_container_width=True)


# ------------------------------------------------------------
# Summary
# ------------------------------------------------------------

st.divider()
st.header("Presentation Takeaway")

st.write(
    "This layout is designed for live demonstration. Each graph appears first, "
    "the controls that affect that graph are directly below it, and the related table "
    "comes after the controls. The charts now include visible x-axis labels, y-axis labels, "
    "and complete legends so the graphs are easier to explain during presentation."
)