# Smart Expense Tracker

Day 03 — a personal expense-recording MVP using Streamlit, SQLite and Python.

## Features
- Add, update and delete dated transactions with category and note.
- Date and category filters; aggregate spending by category and month.
- Export filtered transactions to CSV.
- Exact monetary amounts stored as integer cents (two decimal places).
- Parameterized SQL queries, input validation and confirmation for deletion.

## Quick start
```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
python -m unittest discover -s tests -v
```
Python 3.11 recommended. The default database is `outputs/expenses.db`; set `EXPENSE_DB` to override the path. Choose a consistent currency for all entries; this MVP does not convert currencies.

## Privacy and limitations
SQLite data stays on the machine running this app, and database files are gitignored. This is for local, single-user usage and has no authentication, encryption at rest, bank integration or automated budgeting advice. Do not deploy it publicly with sensitive data. Browser operation was not verified in the headless build environment.

Portfolio project for Tegar Reski Pratama.
