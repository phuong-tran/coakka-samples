import CoAkkaHttp
import Foundation

enum Operation: UInt64 {
    case list = 1
    case create, read, update, delete

    private func route(_ method: String, _ path: String, body: BufferedBodyPolicy? = nil) -> HttpRoute {
        HttpRoute(routeID: rawValue, bindingID: rawValue, method: method, pattern: path, bodyPolicy: body)
    }

    static let routes: [HttpRoute] = {
        let write = BufferedBodyPolicy(maxBodyBytes: 4096, acceptAbsent: true, acceptOther: true)
        let item = "/customers/{id}"
        return [
            Operation.list.route("GET", "/customers"),
            Operation.create.route("POST", "/customers", body: write),
            Operation.read.route("GET", item),
            Operation.update.route("PUT", item, body: write),
            Operation.delete.route("DELETE", item),
        ]
    }()
}

struct CustomerAPI {
    let customers: any CustomerRepository

    func handle(_ request: RequestEvent) throws -> BufferedReply {
        guard let operation = Operation(rawValue: request.bindingID) else {
            throw CoreStatus.invalidArgument
        }

        switch operation {
        case .list:
            return try json(200, customers.list())
        case .create:
            guard let name = readName(request.body) else { return try invalidName() }
            let customer = Customer(id: UUID().uuidString.lowercased(), name: name)
            try customers.insert(customer)
            return try json(201, customer, location: "/customers/" + customer.id)
        case .read, .update, .delete:
            guard let id = request.pathParameters.first(where: { $0.name == "id" })?.value,
                UUID(uuidString: id)?.uuidString.lowercased() == id
            else {
                return try json(400, ["error": "invalid_id"])
            }
            if operation == .read {
                guard let customer = try customers.find(id) else { return try missing() }
                return try json(200, customer)
            }
            if operation == .delete {
                guard try customers.remove(id) else { return try missing() }
                return BufferedReply(status: 204, body: [])
            }
            guard let name = readName(request.body) else { return try invalidName() }
            let updated = Customer(id: id, name: name)
            guard try customers.update(updated) else { return try missing() }
            return try json(200, updated)
        }
    }

    private func missing() throws -> BufferedReply {
        try json(404, ["error": "customer_not_found"])
    }

    private func invalidName() throws -> BufferedReply {
        try json(400, ["error": "invalid_name"])
    }

    private func json<T: Encodable>(_ status: UInt32, _ value: T, location: String? = nil) throws
        -> BufferedReply
    {
        var headers = [HttpField("content-type", "application/json")]
        if let location {
            headers.append(HttpField("location", location))
        }
        return BufferedReply(status: status, body: Array(try JSONEncoder().encode(value)), headers: headers)
    }

    private func readName(_ body: [UInt8]) -> String? {
        // Parse every value, including unknown fields. Foundation also accepts UTF-16/32
        // and trailing commas, while this API accepts only standard JSON encoded as UTF-8.
        guard !body.contains(0), String(bytes: body, encoding: .utf8) != nil,
            !hasTrailingComma(body),
            let object = try? JSONSerialization.jsonObject(with: Data(body)) as? [String: Any],
            let value = object["name"] as? String
        else { return nil }
        let name = value.trimmingCharacters(in: .whitespacesAndNewlines)
        // Keep names portable across readers that truncate NUL or substitute U+FFFD.
        guard !name.unicodeScalars.contains(where: { $0.value == 0 || $0.value == 0xFFFD }) else {
            return nil
        }
        return (1...80).contains(name.utf8.count) ? name : nil
    }

    private func hasTrailingComma(_ body: [UInt8]) -> Bool {
        var inString = false
        var escaped = false
        var comma = false
        for byte in body {
            if inString {
                if escaped {
                    escaped = false
                } else if byte == UInt8(ascii: "\\") {
                    escaped = true
                } else if byte == UInt8(ascii: "\"") {
                    inString = false
                }
                continue
            }
            switch byte {
            case 9, 10, 13, 32: continue
            case UInt8(ascii: "\""): inString = true
            case UInt8(ascii: "}"), UInt8(ascii: "]"):
                if comma { return true }
            default: break
            }
            comma = byte == UInt8(ascii: ",")
        }
        return false
    }
}
