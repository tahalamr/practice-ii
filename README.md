# Personal Budget Manager | Practice II

This release adds pandas reports to the Practice I command-line budget manager. The original commands still use JSON for saving transactions. The analysis commands read CSV files and leave the source file untouched.

## Setup

Use Python 3.9 or later. Open a terminal in the project folder.

```bash
python3 -m pip install -r requirements.txt
python3 run.py --help
```

## Analyse, filter and export

```bash
python3 run.py analyse data/practice_ii_transactions.csv
python3 run.py analyse data/practice_ii_transactions.csv --month 2026-11 --category food
python3 run.py analyse data/practice_ii_transactions.csv --export-dir reports
python3 run.py analyse data/practice_ii_invalid.csv
```

The first command prints an overview, monthly totals and a ranked expense report. The second shows matching transactions and recalculates the reports for that selection. The third creates `monthly_summary.csv` and `category_ranking.csv`. Use a fresh output directory to export again. The checked-in examples are in `examples/`.

To analyse transactions already saved by Practice I, export them to a new CSV first. Put `--file` before the command when using a custom JSON path.

```bash
python3 run.py export-csv my_transactions.csv
python3 run.py analyse my_transactions.csv
```

## Transaction rules

The six columns are `id`, `date`, `kind`, `category`, `amount` and `currency`. IDs must be nonempty and unique after trimming spaces. Dates must be real dates in YYYY-MM-DD format. Kind is income or expense. The allowed categories are food, rent, transport, salary, leisure and other. The allowed currencies are EUR, USD, GBP and MAD.

The program follows Practice I's documented format choices for whitespace, case and two-decimal amounts. Amounts must be numeric, finite, positive and still positive after rounding. Every occurrence of a repeated ID is excluded from analysis and reported. Record numbers count data records from 1, after the header. Structurally malformed CSVs can be rejected as a file.

## How the reports work

Each date supplies a year-month value, so October 2026 and October 2027 form different groups. Monthly totals group by currency and year-month. Balance equals income minus expenses.

A category's percentage equals its expenses divided by all expenses of the same currency in the selected data, multiplied by 100. The terminal prints N/A for a currency with zero expenses. Its expense ranking has no rows because there were no expense categories to rank. Percentages are rounded to two decimals.

## Sample findings

- Rent was EUR 1,000, or 73.80% of the EUR 1,355 in total EUR expenses.
- The USD balance was USD 165 across the two months, from USD 250 income and USD 85 expenses.

The data represents fictional transactions over two months. It cannot establish a long-term spending pattern. Currency totals are separate because the program does not perform exchange-rate conversions.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

The tests cover summaries, combined filters, zero expenses, invalid rows, missing or empty files and report read-back. The original Practice I tests cover JSON storage and existing commands.

## Submission commit

Practice II code and test baseline: `972458da765635db98a97554151820676108815e`.
