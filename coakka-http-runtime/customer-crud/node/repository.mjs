function memoryRepository() {
  const customers = new Map();
  return {
    list: () =>
      [...customers.values()].sort((left, right) =>
        left.id.localeCompare(right.id),
      ),
    find: (id) => customers.get(id),
    insert: (customer) => customers.set(customer.id, customer),
    update(id, name) {
      if (!customers.has(id)) return false;
      customers.set(id, { id, name });
      return true;
    },
    remove: (id) => customers.delete(id),
    close: () => customers.clear(),
  };
}

export async function openRepository(path) {
  if (path === undefined) return memoryRepository();

  const database = process.versions.bun
    ? new (await import("bun:sqlite")).Database(path, { create: true })
    : new (await import("node:sqlite")).DatabaseSync(path);
  try {
    database.exec(
      "CREATE TABLE IF NOT EXISTS customers (id TEXT PRIMARY KEY NOT NULL, name TEXT NOT NULL)",
    );
    const list = database.prepare("SELECT id, name FROM customers ORDER BY id");
    const find = database.prepare(
      "SELECT id, name FROM customers WHERE id = ?",
    );
    const insert = database.prepare(
      "INSERT INTO customers (id, name) VALUES (?, ?)",
    );
    const update = database.prepare(
      "UPDATE customers SET name = ? WHERE id = ?",
    );
    const remove = database.prepare("DELETE FROM customers WHERE id = ?");

    return {
      list: () => list.all(),
      find: (id) => find.get(id),
      insert: ({ id, name }) => insert.run(id, name),
      update: (id, name) => update.run(name, id).changes === 1,
      remove: (id) => remove.run(id).changes === 1,
      close: () => database.close(),
    };
  } catch (error) {
    database.close();
    throw error;
  }
}
