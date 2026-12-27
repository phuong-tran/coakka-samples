# Tauri Runtime Samples

Start with the [Tauri 3.4.2 command](registry-basic/README.md). Cargo
installs the adapter, the Rust connector and its Core 3.4 library.
The [desktop guide](https://github.com/phuong-tran/coakka-runtime-tauri/blob/v3.4.2/README.md#webview-commands)
shows how to expose a command to an authorized Tauri 2 WebView.

For the original [3.4.1 source checkout](https://github.com/phuong-tran/coakka-runtime-tauri/tree/781a10752734d51f318043ee39529c727a48009d),
[migrate both path dependencies together](https://github.com/phuong-tran/coakka-runtime-tauri/blob/v3.4.2/README.md#upgrade-or-migrate).

## Legacy archive examples

Both samples use the Tauri Intents 3.3.2 aggregate with Core 3.3.
The command and WebView evidence for this aggregate covers macOS ARM64.

- [Intent command](intent-command/README.md) exercises typed request/reply and
  deadletter from the terminal.
- [Desktop intent](desktop-intent/README.md) runs the app-owned WebView
  command, admission policy and joined shutdown.

The [3.3.2 download guide](../../docs/coakka-runtime/releases/2026-12-04-tauri-runtime-3.3.2-source.md)
records the archive pin and toolchain scope. See the
[manifest locations](../../docs/coakka-runtime/releases/2026-12-04-tauri-runtime-3.3.2-source.md#manifest-locations)
to verify the extracted package and its Core pin.

```text
WebView intent -> app-owned authorized async command -> dispatcher -> Core target
```

The WebView never owns native handles, transport/engine selection or Core
capability/default probes. The application owns UI permissions, bounded
blocking execution and joined shutdown; the connector projects typed values
and Core-issued outcomes. AUTO/MULTIPLEX remain Core's normal defaults.

Command-only evidence does not prove WebView scheduling, window destruction,
browser-process retirement, background progress or desktop performance. Use
[AI-Assisted Integration](../../docs/coakka-runtime/guides/ai-assisted-integration.md) before another
feature and keep the selected package version consistent across the application.
