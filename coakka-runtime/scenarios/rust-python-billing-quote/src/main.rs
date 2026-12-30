use billing_quote::{ask_quote, start_checkout, QuoteError, TARGET};
use coakka_runtime::RuntimeHost;
use std::io::{self, BufRead, Write};
use std::process::ExitCode;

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
    match ask_quote(client, target, quantity, sequence) {
        Ok(price) => Ok(format!("{target} quantity={quantity} reply={price}")),
        Err(QuoteError::Deadletter {
            target,
            reason,
            attempts,
        }) => Err(format!(
            "deadletter target={target} reason={reason} attempts={attempts}"
        )),
        Err(QuoteError::Timeout) => Err(format!("timeout target={target}")),
        Err(QuoteError::InvalidReply) => Err(format!("invalid reply from {target}")),
        Err(QuoteError::Runtime(error)) => Err(format!("request error: {error}")),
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
