use coakka_runtime::{ConnectorStartSpec, DeliveryHint, PayloadIdentity, RouteSpec, RuntimeHost};
use std::time::Duration;

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let mut spec = ConnectorStartSpec::new("hello", "local");
    spec.routes
        .push(RouteSpec::single_local("greeting", "127.0.0.1", 19191));
    let host = RuntimeHost::start(spec)?;
    host.register_handler("greeting", |request| {
        RuntimeHost::make_json_reply_from_request_identity(
            &request,
            "greeting",
            r#"{"message":"hello"}"#,
        )
        .ok()
    })?;
    let reply = host.ask_json(
        "caller",
        "greeting",
        "{}",
        PayloadIdentity::json("greeting.request", 1),
        Duration::from_secs(2),
        "hello",
        DeliveryHint::RequireLocal,
    )?;
    println!("{}", reply.payload_utf8());
    drop(host);
    Ok(())
}
