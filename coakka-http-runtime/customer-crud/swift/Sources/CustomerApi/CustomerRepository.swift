import CSQLite
import Foundation

struct Customer: Codable {
    let id: String
    let name: String
}

// Only the foreground request reader calls the repository.
protocol CustomerRepository: AnyObject {
    func list() throws -> [Customer]
    func find(_ id: String) throws -> Customer?
    func insert(_ customer: Customer) throws
    func update(_ customer: Customer) throws -> Bool
    func remove(_ id: String) throws -> Bool
}

final class MemoryCustomers: CustomerRepository {
    private var records: [String: Customer] = [:]

    func list() -> [Customer] {
        records.values.sorted { $0.id < $1.id }
    }

    func find(_ id: String) -> Customer? {
        records[id]
    }

    func insert(_ customer: Customer) {
        records[customer.id] = customer
    }

    func update(_ customer: Customer) -> Bool {
        guard records[customer.id] != nil else { return false }
        records[customer.id] = customer
        return true
    }

    func remove(_ id: String) -> Bool {
        records.removeValue(forKey: id) != nil
    }
}

struct StorageError: Error {
    let code: Int32
}

final class SQLiteCustomers: CustomerRepository {
    private let database: OpaquePointer

    init(path: String) throws {
        var connection: OpaquePointer?
        let result = sqlite3_open(path, &connection)
        guard result == SQLITE_OK, let connection else {
            sqlite3_close(connection)
            throw StorageError(code: result)
        }
        database = connection
        try execute("CREATE TABLE IF NOT EXISTS customers (id TEXT PRIMARY KEY NOT NULL, name TEXT NOT NULL)")
    }

    deinit {
        sqlite3_close_v2(database)
    }

    func list() throws -> [Customer] {
        try execute("SELECT id, name FROM customers ORDER BY id")
    }

    func find(_ id: String) throws -> Customer? {
        try execute("SELECT id, name FROM customers WHERE id = ?", [id]).first
    }

    func insert(_ customer: Customer) throws {
        try execute("INSERT INTO customers (id, name) VALUES (?, ?)", [customer.id, customer.name])
    }

    func update(_ customer: Customer) throws -> Bool {
        try execute("UPDATE customers SET name = ? WHERE id = ?", [customer.name, customer.id])
        return sqlite3_changes(database) == 1
    }

    func remove(_ id: String) throws -> Bool {
        try execute("DELETE FROM customers WHERE id = ?", [id])
        return sqlite3_changes(database) == 1
    }

    @discardableResult
    private func execute(_ sql: String, _ values: [String] = []) throws -> [Customer] {
        var prepared: OpaquePointer?
        let result = sqlite3_prepare_v2(database, sql, -1, &prepared, nil)
        guard result == SQLITE_OK, let statement = prepared else { throw StorageError(code: result) }
        defer { sqlite3_finalize(statement) }

        for (offset, value) in values.enumerated() {
            let status = bind_text_copy(statement, Int32(offset + 1), value, Int32(value.utf8.count))
            guard status == SQLITE_OK else { throw StorageError(code: status) }
        }

        // Copy the exact byte range of each column before advancing the statement.
        func text(_ index: Int32) throws -> String {
            guard let bytes = sqlite3_column_text(statement, index) else {
                throw StorageError(code: sqlite3_errcode(database))
            }
            let length = Int(sqlite3_column_bytes(statement, index))
            return String(decoding: UnsafeBufferPointer(start: bytes, count: length), as: UTF8.self)
        }

        var records: [Customer] = []
        while true {
            let status = sqlite3_step(statement)
            switch status {
            case SQLITE_ROW:
                records.append(try Customer(id: text(0), name: text(1)))
            case SQLITE_DONE:
                return records
            default:
                throw StorageError(code: status)
            }
        }
    }
}
