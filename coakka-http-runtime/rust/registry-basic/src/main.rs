use coakka_http_runtime::{Event, Response, Service};
use std::time::Duration;

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let mut service = Service::builder()
        .listen("127.0.0.1:8080")
        .get_without_request("/hello", || Response::text("hello\n"))
        .start()?;
    println!("GET http://127.0.0.1:{}/hello", service.port()?);
    // A response can still be in flight. Keep serving until terminal, cancellation or idle.
    while let Event::Responded = service.serve_once(Duration::from_secs(10))? {
        service.begin_drain()?;
    }
    service.close()?;
    println!("closed");
    Ok(())
}
