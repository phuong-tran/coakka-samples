//! A single Rust process hosts the HTTP listener, inventory worker and log reader.
mod checks;

use coakka_http_runtime::{
    Configuration, DrainState, RequestKind, Response, RouteSpec as HttpRoute,
    Runtime as HttpRuntime,
};
use coakka_logger_rs::{Logger, LoggerLevel, LoggerSpec};
use coakka_runtime::{
    CoAkkaError, ConnectorStartSpec, DeliveryHint, PayloadIdentity, RouteSpec, RuntimeHost,
};
use serde_json::json;
use std::error::Error;
use std::time::Duration;
use uuid::Uuid;

type Result<T> = std::result::Result<T, Box<dyn Error>>;

const TARGET: &str = "inventory.lookup";
const MISSING: &str = "inventory.missing";
const BODY_LIMIT: u64 = 64;
const CATEGORY: &str = "stock.lookup";
const ID_HEADER: &str = "x-correlation-id";
const WAIT: Duration = Duration::from_secs(4);

fn start_worker() -> Result<RuntimeHost> {
    let mut spec = ConnectorStartSpec::new("shop", "local-shop");
    spec.routes
        .push(RouteSpec::single_local(TARGET, "local", 0));
    let host = RuntimeHost::start(spec)?;

    // The reader owns the request during this callback. Return an owned JSON
    // reply with the original payload identity so Core can match the caller.
    host.register_handler(TARGET, |request| {
        let sku: String = serde_json::from_slice(&request.payload).ok()?;
        let result = if sku == "tea" { "7" } else { "unknown" };
        RuntimeHost::make_json_reply_from_request_identity(
            &request,
            TARGET,
            serde_json::to_string(result).ok()?,
        )
        .ok()
    })?;
    Ok(host)
}

fn route(binding: u64, path: &str) -> HttpRoute {
    HttpRoute {
        route_id: Some(binding),
        handler_binding_id: Some(binding),
        method: b"POST".to_vec(),
        encoded_path_pattern: path.into(),
        ..Default::default()
    }
}

fn start_http(failures: bool) -> Result<HttpRuntime> {
    let mut config = Configuration {
        bind_address: b"127.0.0.1".to_vec(),
        port: Some(0),
        ..Default::default()
    };
    config.limits.max_request_body_bytes = Some(BODY_LIMIT);
    let mut routes = vec![route(1, "/stock")];
    if failures {
        routes.push(route(2, "/stock/missing"));
    }
    Ok(HttpRuntime::start(&config, &routes)?)
}

fn lookup(worker: &RuntimeHost, target: &str, body: &[u8]) -> Result<(u16, String)> {
    // HTTP carries plain text. The worker accepts a JSON string.
    let reply = worker.ask_json(
        "stock-api",
        target,
        serde_json::to_string(std::str::from_utf8(body)?)?,
        PayloadIdentity::json("inventory.lookup.v1", 1),
        Duration::from_secs(1),
        "lookup",
        DeliveryHint::RequireLocal,
    );
    match reply {
        Ok(reply) => {
            let stock: String = serde_json::from_slice(&reply.payload)?;
            let status = if stock == "unknown" { 404 } else { 200 };
            Ok((status, stock))
        }
        Err(CoAkkaError::Deadletter(miss))
            if miss.reason == "DEADLETTER_REASON_ROUTE_MISS" && miss.original.target == target =>
        {
            Ok((503, "unavailable".into()))
        }
        Err(CoAkkaError::Timeout(_)) => Ok((503, "unavailable".into())),
        Err(error) => Err(error.into()),
    }
}

fn serve_one(http: &mut HttpRuntime, worker: &RuntimeHost, logger: &Logger) -> Result<bool> {
    let event = http.take(WAIT)?.ok_or("timed out waiting for a request")?;
    let RequestKind::Head(head) = event.kind else {
        return Err("expected a buffered request".into());
    };
    let target = match event.handler_binding_id {
        1 => TARGET,
        2 => MISSING,
        _ => return Err("unexpected route binding".into()),
    };
    let id = Uuid::new_v4().to_string();
    let (status, body) = lookup(worker, target, &head.request.body)?;
    let message = json!({"requestId": id, "status": status}).to_string();

    // Only a full queue returns None. Keep the completed lookup intact and
    // propagate other logging errors instead of counting them as pressure.
    let accepted = logger.try_info(CATEGORY, &message)?.is_some();
    let response = Response::text(body)
        .with_status(status)
        .with_header(ID_HEADER, id);
    http.respond(event.exchange, &response)?;

    // This example sends one request at a time. Submission and completion
    // are distinct. The client also checks the bytes it actually received.
    let end = http.take(WAIT)?.ok_or("missing terminal event")?;
    if end.exchange != event.exchange || !matches!(end.kind, RequestKind::Terminal) {
        return Err("expected the terminal event for the current exchange".into());
    }
    Ok(accepted)
}

fn shutdown(mut http: HttpRuntime) -> Result<()> {
    let drain = http.begin_drain().and_then(|()| http.wait_drained(WAIT));
    let stopped = http.stop();
    let closed = http.close();
    closed?;
    stopped?;
    if drain? != DrainState::Complete {
        return Err("HTTP drain did not complete".into());
    }
    Ok(())
}

fn main() -> Result<()> {
    let mut args = std::env::args().skip(1);
    let failures = match (args.next().as_deref(), args.next()) {
        (None, None) => false,
        (Some("--failures"), None) => true,
        _ => return Err("usage: stock-api-rust [--failures]".into()),
    };

    let mut spec = LoggerSpec::new("stock-api");
    spec.queue_capacity = 2;
    spec.min_level = LoggerLevel::Info;
    let logger = Logger::start(spec)?;
    let worker = start_worker()?;
    let mut http = start_http(failures)?;

    // Only this thread drives HTTP. Close it before releasing either
    // dependency, including when the client detects a failed check.
    let scenario = checks::exercise(&mut http, &worker, &logger, failures);
    shutdown(http)?;
    checks::report(&logger, scenario?, failures)?;
    drop(worker);
    drop(logger);
    Ok(())
}
