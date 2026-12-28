use coakka_http_runtime::{Request, Response};
use rusqlite::{params, Connection, OptionalExtension, Result, Row};
use serde_json::{json, Value};
use uuid::Uuid;

fn json(status: u16, record: Value) -> Response {
    Response::bytes(record.to_string().into_bytes())
        .with_status(status)
        .with_static_header("content-type", "application/json")
}

pub fn error(status: u16, reason: &str) -> Response {
    json(status, json!({"error": reason}))
}

fn read_name(body: &[u8]) -> Option<String> {
    let value: Value = serde_json::from_slice(body).ok()?;
    let name = value.get("name")?.as_str()?.trim();
    if name.is_empty() || name.len() > 80 || name.contains(['\0', '\u{fffd}']) {
        return None;
    }
    Some(name.to_owned())
}

fn customer(row: &Row<'_>) -> Result<Value> {
    let id: String = row.get(0)?;
    let name: String = row.get(1)?;
    Ok(json!({"id":id, "name":name}))
}

pub fn handle(db: &Connection, request: &Request, response_limit: u64) -> Result<Response> {
    let id = match request.path_parameters.first() {
        Some((_, encoded)) => {
            let Ok(id) = std::str::from_utf8(encoded) else {
                return Ok(error(400, "invalid_id"));
            };
            if !Uuid::parse_str(id).is_ok_and(|parsed| parsed.to_string() == id) {
                return Ok(error(400, "invalid_id"));
            }
            Some(id)
        }
        None => None,
    };
    let missing = || error(404, "customer_not_found");
    match (request.method.as_slice(), id) {
        (b"GET", None) => {
            let mut query = db.prepare("SELECT id, name FROM customers ORDER BY id")?;
            // Bound the list by the service's accepted response size. Never
            // truncate a list and present a partial result as a successful read.
            let mut body = vec![b'['];
            for value in query.query_map([], customer)? {
                if body.len() > 1 {
                    body.push(b',');
                }
                body.extend_from_slice(value?.to_string().as_bytes());
                if body.len() as u64 >= response_limit {
                    return Ok(error(503, "list_too_large"));
                }
            }
            body.push(b']');
            Ok(Response::bytes(body).with_static_header("content-type", "application/json"))
        }
        (b"GET", Some(id)) => {
            let row = db
                .query_row("SELECT id, name FROM customers WHERE id=?1", [id], customer)
                .optional()?;
            Ok(row.map_or_else(missing, |value| json(200, value)))
        }
        (b"POST", None) => {
            let Some(name) = read_name(&request.body) else {
                return Ok(error(400, "invalid_name"));
            };
            let id = Uuid::new_v4().to_string();
            db.execute(
                "INSERT INTO customers(id, name) VALUES (?1, ?2)",
                params![id, name],
            )?;
            Ok(json(201, json!({"id":id, "name":name}))
                .with_header("location", format!("/customers/{id}")))
        }
        (b"PUT", Some(id)) => {
            let Some(name) = read_name(&request.body) else {
                return Ok(error(400, "invalid_name"));
            };
            if db.execute(
                "UPDATE customers SET name=?1 WHERE id=?2",
                params![name, id],
            )? == 0
            {
                return Ok(missing());
            }
            Ok(json(200, json!({"id":id, "name":name})))
        }
        (b"DELETE", Some(id)) => {
            if db.execute("DELETE FROM customers WHERE id=?1", [id])? == 0 {
                return Ok(missing());
            }
            Ok(Response::bytes(Vec::new()).with_status(204))
        }
        _ => Ok(error(404, "unknown_route")),
    }
}
