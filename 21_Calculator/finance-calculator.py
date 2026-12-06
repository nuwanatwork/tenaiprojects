import calendar
import json
import math
import tkinter as tk
from datetime import date, datetime
from pathlib import Path
from tkinter import messagebox, ttk


HISTORY_FILE = Path(__file__).with_name("calculator_history.json")


class FinanceCalculator:
    def __init__(self):
        pass

    def calculate_simple_interest(self, principal, rate, time):
        """
        Calculate simple interest.

        :param principal: The principal amount
        :param rate: The annual interest rate (in percentage)
        :param time: The time in years
        :return: Simple interest
        """
        return (principal * rate * time) / 100

    def calculate_compound_interest(self, principal, rate, time, n):
        """
        Calculate compound interest.

        :param principal: The principal amount
        :param rate: The annual interest rate (in percentage)
        :param time: The time in years
        :param n: Number of times interest is compounded per year
        :return: Compound interest
        """
        amount = principal * (1 + (rate / (100 * n))) ** (n * time)
        return amount - principal
    
    def calculate_future_value(self, present_value, rate, time):
        """
        Calculate future value.

        :param present_value: The present value amount
        :param rate: The annual interest rate (in percentage)
        :param time: The time in years
        :return: Future value
        """
        return present_value * (1 + rate / 100) ** time
    
    def calculate_present_value(self, future_value, rate, time):
        """
        Calculate present value.

        :param future_value: The future value amount
        :param rate: The annual interest rate (in percentage)
        :param time: The time in years
        :return: Present value
        """
        return future_value / (1 + rate / 100) ** time
    
    def calculate_loan_payment(self, principal, rate, time):
        """
        Calculate monthly loan payment.

        :param principal: The loan amount
        :param rate: The annual interest rate (in percentage)
        :param time: The time in years
        :return: Monthly loan payment
        """
        monthly_rate = rate / (12 * 100)
        number_of_payments = time * 12
        if monthly_rate == 0:
            return principal / number_of_payments
        else:
            return (principal * monthly_rate) / (1 - (1 + monthly_rate) ** -number_of_payments)
    
    def calculate_annuity_payment(self, present_value, rate, time):
        """
        Calculate annuity payment.

        :param present_value: The present value of the annuity
        :param rate: The annual interest rate (in percentage)
        :param time: The time in years
        :return: Annuity payment
        """
        monthly_rate = rate / (12 * 100)
        number_of_payments = time * 12
        if monthly_rate == 0:
            return present_value / number_of_payments
        else:
            return (present_value * monthly_rate) / (1 - (1 + monthly_rate) ** -number_of_payments)
    
    def calculate_mortgage_payoff_date(
            self, principal, rate, monthly_payment, first_payment_date, extra_payments=None
        ):
            """Return the payoff date for a mortgage with occasional extra payments.
    
            ``rate`` is the annual rate as a percentage. ``extra_payments`` maps
            1-based payment numbers to extra amounts paid with that installment.
            ``first_payment_date`` is a :class:`datetime.date` for the first
            scheduled payment.
            """
            if principal < 0 or monthly_payment <= 0:
                raise ValueError("Principal must be non-negative and payment must be positive")
            if not isinstance(first_payment_date, date):
                raise TypeError("first_payment_date must be a datetime.date")
    
            extra_payments = extra_payments or {}
            monthly_rate = rate / (12 * 100)
            balance = principal
            payment_number = 0
            payment_date = first_payment_date
            original_day = first_payment_date.day

            if balance == 0:
                return payment_date
    
            while balance > 0:
                payment_number += 1
                interest = balance * monthly_rate
                amount_paid = monthly_payment + extra_payments.get(payment_number, 0)
                if amount_paid <= interest:
                    raise ValueError("Payments are insufficient to pay off the mortgage")
                balance -= amount_paid - interest
                if balance <= 0:
                    return payment_date
    
                month_index = payment_date.month  # Keep the original day when advancing months.
                year = payment_date.year + (month_index // 12)
                month = (month_index % 12) + 1
                day = min(original_day, calendar.monthrange(year, month)[1])
                payment_date = date(year, month, day)
        
    ## Function to calculate the number of payments required to pay off a loan
    def calculate_number_of_payments(self, principal, rate, monthly_payment):
        """
        Calculate the number of payments required to pay off a loan.

        :param principal: The loan amount
        :param rate: The annual interest rate (in percentage)
        :param monthly_payment: The monthly payment amount
        :return: Number of payments required to pay off the loan
        """
        monthly_rate = rate / (12 * 100)
        if monthly_payment <= principal * monthly_rate:
            raise ValueError("Monthly payment is too low to cover the interest.")
        if monthly_rate == 0:
            return math.ceil(principal / monthly_payment)
        
        number_of_payments = math.log(monthly_payment / (monthly_payment - principal * monthly_rate)) / math.log(1 + monthly_rate)
        return math.ceil(number_of_payments)

    def calculate_sip_future_value(self, monthly_investment, rate, time):
        """
        Calculate the future value of a Systematic Investment Plan (SIP).

        :param monthly_investment: Amount invested each month
        :param rate: Expected annual return rate (in percentage)
        :param time: Investment duration in years
        :return: Future value of the SIP investment
        """
        monthly_rate = rate / (12 * 100)
        number_of_payments = time * 12
        if monthly_rate == 0:
            return monthly_investment * number_of_payments
        future_value = monthly_investment * (((1 + monthly_rate) ** number_of_payments - 1) / monthly_rate) * (1 + monthly_rate)
        return future_value


OPERATIONS = {
    "Simple interest": (
        "calculate_simple_interest",
        (("principal", "Principal", "amount"), ("rate", "Annual rate (%)", "number"), ("time", "Time (years)", "number")),
    ),
    "Compound interest": (
        "calculate_compound_interest",
        (("principal", "Principal", "amount"), ("rate", "Annual rate (%)", "number"), ("time", "Time (years)", "number"), ("n", "Compounds per year", "integer")),
    ),
    "Future value": (
        "calculate_future_value",
        (("present_value", "Present value", "amount"), ("rate", "Annual rate (%)", "number"), ("time", "Time (years)", "number")),
    ),
    "Present value": (
        "calculate_present_value",
        (("future_value", "Future value", "amount"), ("rate", "Annual rate (%)", "number"), ("time", "Time (years)", "number")),
    ),
    "Loan payment": (
        "calculate_loan_payment",
        (("principal", "Loan amount", "amount"), ("rate", "Annual rate (%)", "number"), ("time", "Term (years)", "number")),
    ),
    "Annuity payment": (
        "calculate_annuity_payment",
        (("present_value", "Present value", "amount"), ("rate", "Annual rate (%)", "number"), ("time", "Term (years)", "number")),
    ),
    "Mortgage payoff date": (
        "calculate_mortgage_payoff_date",
        (("principal", "Mortgage balance", "amount"), ("rate", "Annual rate (%)", "number"), ("monthly_payment", "Monthly payment", "amount"), ("first_payment_date", "First payment date (YYYY-MM-DD)", "date")),
    ),
    "Number of payments": (
        "calculate_number_of_payments",
        (("principal", "Loan amount", "amount"), ("rate", "Annual rate (%)", "number"), ("monthly_payment", "Monthly payment", "amount")),
    ),
    "SIP future value": (
        "calculate_sip_future_value",
        (("monthly_investment", "Monthly investment", "amount"), ("rate", "Annual return (%)", "number"), ("time", "Time (years)", "number")),
    ),
}


class FinanceCalculatorApp:
    def __init__(self, root):
        self.root = root
        self.calculator = FinanceCalculator()
        self.entries = {}
        self.history = self.load_history()

        root.title("Finance Calculator")
        root.minsize(420, 360)
        root.columnconfigure(0, weight=1)

        container = ttk.Frame(root, padding=24)
        container.grid(row=0, column=0, sticky="nsew")
        container.columnconfigure(1, weight=1)

        ttk.Label(container, text="Finance Calculator", font=("Segoe UI", 18, "bold")).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 4)
        )
        ttk.Label(container, text="Choose a calculation and enter its values.").grid(
            row=1, column=0, columnspan=2, sticky="w", pady=(0, 18)
        )

        ttk.Label(container, text="Calculation").grid(row=2, column=0, sticky="w", padx=(0, 12), pady=6)
        self.operation = tk.StringVar(value=next(iter(OPERATIONS)))
        operation_picker = ttk.Combobox(
            container,
            textvariable=self.operation,
            values=tuple(OPERATIONS),
            state="readonly",
        )
        operation_picker.grid(row=2, column=1, sticky="ew", pady=6)
        operation_picker.bind("<<ComboboxSelected>>", self.render_fields)

        self.fields_frame = ttk.Frame(container)
        self.fields_frame.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(8, 12))
        self.fields_frame.columnconfigure(1, weight=1)

        self.result = tk.StringVar(value="Enter values to see the result.")
        self.result_label = ttk.Label(
            container, textvariable=self.result, font=("Segoe UI", 12, "bold"), wraplength=380
        )
        self.result_label.grid(row=4, column=0, columnspan=2, sticky="w", pady=(8, 16))

        buttons = ttk.Frame(container)
        buttons.grid(row=5, column=0, columnspan=2, sticky="e")
        ttk.Button(buttons, text="Clear", command=self.clear).grid(row=0, column=0, padx=(0, 8))
        ttk.Button(buttons, text="Calculate", command=self.calculate).grid(row=0, column=1)
        ttk.Button(buttons, text="History", command=self.show_history).grid(
            row=0, column=2, padx=(8, 0)
        )

        self.render_fields()

    def load_history(self):
        try:
            with HISTORY_FILE.open("r", encoding="utf-8") as history_file:
                history = json.load(history_file)
        except FileNotFoundError:
            return []
        except (OSError, ValueError) as error:
            messagebox.showerror("Unable to load history", str(error), parent=self.root)
            return []

        if not isinstance(history, list) or any(
            not isinstance(record, dict)
            or not all(isinstance(record.get(key), str) for key in ("timestamp", "operation", "result"))
            or not isinstance(record.get("inputs"), dict)
            or not all(
                isinstance(key, str) and isinstance(value, str)
                for key, value in record["inputs"].items()
            )
            for record in history
        ):
            messagebox.showerror(
                "Unable to load history",
                "The history file contains invalid data.",
                parent=self.root,
            )
            return []

        return history

    def record_history(self, values):
        record = {
            "timestamp": datetime.now().astimezone().isoformat(timespec="seconds"),
            "operation": self.operation.get(),
            "inputs": {key: str(value) for key, value in values.items()},
            "result": self.result.get(),
        }
        self.history.insert(0, record)

        try:
            with HISTORY_FILE.open("w", encoding="utf-8") as history_file:
                json.dump(self.history, history_file, indent=2)
        except OSError as error:
            messagebox.showerror("Unable to save history", str(error), parent=self.root)

    def show_history(self):
        window = tk.Toplevel(self.root)
        window.title("Calculation History")
        window.geometry("900x320")
        window.columnconfigure(0, weight=1)
        window.rowconfigure(0, weight=1)

        columns = ("timestamp", "operation", "inputs", "result")
        tree = ttk.Treeview(window, columns=columns, show="headings")
        tree.heading("timestamp", text="Time")
        tree.heading("operation", text="Calculation")
        tree.heading("inputs", text="Inputs")
        tree.heading("result", text="Result")
        tree.column("timestamp", width=160, stretch=False)
        tree.column("operation", width=150, stretch=False)
        tree.column("inputs", width=300)
        tree.column("result", width=180, stretch=False)
        tree.grid(row=0, column=0, sticky="nsew", padx=(10, 0), pady=10)

        scrollbar = ttk.Scrollbar(window, orient="vertical", command=tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns", padx=(0, 10), pady=10)
        tree.configure(yscrollcommand=scrollbar.set)

        for record in self.history:
            inputs = ", ".join(
                "{}={}".format(key, value) for key, value in record["inputs"].items()
            )
            tree.insert(
                "",
                "end",
                values=(
                    record["timestamp"],
                    record["operation"],
                    inputs,
                    record["result"],
                ),
            )

    def render_fields(self, _event=None):
        for child in self.fields_frame.winfo_children():
            child.destroy()
        self.entries.clear()

        selected_operation = _event.widget.get() if _event is not None else self.operation.get()
        _, fields = OPERATIONS[selected_operation]
        for row, (key, label, kind) in enumerate(fields):
            ttk.Label(self.fields_frame, text=label).grid(
                row=row, column=0, sticky="w", padx=(0, 12), pady=6
            )
            entry = ttk.Entry(self.fields_frame, width=20 if kind == "date" else 16)
            entry.grid(row=row, column=1, sticky="ew", pady=6)
            self.entries[key] = entry

    def calculate(self):
        method_name, fields = OPERATIONS[self.operation.get()]
        values = {}
        try:
            for key, label, kind in fields:
                raw_value = self.entries[key].get().strip()
                if not raw_value:
                    raise ValueError("{} is required.".format(label))

                if kind == "date":
                    values[key] = date.fromisoformat(raw_value)
                elif kind == "integer":
                    values[key] = int(raw_value)
                else:
                    value = float(raw_value)
                    if not math.isfinite(value):
                        raise ValueError("{} must be a finite number.".format(label))
                    values[key] = value

                value = values[key]
                if key == "rate" and value < 0:
                    raise ValueError("{} cannot be negative.".format(label))
                if key in ("time", "n") and value <= 0:
                    raise ValueError("{} must be greater than zero.".format(label))
                if key in ("principal", "present_value", "future_value", "monthly_payment") and value < 0:
                    raise ValueError("{} cannot be negative.".format(label))
                if key == "monthly_payment" and value == 0:
                    raise ValueError("{} must be greater than zero.".format(label))

            result = getattr(self.calculator, method_name)(**values)
        except (ValueError, TypeError, OverflowError, ZeroDivisionError) as error:
            messagebox.showerror("Unable to calculate", str(error), parent=self.root)
            return

        if isinstance(result, date):
            self.result.set("Payoff date: {}".format(result.isoformat()))
        elif method_name == "calculate_number_of_payments":
            self.result.set("Number of monthly payments: {}".format(result))
        elif method_name in ("calculate_loan_payment", "calculate_annuity_payment"):
            self.result.set("Monthly payment: {:.2f}".format(result))
        else:
            self.result.set("Result: {:.2f}".format(result))

        self.record_history(values)

    def clear(self):
        for entry in self.entries.values():
            entry.delete(0, tk.END)
        self.result.set("Enter values to see the result.")



def main():
    root = tk.Tk()
    FinanceCalculatorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()