import importlib.util
import streamlit as st
from datetime import date
from pathlib import Path

_calc_path = Path(__file__).with_name("Finance-calculator.py")
spec = importlib.util.spec_from_file_location("finance_calculator", str(_calc_path))
finance_calculator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(finance_calculator)
FinanceCalculator = finance_calculator.FinanceCalculator

st.set_page_config(page_title="Finance Calculator", page_icon=":money_with_wings:", layout="centered")

st.title("Finance Calculator")
st.write("Pick a calculation and enter its values.")

calc = FinanceCalculator()

OPERATIONS = [
    "Simple interest",
    "Compound interest",
    "Future value",
    "Present value",
    "Loan payment",
    "Annuity payment",
    "Number of payments",
    "SIP future value",
    "Mortgage payoff date",
]

operation = st.selectbox("Calculation", OPERATIONS)

result = None
result_label = "Result"

if operation == "Simple interest":
    principal = st.number_input("Principal", min_value=0.0, value=1000.0, step=100.0)
    rate = st.number_input("Annual rate (%)", min_value=0.0, value=5.0, step=0.1)
    time = st.number_input("Time (years)", min_value=0.0, value=1.0, step=1.0)
    if st.button("Calculate"):
        result = calc.calculate_simple_interest(principal, rate, time)
        result_label = "Simple interest"

elif operation == "Compound interest":
    principal = st.number_input("Principal", min_value=0.0, value=1000.0, step=100.0)
    rate = st.number_input("Annual rate (%)", min_value=0.0, value=5.0, step=0.1)
    time = st.number_input("Time (years)", min_value=0.0, value=1.0, step=1.0)
    n = st.number_input("Compounds per year", min_value=1, value=12, step=1)
    if st.button("Calculate"):
        result = calc.calculate_compound_interest(principal, rate, time, int(n))
        result_label = "Compound interest"

elif operation == "Future value":
    present_value = st.number_input("Present value", min_value=0.0, value=1000.0, step=100.0)
    rate = st.number_input("Annual rate (%)", min_value=0.0, value=5.0, step=0.1)
    time = st.number_input("Time (years)", min_value=0.0, value=1.0, step=1.0)
    if st.button("Calculate"):
        result = calc.calculate_future_value(present_value, rate, time)
        result_label = "Future value"

elif operation == "Present value":
    future_value = st.number_input("Future value", min_value=0.0, value=1000.0, step=100.0)
    rate = st.number_input("Annual rate (%)", min_value=0.0, value=5.0, step=0.1)
    time = st.number_input("Time (years)", min_value=0.0, value=1.0, step=1.0)
    if st.button("Calculate"):
        result = calc.calculate_present_value(future_value, rate, time)
        result_label = "Present value"

elif operation == "Loan payment":
    principal = st.number_input("Loan amount", min_value=0.0, value=100000.0, step=1000.0)
    rate = st.number_input("Annual rate (%)", min_value=0.0, value=7.5, step=0.1)
    time = st.number_input("Term (years)", min_value=0.0, value=15.0, step=1.0)
    if st.button("Calculate"):
        result = calc.calculate_loan_payment(principal, rate, time)
        result_label = "Monthly payment"

elif operation == "Annuity payment":
    present_value = st.number_input("Present value", min_value=0.0, value=100000.0, step=1000.0)
    rate = st.number_input("Annual rate (%)", min_value=0.0, value=7.5, step=0.1)
    time = st.number_input("Term (years)", min_value=0.0, value=15.0, step=1.0)
    if st.button("Calculate"):
        result = calc.calculate_annuity_payment(present_value, rate, time)
        result_label = "Annuity payment"

elif operation == "Number of payments":
    principal = st.number_input("Loan amount", min_value=0.0, value=100000.0, step=1000.0)
    rate = st.number_input("Annual rate (%)", min_value=0.0, value=7.5, step=0.1)
    monthly_payment = st.number_input("Monthly payment", min_value=0.0, value=1000.0, step=100.0)
    if st.button("Calculate"):
        result = calc.calculate_number_of_payments(principal, rate, monthly_payment)
        result_label = "Number of monthly payments"

elif operation == "SIP future value":
    monthly_investment = st.number_input("Monthly investment", min_value=0.0, value=5000.0, step=100.0)
    rate = st.number_input("Annual return (%)", min_value=0.0, value=12.0, step=0.1)
    time = st.number_input("Time (years)", min_value=0.0, value=10.0, step=1.0)
    if st.button("Calculate"):
        result = calc.calculate_sip_future_value(monthly_investment, rate, time)
        result_label = "SIP future value"

elif operation == "Mortgage payoff date":
    principal = st.number_input("Mortgage balance", min_value=0.0, value=300000.0, step=1000.0)
    rate = st.number_input("Annual rate (%)", min_value=0.0, value=6.5, step=0.1)
    monthly_payment = st.number_input("Monthly payment", min_value=0.0, value=2000.0, step=100.0)
    first_payment_date = st.date_input("First payment date", value=date.today())
    if st.button("Calculate"):
        result = calc.calculate_mortgage_payoff_date(
            principal, rate, monthly_payment, first_payment_date
        )
        result_label = "Payoff date"

if result is not None:
    if isinstance(result, date):
        st.success(f"{result_label}: {result.isoformat()}")
    elif operation in ("Loan payment", "Annuity payment", "SIP future value"):
        st.success(f"{result_label}: {result:,.2f}")
    else:
        st.success(f"{result_label}: {result:,.2f}")
