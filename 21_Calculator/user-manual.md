# Finance Calculator User Manual

## Overview

The Finance Calculator is a Tkinter desktop application for estimating common interest, investment, loan, annuity, and mortgage values. It also stores successful calculations in a local history file.

The desktop application is implemented in [`finance-calculator.py`](finance-calculator.py).

## Start the Application

From the repository root, run:

```powershell
python 21_Calculator/finance-calculator.py
```

The application window opens with a **Calculation** dropdown and a set of input fields that changes according to the selected calculation.

## Basic Steps

1. Select a calculation from the **Calculation** dropdown.
2. Enter a value in every displayed field.
3. Enter annual rates as percentages. For example, enter `5` for 5 percent.
4. Select **Calculate**.
5. Read the result below the input fields.
6. Select **Clear** to remove all values and return the result area to its initial text.

If input is missing or invalid, the application displays an **Unable to calculate** message. Correct the value and calculate again.

## Available Calculations

### Simple interest

Calculates interest earned on a principal amount over a number of years.

**Formula:**

```text
Simple interest = principal * annual rate * time / 100
```

**Inputs:**

- **Principal:** Starting amount
- **Annual rate (%):** Annual simple-interest rate
- **Time (years):** Investment or loan duration

**Example:** Principal `1000`, rate `5`, time `2` produces `100.00`.

### Compound interest

Calculates the interest earned after compounding a principal amount periodically.

**Formula:**

```text
Compound interest = principal * (1 + annual rate / (100 * compounds per year)) ^ (compounds per year * time) - principal
```

**Inputs:**

- **Principal:** Starting amount
- **Annual rate (%):** Annual compound-interest rate
- **Time (years):** Investment duration
- **Compounds per year:** Number of compounding periods in each year

**Example:** Principal `1000`, rate `5`, time `2`, and `12` compounds per year produces approximately `104.94`.

### Future value

Calculates the value of a present amount after earning a fixed annual rate.

**Formula:**

```text
Future value = present value * (1 + annual rate / 100) ^ time
```

**Inputs:**

- **Present value:** Starting amount
- **Annual rate (%):** Annual growth rate
- **Time (years):** Number of years

**Example:** Present value `1000`, rate `5`, time `2` produces `1102.50`.

### Present value

Calculates the amount that should be invested now to reach a future amount.

**Formula:**

```text
Present value = future value / (1 + annual rate / 100) ^ time
```

**Inputs:**

- **Future value:** Target amount
- **Annual rate (%):** Annual discount or growth rate
- **Time (years):** Number of years

**Example:** Future value `1102.5`, rate `5`, time `2` produces approximately `1000.00`.

### Loan payment

Calculates the fixed monthly payment needed to repay a loan.

**Inputs:**

- **Loan amount:** Principal to repay
- **Annual rate (%):** Annual loan interest rate
- **Term (years):** Repayment period

The term is converted from years to months. If the annual rate is `0`, the monthly payment is the loan amount divided by the number of months.

**Example:** Loan amount `100000`, rate `6`, term `30` produces approximately `599.55` per month.

### Annuity payment

Calculates the fixed monthly payment for an annuity with a given present value.

**Inputs:**

- **Present value:** Total value used to fund or pay the annuity
- **Annual rate (%):** Annual interest rate
- **Term (years):** Payment period

The term is converted from years to months. If the annual rate is `0`, the monthly payment is the present value divided by the number of months.

**Example:** Present value `100000`, rate `6`, term `30` produces approximately `599.55` per month.

### Mortgage payoff date

Calculates the date on which a mortgage balance is fully repaid using fixed monthly payments.

**Inputs:**

- **Mortgage balance:** Current unpaid balance
- **Annual rate (%):** Annual mortgage interest rate
- **Monthly payment:** Payment made each month
- **First payment date:** Date of the first scheduled payment in `YYYY-MM-DD` format

**Example:** A balance of `1200`, annual rate `0`, monthly payment `400`, and first payment date `2024-01-31` produces `2024-03-31`.

The application keeps the original day of the month when advancing dates. If a month is shorter than that day, the result uses the final day of the month, such as `2024-03-31` after a January 31 start.

