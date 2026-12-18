# Pipe Manufacturing Optimization

# Website link:
# https://enmf514-pipe-optimization.streamlit.app/ 

## Requirements
- Python 3.9 or newer
- VS Code (recommended)
- Python extension for VS Code

## Setup

Open this folder in VS Code and open the integrated terminal.

Create and activate a virtual environment (recommended):

### Windows
```bash
py -m venv .venv
.venv\Scripts\activate
```

Install the required packages:

```bash
python -m pip install -r requirements.txt
```

## Run the application

```bash
streamlit run app.py
```

Streamlit will provide a local browser address for the application.

## Model notes
- The current model uses SciPy `linprog` with the HiGHS solver.
- The objective maximizes profit by minimizing the negative profit coefficients.
- The current bounds fix spiral seamed pipe production at zero: `(0, 0)`.
- The current model is continuous, so it may return fractional pipe quantities.
- Confirm whether the zero upper bound for spiral seamed pipes is intentional.
- Confirm the processing-time coefficients and profit coefficients against the group's source data before submitting.
