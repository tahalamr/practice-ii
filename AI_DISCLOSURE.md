# AI disclosure

I used ChatGPT to explain the Practice II brief and break it into steps I could follow. It guided me through extending my Practice I Budget Manager with pandas while keeping the style and methods we used in class.

ChatGPT helped draft the CSV analysis in `analysis.py`, the commands in `cli.py`, the CSV export in `storage.py`, and the amount validation change in `validation.py`. It also helped with the sample data, automated tests, README and design notes. I supplied the Practice I project as the starting point, asked for methods that matched the course, and ran the program and tested the results myself.

## Checks I ran

| Input | Expected result | Actual result | Correction |
|---|---|---|---|
| The valid sample CSV with the November 2026 and food filters | Two EUR food expenses with IDs T013 and T015, totalling €120 | The program returned T013 and T015 and showed €120 in expenses | None needed |
| The invalid sample CSV | Five records rejected and one valid EUR transport expense of €4 | The program reported two duplicate-ID rows, an invalid date, an infinite amount and an amount that rounded to zero. The report included only the €4 expense. | None needed |

## How I understand the analysis

- **Monthly grouping.** The program takes the year and month from each valid transaction date and groups by that value and currency. It totals income and expenses for each group, then subtracts expenses from income to get the balance.
- **Category percentages.** The program divides each category's spending by all spending in the same currency within the selected data. It multiplies by 100 to get the percentage. When a currency has no expenses, the terminal shows N/A.
- **Invalid rows.** The program reports failed checks and leaves those rows out of the analysis. It excludes all rows with a repeated ID because the file gives no reliable way to choose the correct record. The original CSV stays intact.
