import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.TreeMap;

interface CustomerRepository extends AutoCloseable {
    record Customer(String id, String name) {}

    List<Customer> list() throws SQLException;

    Optional<Customer> find(String id) throws SQLException;

    void insert(Customer customer) throws SQLException;

    boolean update(Customer customer) throws SQLException;

    boolean remove(String id) throws SQLException;

    @Override
    void close() throws SQLException;

    static CustomerRepository open(String database) throws SQLException {
        return database == null ? new MemoryCustomers() : new SqliteCustomers(database);
    }
}

final class MemoryCustomers implements CustomerRepository {
    private final TreeMap<String, Customer> records = new TreeMap<>();

    @Override
    public synchronized List<Customer> list() {
        // A handler serializes the snapshot after releasing the lock.
        return List.copyOf(records.values());
    }

    @Override
    public synchronized Optional<Customer> find(String id) {
        return Optional.ofNullable(records.get(id));
    }

    @Override
    public synchronized void insert(Customer customer) {
        records.put(customer.id(), customer);
    }

    @Override
    public synchronized boolean update(Customer customer) {
        return records.replace(customer.id(), customer) != null;
    }

    @Override
    public synchronized boolean remove(String id) {
        return records.remove(id) != null;
    }

    @Override
    public synchronized void close() {
        records.clear();
    }
}

// Each handler uses the same JDBC connection. Hold the lock through the
// entire statement and result set, returning only application-owned values.
final class SqliteCustomers implements CustomerRepository {
    private final Connection database;

    SqliteCustomers(String path) throws SQLException {
        database = DriverManager.getConnection("jdbc:sqlite:" + path);
        try (var statement = database.createStatement()) {
            statement.executeUpdate(
                    "CREATE TABLE IF NOT EXISTS customers "
                            + "(id TEXT PRIMARY KEY NOT NULL, name TEXT NOT NULL)");
        } catch (SQLException | RuntimeException | Error failure) {
            try {
                database.close();
            } catch (SQLException closeFailure) {
                failure.addSuppressed(closeFailure);
            }
            throw failure;
        }
    }

    @Override
    public synchronized List<Customer> list() throws SQLException {
        var customers = new ArrayList<Customer>();
        try (var statement = database.createStatement();
                var rows = statement.executeQuery("SELECT id, name FROM customers ORDER BY id")) {
            while (rows.next()) {
                customers.add(new Customer(rows.getString("id"), rows.getString("name")));
            }
        }
        return customers;
    }

    @Override
    public synchronized Optional<Customer> find(String id) throws SQLException {
        try (var statement = database.prepareStatement("SELECT name FROM customers WHERE id = ?")) {
            statement.setString(1, id);
            try (var rows = statement.executeQuery()) {
                return rows.next()
                        ? Optional.of(new Customer(id, rows.getString("name")))
                        : Optional.empty();
            }
        }
    }

    @Override
    public synchronized void insert(Customer customer) throws SQLException {
        try (var statement =
                database.prepareStatement("INSERT INTO customers (id, name) VALUES (?, ?)")) {
            statement.setString(1, customer.id());
            statement.setString(2, customer.name());
            statement.executeUpdate();
        }
    }

    @Override
    public synchronized boolean update(Customer customer) throws SQLException {
        try (var statement =
                database.prepareStatement("UPDATE customers SET name = ? WHERE id = ?")) {
            statement.setString(1, customer.name());
            statement.setString(2, customer.id());
            return statement.executeUpdate() == 1;
        }
    }

    @Override
    public synchronized boolean remove(String id) throws SQLException {
        try (var statement = database.prepareStatement("DELETE FROM customers WHERE id = ?")) {
            statement.setString(1, id);
            return statement.executeUpdate() == 1;
        }
    }

    @Override
    public synchronized void close() throws SQLException {
        database.close();
    }
}
