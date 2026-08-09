import re
import sqlite3
from pathlib import Path
from typing import Dict, List, Optional

DATABASE_PATH = str(Path(__file__).with_name("transactions.db"))


def _get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = _get_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS transactions (
            transid INTEGER PRIMARY KEY,
            amount REAL NOT NULL,
            "from" TEXT NOT NULL,
            "to" TEXT NOT NULL
        )
        """
    )
    cursor = conn.execute("SELECT COUNT(*) FROM transactions")
    count = cursor.fetchone()[0]
    if count == 0:
        sample_rows = [
            (1001, 150.75, "Alice", "Bob"),
            (1002, 89.99, "Alice", "Carol"),
            (1003, 320.0, "Bob", "Dana"),
            (1004, 45.5, "Eve", "Alice"),
        ]
        conn.executemany(
            'INSERT INTO transactions (transid, amount, "from", "to") VALUES (?, ?, ?, ?)',
            sample_rows,
        )
    conn.commit()
    conn.close()


def fetch_all_transactions() -> List[Dict[str, object]]:
    init_db()
    conn = _get_connection()
    rows = conn.execute("SELECT transid, amount, \"from\", \"to\" FROM transactions ORDER BY transid").fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_transaction_details(query: str) -> Optional[Dict[str, object]]:
    init_db()
    normalized = (query or "").strip().lower()
    conn = _get_connection()
    try:
        transid = int(normalized)
    except ValueError:
        transid = None

    if transid is not None:
        row = conn.execute(
            'SELECT transid, amount, "from", "to" FROM transactions WHERE transid = ?',
            (transid,),
        ).fetchone()
        conn.close()
        return dict(row) if row is not None else None

    search_term = f"%{normalized}%"
    row = conn.execute(
        'SELECT transid, amount, "from", "to" FROM transactions WHERE lower("from") LIKE ? OR lower("to") LIKE ? OR lower(CAST(amount AS TEXT)) LIKE ?',
        (search_term, search_term, search_term),
    ).fetchone()
    conn.close()
    return dict(row) if row is not None else None


def search_transactions(query: str) -> List[Dict[str, object]]:
    init_db()
    normalized = (query or "").strip().lower()
    if not normalized:
        return fetch_all_transactions()

    conn = _get_connection()

    transid_match = re.search(r"\b(\d+)\b", query)
    if transid_match:
        transid = int(transid_match.group(1))
        rows = conn.execute(
            'SELECT transid, amount, "from", "to" FROM transactions WHERE transid = ? ORDER BY transid',
            (transid,),
        ).fetchall()
        conn.close()
        return [dict(row) for row in rows]

    rows = conn.execute(
        'SELECT transid, amount, "from", "to" FROM transactions WHERE lower("from") LIKE ? OR lower("to") LIKE ? OR CAST(transid AS TEXT) LIKE ? OR lower(CAST(amount AS TEXT)) LIKE ? ORDER BY transid',
        (f"%{normalized}%", f"%{normalized}%", f"%{normalized}%", f"%{normalized}%"),
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def format_transaction_response(query: str) -> str:
    transactions = search_transactions(query)
    if not transactions:
        return "I couldn’t find any matching transactions in the database."

    if len(transactions) == 1:
        tx = transactions[0]
        return (
            f"Transaction {tx['transid']} details: amount ${tx['amount']:.2f}, "
            f"from {tx['from']} to {tx['to']}"
        )

    parts = [
        f"Transaction {tx['transid']}: ${tx['amount']:.2f} from {tx['from']} to {tx['to']}"
        for tx in transactions
    ]
    return "\n".join(parts)


init_db()
