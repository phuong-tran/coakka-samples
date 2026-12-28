//! Single-reader Customer API. The HTTP Runtime owns static delivery and routing.
mod customers;

use coakka_http_runtime::{
    BodyPolicy, Configuration, DrainState, Error, RequestKind, RouteSpec, Runtime, StaticMount,
    StaticMountFlags, Status,
};
use rusqlite::Connection;
use std::env;
use std::sync::atomic::{AtomicBool, Ordering};
use std::time::Duration;

static STOP: AtomicBool = AtomicBool::new(false);

fn mounts() -> Result<Vec<StaticMount>, env::VarError> {
    let root = match env::var("CUSTOMER_WEB") {
        Err(env::VarError::NotPresent) => return Ok(vec![]),
        value => value?,
    };
    if root.is_empty() {
        return Ok(vec![]);
    }
    Ok(vec![
        StaticMount {
            url_prefix: b"/app".to_vec(),
            root_path: format!("{root}/app").into_bytes(),
            index_file: b"index.html".to_vec(),
            flags: Some(StaticMountFlags::SPA_FALLBACK),
            spa_fallback_file: b"index.html".to_vec(),
            cache_control: b"no-cache".to_vec(),
        },
        StaticMount {
            url_prefix: b"/assets".to_vec(),
            root_path: format!("{root}/assets").into_bytes(),
            cache_control: b"public, max-age=31536000, immutable".to_vec(),
            ..Default::default()
        },
    ])
}

fn routes() -> Vec<RouteSpec> {
    [
        ("GET", "/customers"),
        ("POST", "/customers"),
        ("GET", "/customers/{id}"),
        ("PUT", "/customers/{id}"),
        ("DELETE", "/customers/{id}"),
    ]
    .into_iter()
    .enumerate()
    .map(|(index, (method, path))| {
        let id = index as u64 + 1;
        let mut route = RouteSpec {
            route_id: Some(id),
            handler_binding_id: Some(id),
            method: method.as_bytes().to_vec(),
            encoded_path_pattern: path.as_bytes().to_vec(),
            ..Default::default()
        };
        if matches!(method, "POST" | "PUT") {
            route.body_policy = BodyPolicy {
                enabled: Some(true),
                accept_absent: Some(true),
                accept_other: Some(true),
                max_body_bytes: Some(4096),
                ..Default::default()
            };
        }
        route
    })
    .collect()
}

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let mut port = 8080;
    let mut database = String::from(":memory:");
    let mut args = env::args().skip(1);
    while let Some(option) = args.next() {
        let value = args.next().ok_or("Missing option value")?;
        match option.as_str() {
            "--port" => port = value.parse()?,
            "--db" if !value.is_empty() => database = value,
            _ => return Err("Usage: customer-rust [--port PORT] [--db PATH]".into()),
        }
    }
    let config = Configuration {
        bind_address: b"127.0.0.1".to_vec(),
        port: Some(port),
        static_mounts: mounts()?,
        ..Default::default()
    };
    let db = Connection::open(database)?;
    db.execute(
        "CREATE TABLE IF NOT EXISTS customers (id TEXT PRIMARY KEY NOT NULL, name TEXT NOT NULL)",
        [],
    )?;
    ctrlc::set_handler(|| STOP.store(true, Ordering::Relaxed))?;
    let mut service = Runtime::start(&config, &routes())?;
    let response_limit = service.limits()?.max_response_body_bytes;
    println!("READY http://127.0.0.1:{}", service.port()?);

    // Keep reading admitted requests and terminal events while draining.
    let mut draining = false;
    loop {
        if !draining && STOP.load(Ordering::Relaxed) {
            service.begin_drain()?;
            draining = true;
        }
        if draining {
            match service.wait_drained(Duration::ZERO)? {
                DrainState::Complete => break,
                DrainState::Pending => (),
                other => return Err(format!("Unexpected drain state {other:?}").into()),
            }
        }
        let Some(event) = service.take(Duration::from_millis(250))? else {
            continue;
        };
        if let RequestKind::Head(head) = event.kind {
            let response = customers::handle(&db, &head.request, response_limit)
                .unwrap_or_else(|_| customers::error(500, "storage_error"));
            match service.respond(event.exchange, &response) {
                // A disconnect can retire the exchange while SQLite is working.
                Ok(()) | Err(Error::Core(Status::STALE_EXCHANGE)) => (),
                Err(error) => return Err(error.into()),
            }
        }
    }
    service.close()?;
    drop(db);
    println!("STOPPED");
    Ok(())
}
