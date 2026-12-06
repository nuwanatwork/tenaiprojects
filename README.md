# tenaiprojects

## Overview

`tenaiprojects` is a collection of small Python projects for exploring practical AI workflows, application interfaces, and software calculations. The repository includes examples for generating code and text, retrieving information through a RAG-style application, and performing common financial calculations.

## Projects

| Project | Description |
| --- | --- |
| [`01_generate_code`](01_generate_code/) | Command-line code-generation client that sends prompts to a local Ollama model. |
| [`02_generate_text`](02_generate_text/) | Interactive text-generation application that connects to an Ollama model and accepts prompt, temperature, and token settings. |
| [`03_RAG`](03_RAG/) | RAG application workspace for document retrieval and generation experiments. |
| [`21_Calculator`](21_Calculator/) | Finance calculator with reusable calculation logic, Tkinter and Streamlit interfaces, calculation history, tests, and user documentation. |

## Finance Calculator

The finance calculator supports simple and compound interest, future and present value, loan and annuity payments, mortgage payoff dates, the number of payments required for a loan, and SIP future value.

Run the desktop version from the repository root:

```powershell
python 21_Calculator/finance-calculator.py
```

Run the Streamlit version:

```powershell
streamlit run 21_Calculator/finance_app.py
```

For formulas, inputs, examples, validation behavior, and API usage, see the [Finance Calculator User Manual](21_Calculator/user-manual.md). Project-wide setup and technical details are available in [DOCUMENTATION.MD](DOCUMENTATION.MD).

## Ollama Examples

The code-generation and text-generation examples call a local Ollama API at `http://localhost:11434`. They use the `deepseek-coder:1.3b` model.

Start Ollama and ensure that the model is available before running:

```powershell
ollama pull deepseek-coder:1.3b
python 01_generate_code/app.py
python 02_generate_text/app_text_gen.py
```

## Environment Setup

The repository provides an optional Conda environment configuration:

```powershell
conda env create -f environment.yml
conda activate ai
```

Install additional packages in an existing Python environment when needed:

```powershell
python -m pip install requests streamlit pytest
```

## Testing

Run the finance calculator test suite:

```powershell
python -m pytest 21_Calculator/tests -q
```

## Repository Structure

```text
tenaiprojects/
├── 01_generate_code/       # Ollama code-generation example
├── 02_generate_text/        # Ollama text-generation example
├── 03_RAG/                  # RAG application workspace
├── 21_Calculator/           # Finance calculator and tests
├── DOCUMENTATION.MD         # Detailed project documentation
├── environment.yml          # Conda environment configuration
└── README.md                # Project overview
```
