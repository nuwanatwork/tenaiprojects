# Tenaiprojects: Finance Calculator Documentation

## Project Overview

The Finance Calculator is a Python desktop/web application for estimating common financial values. It calculates interest, future and present values, loan and annuity payments, mortgage payoff dates, payment counts, and systematic investment plan (SIP) values.

The calculator logic is separated from the user interfaces so that it can be reused by both the Tkinter desktop application and the Streamlit web application.

## Key Features

- Simple interest calculation
- Compound interest calculation
- Future value and present value calculations
- Loan and annuity monthly payment calculations
- Mortgage payoff date calculation with optional extra payments
- Number-of-payments calculation
- SIP future value calculation
- Tkinter desktop interface
- Streamlit web interface
- Calculation history saved by the Tkinter application
- Input validation and zero-rate/insufficient-payment handling
- pytest unit tests covering normal operations and edge cases

## Technical Stack

- **Language:** Python 3.12
- **Desktop GUI:** Tkinter and ttk
- **Web UI:** Streamlit
- **Test framework:** pytest
- **Other standard libraries:** `calendar`, `json`, `math`, `datetime`, `pathlib`
- **Environment:** Conda environment configuration is available in `environment.yml`

The core source is [21_Calculator/finance-calculator.py](21_Calculator/finance-calculator.py). The desktop entry point is in the same file. The Streamlit entry point is [21_Calculator/finance_app.py](21_Calculator/finance_app.py). Tests are stored separately in [21_Calculator/tests/test_finance_calculator.py](21_Calculator/tests/test_finance_calculator.py).

## Setup

### Prerequisites

- Python 3.12 or a compatible Python 3 environment
- Tkinter support for the desktop interface
- Conda is optional, but `environment.yml` is provided

### Option 1: Conda

From the repository root:

```powershell
conda env create -f environment.yml
conda activate ai
python -m pip install pytest
```

The Conda environment may already contain Streamlit. If it is missing, install it with:

```powershell
python -m pip install streamlit
```

### Option 2: Python Virtual Environment

From the repository root:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install streamlit pytest
```

Tkinter is included with many standard Python installations on Windows. If `tkinter` is unavailable, install a Python distribution or operating-system package that includes Tk support.

## Running the Application

### Tkinter Desktop Application

From the repository root:

```powershell
python 21_Calculator/finance-calculator.py
```

Choose a calculation, enter values in the fields, and select **Calculate**.

The desktop application stores successful calculation history in `21_Calculator/calculator_history.json`. The file is created automatically when a successful calculation is recorded.

### Streamlit Web Application

From the repository root:

```powershell
streamlit run 21_Calculator/finance_app.py
```

Streamlit prints a local URL, normally `http://localhost:8501`, which opens in the default browser.

## Build

There is no separate compile or packaging step. This is a Python script-based project and can be run directly.

To perform a syntax check, run:

```powershell
python -m compileall 21_Calculator
```

## Testing

Run the calculator unit test suite from the repository root:

```powershell
python -m pytest 21_Calculator/tests -q
```

Run only the main test file:

```powershell
python -m pytest 21_Calculator/tests/test_finance_calculator.py -q
```

The suite uses pytest and does not import a Tkinter window. It tests the `FinanceCalculator` class directly, including divide-by-zero, invalid mortgage input, insufficient payments, zero interest rates, and month-end mortgage payoff behavior.

## Usage Guide

### Basic Desktop Steps

1. Start the desktop application.
2. Select a calculation from the **Calculation** dropdown.
3. Enter values for every displayed field.
4. Use percentage values for rates. For example, enter `5` for 5%.
5. Enter the mortgage first payment date in `YYYY-MM-DD` format.
6. Select **Calculate**.
7. Read the formatted result or dismiss the validation message and correct invalid input.
8. Select **History** to view successful calculations.
9. Select **Clear** to reset all input fields and the result.

### Calculation Definitions

- **Simple interest:** `principal × annual_rate × time / 100`
- **Compound interest:** Compound growth minus the original principal
- **Future value:** Future value of a present amount
- **Present value:** Present value of a future amount
- **Loan/annuity payment:** Monthly payment over the supplied term
- **Mortgage payoff date:** Scheduled payment date on which the mortgage balance reaches zero
- **Number of payments:** Monthly payment count needed to repay a loan
- **SIP future value:** Future value of repeated monthly contributions

For loan and SIP calculations, time is entered in years and is converted to months. Rates are annual percentage values and are converted to monthly rates where required.

## Core API Example

The calculation class can be used independently of either UI:

```python
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

path = Path("21_Calculator/finance-calculator.py")
spec = spec_from_file_location("finance_calculator", path)
module = module_from_spec(spec)
spec.loader.exec_module(module)

calculator = module.FinanceCalculator()

interest = calculator.calculate_simple_interest(
    principal=1000,
    rate=5,
    time=2,
)
print(interest)
```

## Error Handling

The Tkinter interface shows validation errors in message boxes. It rejects missing values, invalid dates, negative rates, non-positive durations, and non-finite numbers. Calculation methods may raise `ValueError`, `TypeError`, `ZeroDivisionError`, or `OverflowError` for invalid direct API calls.
