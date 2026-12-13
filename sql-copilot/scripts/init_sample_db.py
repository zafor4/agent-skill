#!/usr/bin/env python3
"""Create samples/demo.db with synthetic bookstore data."""
from __future__ import annotations

import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "samples" / "demo.db"


def main() -> int:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    if DB_PATH.exists():
        DB_PATH.unlink()
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.executescript(
        """
        CREATE TABLE authors (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            country TEXT
        );
        CREATE TABLE books (
            id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            author_id INTEGER NOT NULL,
            price REAL NOT NULL,
            stock INTEGER NOT NULL,
            FOREIGN KEY (author_id) REFERENCES authors(id)
        );
        CREATE TABLE orders (
            id INTEGER PRIMARY KEY,
            book_id INTEGER NOT NULL,
            qty INTEGER NOT NULL,
            order_date TEXT NOT NULL,
            FOREIGN KEY (book_id) REFERENCES books(id)
        );
        INSERT INTO authors (id, name, country) VALUES
            (1, 'Ada Lovelace', 'UK'),
            (2, 'Rabindranath Tagore', 'India'),
            (3, 'Humayun Ahmed', 'Bangladesh');
        INSERT INTO books (id, title, author_id, price, stock) VALUES
            (1, 'Analytical Engine Notes', 1, 12.50, 40),
            (2, 'Gitanjali', 2, 8.00, 25),
            (3, 'Misir Ali Omnibus', 3, 15.00, 10),
            (4, 'Devi', 3, 9.50, 0);
        INSERT INTO orders (id, book_id, qty, order_date) VALUES
            (1, 1, 2, '2025-03-01'),
            (2, 2, 5, '2025-03-05'),
            (3, 3, 1, '2025-03-10'),
            (4, 1, 1, '2025-03-12'),
            (5, 4, 3, '2025-03-15');
        """
    )
    conn.commit()
    conn.close()
    print(f"Created {DB_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())