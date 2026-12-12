"""Customer storage owned by the application."""

import sqlite3
from threading import Lock
from typing import NamedTuple


class Customer(NamedTuple):
    id: str
    name: str


class MemoryRepository:
    def __init__(self):
        self.customers = {}
        self.lock = Lock()

    def list(self):
        with self.lock:
            return sorted(self.customers.values())

    def find(self, customer_id):
        with self.lock:
            return self.customers.get(customer_id)

    def insert(self, customer):
        with self.lock:
            self.customers[customer.id] = customer

    def update(self, customer_id, name):
        with self.lock:
            if customer_id not in self.customers:
                return False
            self.customers[customer_id] = Customer(customer_id, name)
            return True

    def remove(self, customer_id):
        with self.lock:
            return self.customers.pop(customer_id, None) is not None

    def close(self):
        self.customers.clear()


class SqliteRepository:
    def __init__(self, path):
        self.lock = Lock()
        # Handler calls may arrive on different host threads. One lock owns
        # the connection and the complete transaction for each operation.
        self.database = sqlite3.connect(path, check_same_thread=False)
        try:
            with self.database:
                self.database.execute(
                    "CREATE TABLE IF NOT EXISTS customers "
                    "(id TEXT PRIMARY KEY NOT NULL, name TEXT NOT NULL)"
                )
        except BaseException:
            self.database.close()
            raise

    def list(self):
        with self.lock:
            rows = self.database.execute(
                "SELECT id, name FROM customers ORDER BY id"
            ).fetchall()
            return [Customer(*row) for row in rows]

    def find(self, customer_id):
        with self.lock:
            row = self.database.execute(
                "SELECT id, name FROM customers WHERE id = ?", (customer_id,)
            ).fetchone()
            return Customer(*row) if row else None

    def insert(self, customer):
        with self.lock, self.database:
            self.database.execute(
                "INSERT INTO customers (id, name) VALUES (?, ?)", customer
            )

    def update(self, customer_id, name):
        with self.lock, self.database:
            return (
                self.database.execute(
                    "UPDATE customers SET name = ? WHERE id = ?", (name, customer_id)
                ).rowcount
                == 1
            )

    def remove(self, customer_id):
        with self.lock, self.database:
            return (
                self.database.execute(
                    "DELETE FROM customers WHERE id = ?", (customer_id,)
                ).rowcount
                == 1
            )

    def close(self):
        self.database.close()