The graphical interface does not provide extra-payments fields. Extra payments are available only through the `FinanceCalculator.calculate_mortgage_payoff_date()` Python method.

### Number of payments

Calculates how many monthly payments are required to repay a loan.

**Inputs:**

- **Loan amount:** Principal to repay
- **Annual rate (%):** Annual loan interest rate
- **Monthly payment:** Fixed payment made each month

The result is rounded up to the next whole payment. The monthly payment must be more than the first month's interest. A zero-interest loan may be repaid by dividing the balance by the monthly payment and rounding up.

**Example:** Loan amount `100000`, rate `6`, monthly payment `1000` produces `139` monthly payments.

### SIP future value

Calculates the future value of fixed monthly investments in a Systematic Investment Plan.

The calculation assumes that contributions are made at the beginning of each month.

**Formula:**

```text
Future value = monthly investment * (((1 + monthly rate) ^ number of months - 1) / monthly rate) * (1 + monthly rate)
```

**Inputs:**

- **Monthly investment:** Amount contributed each month
- **Annual return (%):** Expected annual return
- **Time (years):** Investment duration

**Example:** Monthly investment `500`, annual return `12`, time `10` produces approximately `116169.54`.

## Calculation History

After a successful calculation, the desktop application adds a record to [`calculator_history.json`](calculator_history.json).

Select **History** to open a table containing:

- Calculation time
- Calculation type
- Inputs
- Result

New records appear first. The history window is read-only. The JSON history file is loaded when the application starts and is updated after successful calculations.

The application does not delete or clear the history.

## Input Rules

The desktop interface applies these rules:

- Every field is required.
- Amount fields cannot be negative.
- Annual rates cannot be negative.
- Time and compounds-per-year must be greater than zero.
- Monthly payment must be greater than zero.
- Numeric values must be finite.
- The mortgage date must use `YYYY-MM-DD` format.
- `n` for compound interest must be entered as a whole number.

Additional method-level rules include:

- Compound interest rejects zero compounding periods.
- A mortgage cannot have a negative balance or a non-positive payment.
- A mortgage payment must be greater than the monthly interest.
- Number-of-payments rejects a payment that does not cover first-month interest.
- A negative principal is rejected for mortgage payoff calculations.

## Using the Calculator in Python

`FinanceCalculator` can be called independently of the desktop interface:

```python
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

path = Path("21_Calculator/finance-calculator.py")
spec = spec_from_file_location("finance_calculator", path)
module = module_from_spec(spec)
spec.loader.exec_module(module)

calculator = module.FinanceCalculator()

simple_interest = calculator.calculate_simple_interest(
    principal=1000,
    rate=5,
    time=2,
)
print(simple_interest)
```

Example mortgage call:

```python
from datetime import date

payoff_date = calculator.calculate_mortgage_payoff_date(
    principal=1200,
    rate=0,
    monthly_payment=400,
    first_payment_date=date(2024, 1, 31),
)
print(payoff_date)
```

Extra payments can be supplied by payment number:

```python
payoff_date = calculator.calculate_mortgage_payoff_date(
    principal=1000,
    rate=0,
    monthly_payment=400,
    first_payment_date=date(2024, 1, 31),
    extra_payments={1: 100},
)
```

In this example, an extra `100` is paid with the first installment.

## Troubleshooting

**Tkinter window does not open**

Confirm that the Python installation includes Tk/Tcl support, then run:

```powershell
python 21_Calculator/finance-calculator.py
```

**An error message appears after Calculate**

Check that all fields contain valid values and that the annual rate, term, and payment meet the rules above.

**Mortgage payoff calculation does not finish**

A payment must exceed the interest charged on the current mortgage balance. Increase the monthly payment or reduce the balance/rate.

**History is not displayed**

The history file is located at `21_Calculator/calculator_history.json`. Only successful calculations are recorded. If the file is unreadable or contains invalid records, the application reports an error when loading history.

## Results and Accuracy

Currency and generic values are formatted to two decimal places in the desktop interface. Calculations use Python floating-point arithmetic, so the display may be rounded while the underlying result contains additional decimal precision.

The application is an estimation tool. It does not include taxes, fees, inflation, changing rates, escrow, or other real-world financial terms unless they are represented by the entered values.
