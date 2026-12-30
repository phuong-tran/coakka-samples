//! A loopback HTTP/1.1 entry point for the same Checkout and Python worker.
use billing_quote::{ask_quote, start_checkout, QuoteError, TARGET};
use coakka_http_runtime::{
    Configuration, DrainState, Error, RequestKind, Response, RouteSpec, Runtime, Status,
};
use coakka_runtime::RuntimeHost;
use std::sync::atomic::{AtomicBool, Ordering};
use std::time::{Duration, Instant};

type Result<T> = std::result::Result<T, Box<dyn std::error::Error>>;
static STOP: AtomicBool = AtomicBool::new(false);
const BODY_LIMIT: u64 = 10;
const DRAIN_LIMIT: Duration = Duration::from_secs(5);

fn start_http(port: u16) -> Result<Runtime> {
    let mut config = Configuration {
        bind_address: b"127.0.0.1".to_vec(),
        port: Some(port),
        ..Default::default()
    };
    config.limits.max_request_body_bytes = Some(BODY_LIMIT);
    let route = RouteSpec {
        route_id: Some(1),
        handler_binding_id: Some(1),
        method: b"POST".to_vec(),
        encoded_path_pattern: "/api/quote".into(),
        ..Default::default()
    };
    Ok(Runtime::start(&config, &[route])?)
}

fn quantity(body: &[u8]) -> Option<u32> {
    if !body.iter().all(u8::is_ascii_digit) {
        return None;
    }
    let value = std::str::from_utf8(body).ok()?.parse().ok()?;
    (value > 0).then_some(value)
}

fn quote(billing: &RuntimeHost, body: &[u8], sequence: usize) -> Response {
    let Some(count) = quantity(body) else {
        return Response::text("invalid quantity").with_status(400);
    };

    // The application maps one Runtime outcome to one HTTP response.
    // The URL and the body never select a different internal target.
    match ask_quote(billing, TARGET, count, sequence) {
        Ok(price) => Response::text(price),
        Err(QuoteError::Deadletter {
            reason, attempts, ..
        }) => {
            eprintln!("{TARGET} deadletter reason={reason} attempts={attempts}");
            Response::text("billing unavailable").with_status(503)
        }
        Err(QuoteError::Timeout) => Response::text("billing timed out").with_status(504),
        Err(QuoteError::InvalidReply) => Response::text("invalid billing reply").with_status(502),
        Err(QuoteError::Runtime(error)) => {
            eprintln!("{TARGET} request error: {error}");
            Response::text("quote failed").with_status(500)
        }
    }
}

fn serve(http: &mut Runtime, billing: &RuntimeHost) -> Result<()> {
    let mut sequence = 0;
    let mut draining = None;
    loop {
        if STOP.load(Ordering::Relaxed) && draining.is_none() {
            http.begin_drain()?;
            draining = Some(Instant::now());
        }
        if let Some(start) = draining {
            match http.wait_drained(Duration::ZERO)? {
                DrainState::Complete => return Ok(()),
                DrainState::Pending if start.elapsed() < DRAIN_LIMIT => (),
                state => return Err(format!("HTTP drain did not complete: {state:?}").into()),
            }
        }

        // One reader handles a buffered request at a time. Keep consuming
        // terminal events during drain, even after the last response submission.
        let Some(event) = http.take(Duration::from_millis(250))? else {
            continue;
        };
        if let RequestKind::Head(head) = event.kind {
            sequence += 1;
            let response = quote(billing, &head.request.body, sequence);
            match http.respond(event.exchange, &response) {
                // The browser may have left while Billing was processing the quote.
                Ok(()) | Err(Error::Core(Status::STALE_EXCHANGE)) => (),
                Err(error) => return Err(error.into()),
            }
        }
    }
}

fn main() -> Result<()> {
    let port = std::env::args()
        .nth(1)
        .map(|p| p.parse())
        .transpose()?
        .unwrap_or(8080);
    ctrlc::set_handler(|| STOP.store(true, Ordering::Relaxed))?;
    let billing = start_checkout()?;
    let mut http = start_http(port)?;
    println!("READY http://127.0.0.1:{}/api/quote", http.port()?);

    let served = serve(&mut http, &billing);
    let stopped = http.stop();
    http.close()?;
    stopped?;
    drop(billing);
    served?;
    println!("STOPPED");
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::quantity;

    #[test]
    fn accept_only_positive_decimal_quantities() {
        assert_eq!(quantity(b"3"), Some(3));
        assert_eq!(quantity(b"4294967295"), Some(u32::MAX));
        for sample in ["", "0", "-2", "+3", "3.0", " 1", "3\n", "4294967296"] {
            assert_eq!(quantity(sample.as_bytes()), None);
        }
        assert_eq!(quantity(&[0xff]), None);
    }
}
