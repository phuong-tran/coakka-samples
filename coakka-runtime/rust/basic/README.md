# Rust Runtime Basic

For a new project, start with the [Rust 3.4.2 request and reply on crates.io](../registry-basic/README.md).
This example preserves the 3.3.2 source distribution.

Download the archive and SHA-256 from the [3.3.2 release record](../../../docs/coakka-runtime/releases/2026-12-03-rust-runtime-3.3.2-source.md).

This standalone Cargo app consumes the exact Rust 3.3.2 source archive with
Core 3.3. The basic runner covers macOS ARM64, Linux ARM64 and Windows x64.
Choose the [3.3.2 archive and toolchain](../../../docs/coakka-runtime/releases/2026-12-03-rust-runtime-3.3.2-source.md),
then run from the Samples root:

```sh
bash run.sh coakka-runtime rust basic
```

The app registers `samples.customer.store`, asks it to create Ada, then checks
the typed route-miss result for `samples.customer.missing`. Both asks retain
their two-second deadline. Core supplies effective settings; no queue/CPU/
connection/monitor tuning or native override is required in application code.

Expected output includes the running Core identity and typed results:

```text
runtime=3.3 git=16bdd692faf918d1a959c073ad20318392659f4b abi=1 cpu_policy=0 connection_mode=3 monitor=false delivery=2/2
response={"customer":"Ada"} deadletter=2 original=samples.customer.missing pending=0
CoAkka Rust sample ok
```

Those numbers are printed from Core snapshots, not a connector-owned default
table. Deadletter matching uses its typed variant, exact reason number and
original target; it does not classify diagnostic strings.

RAII retires the host on normal return, `?` and app unwind. The callback owns
no reference back to the host. Run the resulting installed executable without
Python, Cargo, build environment variables or source trees; move the complete
installed directory rather than the executable alone. Keep its exact native
image, manifest and legal files.
