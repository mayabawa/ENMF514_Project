import streamlit as st
from scipy.optimize import linprog
import pandas as pd


# ---------------------------------------------------------
# OPTIMIZATION MODEL
# ---------------------------------------------------------

def optimize(machine=120, weld=80, heat=160, hydro=40):
    """
    Maximize weekly pipe production profit subject to
    machining, welding, heat-treatment, and hydrotesting
    capacity constraints.

    Note: linprog minimizes, so the profit coefficients
    are negated.
    """

    # Negative profit coefficients (dollars per pipe)
    P = [-1140, -2000, -2200]

    # Processing hours required per pipe:
    # Rows: machining, welding, heat treatment, hydrotesting
    # Columns: seamless, longitudinal seamed, spiral seamed
    A = [
        [0.33, 0.75, 0.5],
        [0.00, 0.40, 0.5],
        [2.50, 2.00, 2.6],
        [0.75, 1.00, 1.0]
    ]

    # Available weekly capacity (hours)
    b = [machine, weld, heat, hydro]

    # Bounds for each pipe type
    # Current model fixes spiral seamed production at zero.
    bounds = [(0, None), (0, None), (0, None)]

    result = linprog(
        c=P,
        A_ub=A,
        b_ub=b,
        bounds=bounds,
        method="highs"
    )

    return result


# ---------------------------------------------------------
# STREAMLIT USER INTERFACE
# ---------------------------------------------------------

st.set_page_config(
    page_title="Pipe Manufacturing Optimization",
    page_icon="🏭",
    layout="wide"
)

st.title("Pipe Manufacturing Optimization")
st.write(
    "Determine the production quantities of three pipe types "
    "that maximize weekly profit within the available "
    "manufacturing worker-hour capacities."
)

st.divider()

st.header("1. Available Weekly Worker Hours")
st.caption(
    "Enter the total available worker-hours for each "
    "manufacturing operation per week."
)

col1, col2 = st.columns(2)

with col1:
    machine_hours = st.number_input(
        "Machining (hours/week)",
        min_value=0.0,
        value=120.0,
        step=8.0
    )

    weld_hours = st.number_input(
        "Welding (hours/week)",
        min_value=0.0,
        value=80.0,
        step=8.0
    )

with col2:
    heat_hours = st.number_input(
        "Heat Treatment (hours/week)",
        min_value=0.0,
        value=160.0,
        step=8.0
    )

    hydro_hours = st.number_input(
        "Hydrotesting (hours/week)",
        min_value=0.0,
        value=40.0,
        step=8.0
    )

st.divider()

st.header("2. Run Optimization")

if st.button("Optimize Production", type="primary", use_container_width=True):

    with st.spinner("Solving the production optimization model..."):

        result = optimize(
            machine=machine_hours,
            weld=weld_hours,
            heat=heat_hours,
            hydro=hydro_hours
        )

    if result.success and result.x is not None:

        st.success("Optimization completed successfully.")

        x1, x2, x3 = result.x
        maximum_profit = -result.fun

        st.header("3. Optimization Results")

        metric1, metric2, metric3 = st.columns(3)

        metric1.metric(
            "Seamless Pipes",
            f"{x1:.2f}"
        )

        metric2.metric(
            "Longitudinal Seamed Pipes",
            f"{x2:.2f}"
        )

        metric3.metric(
            "Spiral Seamed Pipes",
            f"{x3:.2f}"
        )

        st.metric(
            "Maximum Weekly Profit",
            f"${maximum_profit:,.2f}"
        )

        st.caption(
            "Production quantities may be fractional because "
            "the current model uses continuous linear programming."
        )

        st.divider()
        st.header("4. Manufacturing Capacity Utilization")

        # Recalculate the hours used by the optimized solution
        processing_times = {
            "Machining": [0.33, 0.75, 0.50],
            "Welding": [0.00, 0.40, 0.50],
            "Heat Treatment": [2.50, 2.00, 2.60],
            "Hydrotesting": [0.75, 1.00, 1.00]
        }

        available_hours = {
            "Machining": machine_hours,
            "Welding": weld_hours,
            "Heat Treatment": heat_hours,
            "Hydrotesting": hydro_hours
        }

        production = [x1, x2, x3]

        rows = []
        for operation, times in processing_times.items():
            hours_used = sum(
                times[i] * production[i] for i in range(3)
            )
            capacity = available_hours[operation]
            utilization = (
                hours_used / capacity * 100
                if capacity > 0 else 0.0
            )

            rows.append({
                "Manufacturing Operation": operation,
                "Hours Used": hours_used,
                "Available Hours": capacity,
                "Unused Hours": max(capacity - hours_used, 0),
                "Capacity Utilization (%)": utilization
            })

        utilization_df = pd.DataFrame(rows)

        st.dataframe(
            utilization_df.style.format({
                "Hours Used": "{:.2f}",
                "Available Hours": "{:.2f}",
                "Unused Hours": "{:.2f}",
                "Capacity Utilization (%)": "{:.1f}%"
            }),
            use_container_width=True,
            hide_index=True
        )

        st.bar_chart(
            utilization_df.set_index("Manufacturing Operation")[
                "Capacity Utilization (%)"
            ]
        )

        st.divider()
        st.subheader("Solver Information")
        st.write(f"**Solver status:** {result.message}")
        st.write(f"**Objective value:** ${maximum_profit:,.2f}")
        st.write(f"**Solver method:** HiGHS (SciPy linprog)")

    else:
        st.error("The optimization did not return a successful solution.")
        st.write(f"**Solver status:** {result.message}")

st.divider()
st.caption(
    "ENMF 514 | Integrated Manufacturing Systems | "
    "Pipe Manufacturing Optimization"
)
