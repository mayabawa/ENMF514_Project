
import streamlit as st
from scipy.optimize import linprog
import pandas as pd


# ---------------------------------------------------------
# WEBSITE LINK BELOW:
# https://enmf514-pipe-optimization.streamlit.app/ 
# OPTIMIZATION MODEL
# ---------------------------------------------------------

def optimize(machine=100, weld=80, heat=50, hydro=30, inspection=40):

    # Negative profit coefficients (linprog minimizes)
    P = [-1000, -800, -600]

    # Processing hours required per pipe
    # Columns: Seamless, LSAW, SSAW
    A = [
        [0.75, 0.50, 0.35],  # Machining
        [0.00, 0.50, 1.00],  # Welding
        [2.00, 1.00, 1.00],  # Heat treatment
        [0.75, 1.00, 1.00],  # Hydrotesting
        [3.00, 2.00, 2.00],  # Inspection

        # Production balance constraints
        [1, -1, 0],          # X1 - X2 <= 5
        [-1, 1, 0],          # X2 - X1 <= 5
        [0, 1, -1],          # X2 - X3 <= 5
        [0, -1, 1],          # X3 - X2 <= 5
        [-1, 0, 1],          # X3 - X1 <= 5
        [1, 0, -1]           # X1 - X3 <= 5
    ]

    # Available weekly hours and balance limits
    b = [
        machine,
        weld,
        heat,
        hydro,
        inspection,
        5, 5, 5, 5, 5, 5
    ]

    # Production quantities cannot be negative
    bounds = [
        (0, None),
        (0, None),
        (0, None)
    ]

    result = linprog(
        c=P,
        A_ub=A,
        b_ub=b,
        bounds=bounds,
        integrality=[1, 1, 1],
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
    "Determine the optimal production quantities of three "
    "pipe types to maximize weekly profit while satisfying "
    "manufacturing capacity and production balance constraints."
)

st.divider()


# ---------------------------------------------------------
# 1. AVAILABLE WEEKLY WORKER HOURS
# ---------------------------------------------------------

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
        value=100.0,
        step=8.0
    )

    weld_hours = st.number_input(
        "Welding (hours/week)",
        min_value=0.0,
        value=80.0,
        step=8.0
    )

    heat_hours = st.number_input(
        "Heat Treatment (hours/week)",
        min_value=0.0,
        value=50.0,
        step=8.0
    )

with col2:

    hydro_hours = st.number_input(
        "Hydrotesting (hours/week)",
        min_value=0.0,
        value=30.0,
        step=8.0
    )

    inspection_hours = st.number_input(
        "Inspection (hours/week)",
        min_value=0.0,
        value=40.0,
        step=8.0
    )


# ---------------------------------------------------------
# 2. PRODUCTION BALANCE CONSTRAINTS
# ---------------------------------------------------------

st.divider()

st.header("2. Production Balance Constraints")

st.info(
    "The model limits the difference between the production "
    "quantities of any two pipe types to a maximum of 5 pipes. "
    "This ensures a balanced production mix."
)


# ---------------------------------------------------------
# 3. RUN OPTIMIZATION
# ---------------------------------------------------------

st.divider()

st.header("3. Run Optimization")

if st.button(
    "Optimize Production",
    type="primary",
    use_container_width=True
):

    with st.spinner("Solving the production optimization model..."):

        result = optimize(
            machine=machine_hours,
            weld=weld_hours,
            heat=heat_hours,
            hydro=hydro_hours,
            inspection=inspection_hours
        )

    if result.success and result.x is not None:

        st.success("Optimization completed successfully.")

        x1, x2, x3 = [int(round(x)) for x in result.x]

        maximum_profit = -result.fun

        # -------------------------------------------------
        # 4. OPTIMIZATION RESULTS
        # -------------------------------------------------

        st.header("4. Optimization Results")

        metric1, metric2, metric3 = st.columns(3)

        metric1.metric(
            "Seamless Pipes",
            f"{x1:,}"
        )

        metric2.metric(
            "Longitudinal Seamed Pipes",
            f"{x2:,}"
        )

        metric3.metric(
            "Spiral Seamed Pipes",
            f"{x3:,}"
        )

        st.metric(
            "Maximum Weekly Profit",
            f"${maximum_profit:,.2f}"
        )

        st.caption(
            "All production quantities are whole numbers. "
            "The difference between any two pipe types "
            "cannot exceed 5 pipes."
        )

        # -------------------------------------------------
        # PRODUCTION BALANCE CHECK
        # -------------------------------------------------

        st.subheader("Production Balance Check")

        balance_df = pd.DataFrame({
            "Pipe Comparison": [
                "Seamless vs. LSAW",
                "LSAW vs. SSAW",
                "Seamless vs. SSAW"
            ],
            "Production Difference": [
                abs(x1 - x2),
                abs(x2 - x3),
                abs(x1 - x3)
            ],
            "Maximum Allowed Difference": [5, 5, 5]
        })

        st.dataframe(
            balance_df,
            use_container_width=True,
            hide_index=True
        )

        # -------------------------------------------------
        # 5. MANUFACTURING CAPACITY UTILIZATION
        # -------------------------------------------------

        st.divider()

        st.header("5. Manufacturing Capacity Utilization")

        processing_times = {
            "Machining": [0.75, 0.50, 0.35],
            "Welding": [0.00, 0.50, 1.00],
            "Heat Treatment": [2.00, 1.00, 1.00],
            "Hydrotesting": [0.75, 1.00, 1.00],
            "Inspection": [3.00, 2.00, 2.00]
        }

        available_hours = {
            "Machining": machine_hours,
            "Welding": weld_hours,
            "Heat Treatment": heat_hours,
            "Hydrotesting": hydro_hours,
            "Inspection": inspection_hours
        }

        production = [x1, x2, x3]

        rows = []

        for operation, times in processing_times.items():

            hours_used = sum(
                times[i] * production[i]
                for i in range(3)
            )

            capacity = available_hours[operation]

            utilization = (
                hours_used / capacity * 100
                if capacity > 0 else 0.0
            )

            unused_hours = max(capacity - hours_used, 0)

            rows.append({
                "Manufacturing Operation": operation,
                "Hours Used": hours_used,
                "Available Hours": capacity,
                "Unused Hours": unused_hours,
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

        # Capacity utilization chart

        st.subheader("Resource Utilization Chart")

        st.bar_chart(
            utilization_df.set_index("Manufacturing Operation")[
                "Capacity Utilization (%)"
            ]
        )

        # -------------------------------------------------
        # 6. SOLVER INFORMATION
        # -------------------------------------------------

        st.divider()

        st.subheader("Solver Information")

        st.write(f"**Solver status:** {result.message}")

        st.write(f"**Objective value:** ${maximum_profit:,.2f}")

        st.write("**Solver method:** HiGHS (SciPy linprog)")

        st.write("**Optimization type:** Integer Linear Programming")

    else:

        st.error(
            "The optimization did not return a successful solution."
        )

        st.write(f"**Solver status:** {result.message}")


# ---------------------------------------------------------
# FOOTER
# ---------------------------------------------------------

st.divider()

st.caption(
    "ENMF 514 | Integrated Manufacturing Systems | "
    "Pipe Manufacturing Optimization"
)
