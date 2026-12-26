import os
from datetime import date
from pathlib import Path
from decimal import Decimal
import pandas as pd
import streamlit as st
from src.storage import ExpenseStore, CATEGORIES, summarize

st.set_page_config(page_title="Smart Expense Tracker", layout="wide")
st.title("Smart Expense Tracker")
st.caption("Record and explore expenses stored locally in SQLite.")
db = Path(os.environ.get("EXPENSE_DB", "outputs/expenses.db"))
db.parent.mkdir(parents=True, exist_ok=True)
store = ExpenseStore(db)
with st.form("new", clear_on_submit=True):
    st.subheader("Record expense")
    a,b,c=st.columns(3)
    day=a.date_input("Date",value=date.today())
    category=b.selectbox("Category",CATEGORIES)
    amount=c.text_input("Amount",placeholder="15000.00")
    note=st.text_input("Note (optional)",max_chars=240)
    if st.form_submit_button("Save expense"):
        try: store.add(day,category,amount,note); st.success("Expense saved.")
        except ValueError as exc: st.error(str(exc))
all_rows=store.list()
if not all_rows:
    st.info("No expenses yet — add one above.")
    st.stop()
with st.sidebar:
    st.header("Filters")
    low=st.date_input("From",value=date.fromisoformat(min(r["day"] for r in all_rows)))
    high=st.date_input("To",value=date.fromisoformat(max(r["day"] for r in all_rows)))
    cat=st.selectbox("Category filter",["All",*CATEGORIES])
try: rows=store.list(low,high,None if cat=="All" else cat)
except ValueError as exc: st.error(str(exc)); st.stop()
summary=summarize(rows)
a,b=st.columns(2)
a.metric("Total expenses",f'{Decimal(summary["total_cents"])/100:,.2f}')
b.metric("Transactions",len(rows))
if not rows: st.info("No expenses match the selection."); st.stop()
left,right=st.columns(2)
for colname, values, title in [(left,summary["by_category"],"By category"),(right,summary["by_month"],"By month")]:
    with colname:
        st.subheader(title)
        st.bar_chart(pd.Series({k:v/100 for k,v in values.items()},name="Amount"))
table=pd.DataFrame(rows)
table["amount"]=table.pop("amount_cents").map(lambda c: format(Decimal(int(c))/100, ".2f"))
st.dataframe(table,use_container_width=True,hide_index=True)
# Prevent spreadsheet formula execution from untrusted user notes in CSV.
safe=table.copy()
safe["note"]=safe["note"].map(lambda s:"'"+s if s.lstrip().startswith(("=","+","-","@")) else s)
st.download_button("Export filtered CSV",safe.to_csv(index=False).encode(),"expenses.csv","text/csv")
st.subheader("Edit or delete an expense")
selected_id=st.selectbox("Transaction ID",[r["id"] for r in rows])
existing=next(r for r in rows if r["id"]==selected_id)
with st.form(f"edit-{selected_id}"):
    d=st.date_input("Edit date",date.fromisoformat(existing["day"]))
    cat2=st.selectbox("Edit category",CATEGORIES,index=CATEGORIES.index(existing["category"]))
    val=st.text_input("Edit amount",format(Decimal(existing["amount_cents"])/100,".2f"))
    memo=st.text_input("Edit note",existing["note"],max_chars=240)
    if st.form_submit_button("Save changes"):
        try: store.update(selected_id,d,cat2,val,memo); st.rerun()
        except ValueError as exc: st.error(str(exc))
if st.checkbox("Confirm deletion of this transaction") and st.button("Delete transaction",type="secondary"):
    store.delete(selected_id); st.rerun()
