//! A bounded loopback client for the two Stock API scenarios.
use crate::{
    serve_one, HttpRuntime, Logger, Result, RuntimeHost, BODY_LIMIT, CATEGORY, ID_HEADER, WAIT,
};
use serde_json::{json, Value};
use std::io::{Read, Write};
use std::net::TcpStream;
use std::time::Duration;
use uuid::Uuid;

fn submit(port: u16, path: &str, sku: &str) -> Result<TcpStream> {
    let mut peer = TcpStream::connect_timeout(&([127, 0, 0, 1], port).into(), WAIT)?;
    peer.set_read_timeout(Some(WAIT))?;
    peer.set_write_timeout(Some(WAIT))?;
    write!(
        peer,
        "POST {path} HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\n\
         Content-Type: text/plain\r\nContent-Length: {}\r\nConnection: close\r\n\r\n{sku}",
        sku.len()
    )?;
    Ok(peer)
}

fn receive(peer: TcpStream, status: u16, expected: &str) -> Result<Option<String>> {
    let mut wire = Vec::new();
    peer.take(8192).read_to_end(&mut wire)?;
    let mut headers = [httparse::EMPTY_HEADER; 32];
    let mut response = httparse::Response::new(&mut headers);
    let httparse::Status::Complete(offset) = response.parse(&wire)? else {
        return Err("incomplete HTTP response".into());
    };
    if response.version != Some(1)
        || response.code != Some(status)
        || &wire[offset..] != expected.as_bytes()
    {
        return Err(format!("expected HTTP/1.1 {status} with {expected:?}").into());
    }
    let mut ids = response
        .headers
        .iter()
        .filter(|h| h.name.eq_ignore_ascii_case(ID_HEADER));
    let id = ids
        .next()
        .map(|h| std::str::from_utf8(h.value))
        .transpose()?;
    if ids.next().is_some() {
        return Err("multiple correlation IDs".into());
    }
    Ok(id.map(str::to_owned))
}

fn read_one(logger: &Logger, expected: &Value) -> Result<()> {
    let record = logger.await_next(1000)?.ok_or("missing stock record")?;
    let actual: Value = serde_json::from_str(&record.message)?;
    if record.category != CATEGORY || &actual != expected {
        return Err(format!("expected {expected}, received {actual}").into());
    }
    println!("LOG {}", record.message);
    Ok(())
}

pub fn exercise(
    http: &mut HttpRuntime,
    worker: &RuntimeHost,
    logger: &Logger,
    failures: bool,
) -> Result<[Value; 2]> {
    let port = http.port()?;
    if http.limits()?.max_request_body_bytes != BODY_LIMIT {
        return Err("HTTP did not accept the 64-byte body limit".into());
    }
    if failures {
        // Core rejects this request without handing its body to serve_one.
        let peer = submit(port, "/stock", &"x".repeat(BODY_LIMIT as usize + 1))?;
        if receive(peer, 413, "request body too large\n")?.is_some()
            || http.take(Duration::ZERO)?.is_some()
            || logger.stats()?.emitted_count != 0
        {
            return Err("oversized body reached the application".into());
        }
        println!("HTTP oversized 413");
    }

    let mut ids = Vec::new();
    let mut check = |path: &str, sku: &str, status, body: &str, expect_log| -> Result<Value> {
        let peer = submit(port, path, sku)?;
        let accepted = serve_one(http, worker, logger)?;
        let id = receive(peer, status, body)?.ok_or("missing correlation ID")?;
        let uuid = Uuid::parse_str(&id)?;
        if uuid.get_version_num() != 4 || uuid.to_string() != id || ids.contains(&uuid) {
            return Err("invalid or repeated correlation ID".into());
        }
        ids.push(uuid);
        if accepted != expect_log {
            return Err(format!("unexpected log admission for {id}").into());
        }
        println!("HTTP {sku} {status} {body} {id}");
        Ok(json!({"requestId": id, "status": status}))
    };
    let remaining = if failures {
        let miss = check("/stock/missing", "tea", 503, "unavailable", true)?;
        let recovery = check("/stock", "tea", 200, "7", true)?;
        [miss, recovery]
    } else {
        let first = check("/stock", "tea", 200, "7", true)?;
        let second = check("/stock", "ink", 404, "unknown", true)?;
        check("/stock", "tea", 200, "7", false)?;
        read_one(logger, &first)?;
        let fourth = check("/stock", "tea", 200, "7", true)?;
        [second, fourth]
    };

    // A timeout can also produce 503. Require a matched route-miss
    // deadletter and the subsequent reply with no outstanding requests.
    let client = worker.client_stats();
    let (replies, misses) = if failures { (1, 1) } else { (4, 0) };
    if client.pending_requests != 0
        || client.handler_panics != 0
        || client.delivered_requests != replies
        || client.matched_responses != replies
        || client.matched_deadletters != misses
    {
        return Err(format!("unexpected worker counters {client:?}").into());
    }
    Ok(remaining)
}

pub fn report(logger: &Logger, remaining: [Value; 2], failures: bool) -> Result<()> {
    for expected in remaining {
        read_one(logger, &expected)?;
    }
    let stats = logger.stats()?;
    let (emitted, dropped) = if failures { (2, 0) } else { (3, 1) };
    if stats.queue_depth != 0
        || stats.queue_capacity != 2
        || stats.queue_high_watermark != 2
        || stats.emitted_count != emitted
        || stats.delivered_count != emitted
        || stats.dropped_count != dropped
    {
        return Err(format!("unexpected Logger counters {stats:?}").into());
    }
    println!(
        "Logger emitted={} delivered={} dropped={}",
        stats.emitted_count, stats.delivered_count, stats.dropped_count
    );
    Ok(())
}
