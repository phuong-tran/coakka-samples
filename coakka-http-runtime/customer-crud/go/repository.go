package main

import (
	"database/sql"
	"errors"

	_ "github.com/mattn/go-sqlite3"
)

type customer struct {
	ID   string `json:"id"`
	Name string `json:"name"`
}

// A single connection keeps the in-memory database consistent across handlers.
// Pass a file path to make the same transactions survive a restart.
type repository struct{ db *sql.DB }

func openRepository(path string) (*repository, error) {
	if path == "" {
		path = ":memory:"
	}
	db, err := sql.Open("sqlite3", path)
	if err != nil {
		return nil, err
	}
	db.SetMaxOpenConns(1)
	_, err = db.Exec("CREATE TABLE IF NOT EXISTS customers (id TEXT PRIMARY KEY NOT NULL, name TEXT NOT NULL)")
	if err != nil {
		return nil, errors.Join(err, db.Close())
	}
	return &repository{db: db}, nil
}

func (store *repository) list() ([]customer, error) {
	rows, err := store.db.Query("SELECT id, name FROM customers ORDER BY id")
	if err != nil {
		return nil, err
	}
	defer rows.Close()
	customers := []customer{}
	for rows.Next() {
		var item customer
		if err := rows.Scan(&item.ID, &item.Name); err != nil {
			return nil, err
		}
		customers = append(customers, item)
	}
	return customers, rows.Err()
}

func (store *repository) find(id string) (customer, error) {
	item := customer{ID: id}
	err := store.db.QueryRow("SELECT name FROM customers WHERE id = ?", id).Scan(&item.Name)
	return item, err
}

func (store *repository) insert(item customer) error {
	_, err := store.db.Exec("INSERT INTO customers (id, name) VALUES (?, ?)", item.ID, item.Name)
	return err
}

func (store *repository) update(item customer) error {
	return requireCustomer(store.db.Exec("UPDATE customers SET name = ? WHERE id = ?", item.Name, item.ID))
}

func (store *repository) remove(id string) error {
	return requireCustomer(store.db.Exec("DELETE FROM customers WHERE id = ?", id))
}

func requireCustomer(result sql.Result, err error) error {
	if err != nil {
		return err
	}
	n, err := result.RowsAffected()
	if err == nil && n == 0 {
		return sql.ErrNoRows
	}
	return err
}
