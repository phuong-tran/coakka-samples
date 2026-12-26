using Microsoft.Data.Sqlite;

internal sealed record Customer(string Id, string Name);

// The foreground request reader owns the repository and calls it serially.
internal interface ICustomerRepository : IDisposable
{
    IReadOnlyList<Customer> List();
    Customer? Find(string id);
    void Insert(Customer customer);
    bool Update(Customer customer);
    bool Remove(string id);
}

internal sealed class MemoryCustomers : ICustomerRepository
{
    private readonly SortedDictionary<string, Customer> records = new(StringComparer.Ordinal);

    public IReadOnlyList<Customer> List() => records.Values.ToArray();

    public Customer? Find(string id) => records.GetValueOrDefault(id);

    public void Insert(Customer customer) => records.Add(customer.Id, customer);

    public bool Update(Customer customer)
    {
        if (!records.ContainsKey(customer.Id))
            return false;

        records[customer.Id] = customer;
        return true;
    }

    public bool Remove(string id) => records.Remove(id);

    public void Dispose() => records.Clear();
}

internal sealed class SqliteCustomers : ICustomerRepository
{
    private readonly SqliteConnection connection;

    public SqliteCustomers(string path)
    {
        var settings = new SqliteConnectionStringBuilder
        {
            DataSource = path,
            Pooling = false,
            DefaultTimeout = 2
        };
        connection = new SqliteConnection(settings.ToString());
        try
        {
            connection.Open();
            using var command = connection.CreateCommand();
            command.CommandText = "CREATE TABLE IF NOT EXISTS customers (id TEXT PRIMARY KEY NOT NULL, name TEXT NOT NULL)";
            command.ExecuteNonQuery();
        }
        catch
        {
            connection.Dispose();
            throw;
        }
    }

    public IReadOnlyList<Customer> List()
    {
        using var command = connection.CreateCommand();
        command.CommandText = "SELECT id, name FROM customers ORDER BY id";
        using var rows = command.ExecuteReader();
        var customers = new List<Customer>();
        while (rows.Read())
            customers.Add(new Customer(rows.GetString(0), rows.GetString(1)));
        return customers;
    }

    public Customer? Find(string id)
    {
        using var command = connection.CreateCommand();
        command.CommandText = "SELECT name FROM customers WHERE id = $id";
        command.Parameters.AddWithValue("$id", id);
        return command.ExecuteScalar() is string name ? new Customer(id, name) : null;
    }

    public void Insert(Customer customer)
    {
        using var command = connection.CreateCommand();
        command.CommandText = "INSERT INTO customers (id, name) VALUES ($id, $name)";
        command.Parameters.AddWithValue("$id", customer.Id);
        command.Parameters.AddWithValue("$name", customer.Name);
        command.ExecuteNonQuery();
    }

    public bool Update(Customer customer)
    {
        using var command = connection.CreateCommand();
        command.CommandText = "UPDATE customers SET name = $name WHERE id = $id";
        command.Parameters.AddWithValue("$id", customer.Id);
        command.Parameters.AddWithValue("$name", customer.Name);
        return command.ExecuteNonQuery() == 1;
    }

    public bool Remove(string id)
    {
        using var command = connection.CreateCommand();
        command.CommandText = "DELETE FROM customers WHERE id = $id";
        command.Parameters.AddWithValue("$id", id);
        return command.ExecuteNonQuery() == 1;
    }

    public void Dispose() => connection.Dispose();
}
