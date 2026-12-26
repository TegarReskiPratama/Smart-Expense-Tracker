"""Local SQLite repository; integer cents avoid binary floating-point money errors."""
from contextlib import contextmanager
from datetime import date
from decimal import Decimal, InvalidOperation
import sqlite3

CATEGORIES = ("Food","Transport","Housing","Health","Education","Entertainment","Shopping","Other")
MAX_CENTS = 100_000_000_000_000

def to_cents(amount):
    try:
        raw = Decimal(str(amount))
        if not raw.is_finite() or raw <= 0 or raw > Decimal(MAX_CENTS)/100 or raw != raw.quantize(Decimal("0.01")):
            raise ValueError("Amount must be positive and have at most two decimals.")
        return int(raw*100)
    except (InvalidOperation,TypeError):
        raise ValueError("Invalid amount") from None

def validate(day, category, amount, note=""):
    try: day=date.fromisoformat(str(day)).isoformat()
    except ValueError: raise ValueError("Date must be YYYY-MM-DD.") from None
    if category not in CATEGORIES: raise ValueError("Unknown category.")
    note = str(note).strip()
    if len(note)>240: raise ValueError("Note must not exceed 240 characters.")
    return day,category,to_cents(amount),note

class ExpenseStore:
    def __init__(self,path):
        self.path=str(path)
        with self.connection() as con:
            con.execute("""CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY, day TEXT NOT NULL, category TEXT NOT NULL,
                amount_cents INTEGER NOT NULL CHECK(amount_cents>0), note TEXT NOT NULL DEFAULT '')""")
            con.execute("CREATE INDEX IF NOT EXISTS expense_day ON expenses(day)")
    @contextmanager
    def connection(self):
        con = sqlite3.connect(self.path)
        con.row_factory = sqlite3.Row
        try:
            with con: yield con
        finally: con.close()
    def add(self,day,category,amount,note=""):
        with self.connection() as con:
            cur=con.execute("INSERT INTO expenses(day,category,amount_cents,note) VALUES(?,?,?,?)",validate(day,category,amount,note))
            return cur.lastrowid
    def update(self,expense_id,day,category,amount,note=""):
        with self.connection() as con:
            cur=con.execute("UPDATE expenses SET day=?,category=?,amount_cents=?,note=? WHERE id=?",(*validate(day,category,amount,note),expense_id))
            return cur.rowcount == 1
    def delete(self,expense_id):
        with self.connection() as con:
            return con.execute("DELETE FROM expenses WHERE id=?",(expense_id,)).rowcount==1
    def list(self,start=None,end=None,category=None):
        clauses,args=[],[]
        if start: clauses.append("day>=?"); args.append(date.fromisoformat(str(start)).isoformat())
        if end: clauses.append("day<=?"); args.append(date.fromisoformat(str(end)).isoformat())
        if start and end and str(start)>str(end): raise ValueError("Start date must precede end date.")
        if category: clauses.append("category=?"); args.append(category)
        sql="SELECT * FROM expenses" + (" WHERE "+" AND ".join(clauses) if clauses else "") + " ORDER BY day DESC,id DESC"
        with self.connection() as con: return [dict(row) for row in con.execute(sql,args)]

def summarize(rows):
    category,month={},{}
    total=0
    for row in rows:
        value=row["amount_cents"]; total+=value
        category[row["category"]]=category.get(row["category"],0)+value
        key=row["day"][:7]; month[key]=month.get(key,0)+value
    return {"total_cents":total,"by_category":category,"by_month":dict(sorted(month.items()))}
