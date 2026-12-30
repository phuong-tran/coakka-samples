use coakka_runtime::{
    BusinessStatus, CoAkkaError, ConnectorStartSpec, DeliveryHint, EndpointSpec, MessageKind,
    PayloadFormat, RouteSpec, RouteStrategy, RuntimeHost, RuntimeNetworkConfig, TransportEnvelope,
};
use std::io::{self, BufRead, Write};
use std::process::ExitCode;
use std::time::Duration;

const TARGET: &str = "billing.quote";
const TIMEOUT: Duration = Duration::from_secs(2);

fn start_checkout() -> coakka_runtime::Result<RuntimeHost> {
    let mut checkout = ConnectorStartSpec::new("polyglot-checkout", "rust-checkout-1");
    checkout.network = Some(RuntimeNetworkConfig::outbound_only());
    checkout.routes.push(RouteSpec {
        target: TARGET.into(),
        endpoints: vec![EndpointSpec {
            host: "127.0.0.1".into(),
            port: 19_326,
            weight: 1,
            flags: 0,
        }],
        strategy: RouteStrategy::SingleOwner,
        route_key_hint: String::new(),
        flags: 0,
    });
    RuntimeHost::start(checkout)
}

// The Python worker expects UTF-8 digits and returns a dollar amount as bytes.
// Keep this text contract separate from the JSON SKU example.
fn request(target: &str, quantity: u32, sequence: usize) -> TransportEnvelope {
    TransportEnvelope {
        message_id: format!("quote-{}-{sequence}", std::process::id()),
        correlation_id: String::new(),
        source: "checkout".into(),
        target: target.into(),
        reply_to: "checkout".into(),
        kind: MessageKind::Request,
        one_way: false,
        timeout_ms: TIMEOUT.as_millis() as i32,
        payload: quantity.to_string().into_bytes(),
        headers: Default::default(),
        status: BusinessStatus::Unspecified,
        error_code: String::new(),
        error_message: String::new(),
        delivery_hint: DeliveryHint::RequireRemote,
        message_type: TARGET.into(),
        payload_schema_version: 1,
        payload_format: PayloadFormat::PlainText,
    }
}

fn call(client: &RuntimeHost, input: &str, sequence: usize) -> Result<String, String> {
    let (target, quantity) = match input {
        "miss" => ("billing.missing", 3),
        value => (
            TARGET,
            value
                .parse::<u32>()
                .map_err(|_| "expected a quantity or miss")?,
        ),
    };
    let message = request(target, quantity, sequence);
    let id = message.message_id.clone();

    match client.ask(message, TIMEOUT) {
        Ok(reply) => {
            if reply.kind != MessageKind::Response
                || reply.correlation_id != id
                || reply.target != "checkout"
                || reply.source != target
                || reply.status != BusinessStatus::Ok
            {
                return Err(format!(
                    "unexpected reply for {id} (status {:?})",
                    reply.status
                ));
            }
            let price = std::str::from_utf8(&reply.payload).map_err(|_| "invalid UTF-8 reply")?;
            Ok(format!("{target} quantity={quantity} reply={price}"))
        }
        Err(CoAkkaError::Deadletter(d)) => Err(format!(
            "deadletter target={} reason={} attempts={}",
            d.original.target, d.reason, d.endpoint_attempt_count
        )),
        // A deadline alone cannot tell us whether the worker processed a request.
        Err(CoAkkaError::Timeout(_)) => Err(format!("timeout target={target}")),
        Err(other) => Err(format!("request error: {other}")),
    }
}

fn main() -> Result<ExitCode, Box<dyn std::error::Error>> {
    let input = std::env::args().nth(1).unwrap_or_else(|| "3".into());
    let client = start_checkout()?;

    // The smoke test keeps this same Rust host alive while Python stops and restarts.
    if input == "--session" {
        let info = client.runtime_info()?;
        eprintln!(
            "Core {} ABI {} via {}",
            info.runtime_version, info.abi_version, info.delivery_backend
        );
        for (sequence, line) in io::stdin().lock().lines().enumerate() {
            let result = call(&client, line?.trim(), sequence);
            println!("{}", result.unwrap_or_else(|message| message));
            io::stdout().flush()?;
        }
        drop(client);
        return Ok(ExitCode::SUCCESS);
    }

    let result = call(&client, &input, 0);
    drop(client);
    match result {
        Ok(reply) => {
            println!("{reply}");
            Ok(ExitCode::SUCCESS)
        }
        Err(message) => {
            eprintln!("{message}");
            Ok(ExitCode::FAILURE)
        }
    }
}
