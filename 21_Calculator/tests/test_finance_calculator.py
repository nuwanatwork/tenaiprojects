import importlib.util
from datetime import date
from pathlib import Path

import pytest


MODULE_PATH = Path(__file__).resolve().parents[1] / "finance-calculator.py"
SPEC = importlib.util.spec_from_file_location("finance_calculator", MODULE_PATH)
finance_calculator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(finance_calculator)

FinanceCalculator = finance_calculator.FinanceCalculator


@pytest.fixture
def calculator():
    return FinanceCalculator()


def test_simple_interest_common_and_zero_inputs(calculator):
    assert calculator.calculate_simple_interest(1000, 5, 2) == pytest.approx(100)
    assert calculator.calculate_simple_interest(0, 5, 2) == 0
    assert calculator.calculate_simple_interest(1000, 0, 2) == 0


def test_compound_interest_common_input(calculator):
    result = calculator.calculate_compound_interest(1000, 5, 2, 12)

    assert result == pytest.approx(1104.9413355581852 - 1000)


def test_compound_interest_rejects_zero_compounding_periods(calculator):
    with pytest.raises(ZeroDivisionError):
        calculator.calculate_compound_interest(1000, 5, 2, 0)


def test_future_value_common_and_zero_time(calculator):
    assert calculator.calculate_future_value(1000, 5, 2) == pytest.approx(1102.5)
    assert calculator.calculate_future_value(1000, 5, 0) == pytest.approx(1000)


def test_present_value_common_input(calculator):
    assert calculator.calculate_present_value(1102.5, 5, 2) == pytest.approx(1000)


def test_present_value_rejects_negative_100_percent_rate(calculator):
    with pytest.raises(ZeroDivisionError):
        calculator.calculate_present_value(1000, -100, 2)


def test_loan_payment_with_and_without_interest(calculator):
    assert calculator.calculate_loan_payment(100000, 6, 30) == pytest.approx(599.5505251527569)
    assert calculator.calculate_loan_payment(12000, 0, 1) == pytest.approx(1000)


def test_loan_payment_rejects_zero_term(calculator):
    with pytest.raises(ZeroDivisionError):
        calculator.calculate_loan_payment(12000, 0, 0)


def test_annuity_payment_with_and_without_interest(calculator):
    assert calculator.calculate_annuity_payment(100000, 6, 30) == pytest.approx(599.5505251527569)
    assert calculator.calculate_annuity_payment(12000, 0, 1) == pytest.approx(1000)


def test_annuity_payment_rejects_zero_term(calculator):
    with pytest.raises(ZeroDivisionError):
        calculator.calculate_annuity_payment(12000, 0, 0)


def test_mortgage_payoff_date_without_extra_payments(calculator):
    result = calculator.calculate_mortgage_payoff_date(
        1200, 0, 400, date(2024, 1, 31)
    )

    assert result == date(2024, 3, 31)


def test_mortgage_payoff_date_with_extra_payments(calculator):
    result = calculator.calculate_mortgage_payoff_date(
        1000,
        0,
        400,
        date(2024, 1, 31),
        extra_payments={1: 100},
    )

    assert result == date(2024, 3, 31)


def test_mortgage_payoff_date_for_paid_off_mortgage(calculator):
    assert calculator.calculate_mortgage_payoff_date(
        0, 6, 100, date(2024, 1, 31)
    ) == date(2024, 1, 31)


@pytest.mark.parametrize(
    ("principal", "payment"),
    [
        (-1, 100),
        (1000, 0),
        (1000, -100),
    ],
)
def test_mortgage_payoff_rejects_invalid_principal_or_payment(
    calculator, principal, payment
):
    with pytest.raises(ValueError):
        calculator.calculate_mortgage_payoff_date(
            principal, 6, payment, date(2024, 1, 31)
        )


def test_mortgage_payoff_requires_date_instance(calculator):
    with pytest.raises(TypeError):
        calculator.calculate_mortgage_payoff_date(
            1000, 6, 100, "2024-01-31"
        )


def test_mortgage_payoff_rejects_payment_that_cannot_cover_interest(calculator):
    with pytest.raises(ValueError, match="insufficient"):
        calculator.calculate_mortgage_payoff_date(
            1000, 12, 10, date(2024, 1, 31)
        )


def test_number_of_payments_with_and_without_interest(calculator):
    assert calculator.calculate_number_of_payments(1000, 0, 100) == 10
    assert calculator.calculate_number_of_payments(100000, 6, 1000) == 139


def test_number_of_payments_rejects_payment_at_or_below_interest(calculator):
    with pytest.raises(ValueError, match="too low"):
        calculator.calculate_number_of_payments(1000, 12, 10)


def test_number_of_payments_handles_zero_principal(calculator):
    assert calculator.calculate_number_of_payments(0, 6, 100) == 0


def test_sip_future_value_with_and_without_interest(calculator):
    assert calculator.calculate_sip_future_value(500, 12, 10) == pytest.approx(
        116169.53817597026
    )
    assert calculator.calculate_sip_future_value(500, 0, 10) == 60000
