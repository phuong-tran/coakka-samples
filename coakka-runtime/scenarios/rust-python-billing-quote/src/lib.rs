//! One outbound Checkout host and the shared billing.quote contract.
use coakka_runtime::{
    BusinessStatus, CoAkkaError, ConnectorStartSpec, DeliveryHint, EndpointSpec, MessageKind,
    PayloadFormat, RouteSpec, RouteStrategy, RuntimeHost, RuntimeNetworkConfig, TransportEnvelope,
};
use std::time::Duration;

pub const TARGET: &str = "billing.quote";
const TIMEOUT: Duration = Duration::from_secs(2);

pub fn start_checkout() -> coakka_runtime::Result<RuntimeHost> {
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

/// The CLI reports the Runtime reason. The HTTP edge chooses a status code.
#[derive(Debug)]
pub enum QuoteError {
    Deadletter {
        target: String,
        reason: String,
        attempts: u64,
    },
    Timeout,
    InvalidReply,
    Runtime(CoAkkaError),
}

pub fn ask_quote(
    client: &RuntimeHost,
    target: &str,
    quantity: u32,
    sequence: usize,
) -> Result<String, QuoteError> {
    let message = request(target, quantity, sequence);
    let id = message.message_id.clone();

    let reply = client.ask(message, TIMEOUT).map_err(|error| match error {
        CoAkkaError::Deadletter(d) => QuoteError::Deadletter {
            target: d.original.target,
            reason: d.reason,
            attempts: d.endpoint_attempt_count.into(),
        },
        // A timeout does not tell us whether Billing processed the request.
        CoAkkaError::Timeout(_) => QuoteError::Timeout,
        other => QuoteError::Runtime(other),
    })?;

    if reply.kind != MessageKind::Response
        || reply.correlation_id != id
        || reply.target != "checkout"
        || reply.source != target
        || reply.status != BusinessStatus::Ok
    {
        return Err(QuoteError::InvalidReply);
    }

    let price = String::from_utf8(reply.payload).map_err(|_| QuoteError::InvalidReply)?;
    if !is_price(&price) {
        return Err(QuoteError::InvalidReply);
    }
    Ok(price)
}

// Validate the wire format without duplicating the worker's price calculation.
fn is_price(text: &str) -> bool {
    let Some((dollars, cents)) = text.strip_prefix('$').and_then(|s| s.split_once('.')) else {
        return false;
    };
    !dollars.is_empty()
        && dollars.bytes().all(|b| b.is_ascii_digit())
        && cents.len() == 2
        && cents.bytes().all(|b| b.is_ascii_digit())
}

#[cfg(test)]
mod tests {
    use super::is_price;

    #[test]
    fn price_is_dollar_text_with_two_decimal_places() {
        for price in ["$0.00", "$12.50", "$120.00"] {
            assert!(is_price(price));
        }
        for price in ["", "$.00", "12.00", "$-1.00", "$12.0", "$12.00\n", "$12.xx"] {
            assert!(!is_price(price));
        }
    }
}
