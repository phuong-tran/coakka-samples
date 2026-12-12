import java.sql.Connection
import java.sql.DriverManager

data class Customer(
    val id: String,
    val name: String,
)

interface CustomerRepository : AutoCloseable {
    fun list(): List<Customer>

    fun find(id: String): Customer?

    fun insert(customer: Customer)

    fun update(
        id: String,
        name: String,
    ): Boolean

    fun remove(id: String): Boolean
}

class MemoryCustomerRepository : CustomerRepository {
    private val customers = sortedMapOf<String, Customer>()

    @Synchronized
    override fun list(): List<Customer> = customers.values.toList()

    @Synchronized
    override fun find(id: String): Customer? = customers[id]

    @Synchronized
    override fun insert(customer: Customer) {
        customers[customer.id] = customer
    }

    @Synchronized
    override fun update(
        id: String,
        name: String,
    ): Boolean {
        if (!customers.containsKey(id)) return false
        customers[id] = Customer(id = id, name = name)
        return true
    }

    @Synchronized
    override fun remove(id: String): Boolean = customers.remove(id) != null

    override fun close() = customers.clear()
}

// The lock protects the shared JDBC connection across handler threads.
class SqliteCustomerRepository private constructor(
    private val database: Connection,
) : CustomerRepository {
    companion object {
        fun open(path: String): SqliteCustomerRepository {
            val connection = DriverManager.getConnection("jdbc:sqlite:" + path)
            try {
                connection.createStatement().use { statement ->
                    statement.executeUpdate(
                        "CREATE TABLE IF NOT EXISTS customers " +
                            "(id TEXT PRIMARY KEY NOT NULL, name TEXT NOT NULL)",
                    )
                }
                return SqliteCustomerRepository(database = connection)
            } catch (failure: Throwable) {
                try {
                    connection.close()
                } catch (closeFailure: Throwable) {
                    failure.addSuppressed(closeFailure)
                }
                throw failure
            }
        }
    }

    @Synchronized
    override fun list(): List<Customer> =
        database.createStatement().use { statement ->
            statement.executeQuery("SELECT id, name FROM customers ORDER BY id").use { rows ->
                buildList {
                    while (rows.next()) {
                        add(Customer(id = rows.getString("id"), name = rows.getString("name")))
                    }
                }
            }
        }

    @Synchronized
    override fun find(id: String): Customer? =
        database.prepareStatement("SELECT id, name FROM customers WHERE id = ?").use { statement ->
            statement.setString(1, id)
            statement.executeQuery().use { rows ->
                if (rows.next()) Customer(id = id, name = rows.getString("name")) else null
            }
        }

    @Synchronized
    override fun insert(customer: Customer) {
        database.prepareStatement("INSERT INTO customers (id, name) VALUES (?, ?)").use { statement ->
            statement.setString(1, customer.id)
            statement.setString(2, customer.name)
            statement.executeUpdate()
        }
    }

    @Synchronized
    override fun update(
        id: String,
        name: String,
    ): Boolean =
        database.prepareStatement("UPDATE customers SET name = ? WHERE id = ?").use { statement ->
            statement.setString(1, name)
            statement.setString(2, id)
            statement.executeUpdate() == 1
        }

    @Synchronized
    override fun remove(id: String): Boolean =
        database.prepareStatement("DELETE FROM customers WHERE id = ?").use { statement ->
            statement.setString(1, id)
            statement.executeUpdate() == 1
        }

    override fun close() = database.close()
}
