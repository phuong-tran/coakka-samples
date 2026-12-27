# Read and verify Rust log records

Use CoAkka Logger from Rust to write a record, read it back and see what
happens when the reader falls behind. Both examples use the published
[`coakka-logger-rs` 1.2.1 source archive](https://github.com/phuong-tran/coakka-publish/tree/main/logger/rust/releases/1.2.1%2Bf50756ebff0d).
It includes Logger Core `1.2.1+f50756ebff0d`, ABI 10.
On Apple silicon the included library requires macOS 26.0 or later.

## Run the examples

Use a [Samples checkout](../../README.md), Rust with Cargo and a native
linker, Bash, tar, curl and either shasum or sha256sum. From the Samples
root, run

```sh
bash run.sh coakka-logger rust basic
bash run.sh coakka-logger rust pressure
```

- [Basic](basic/README.md) checks one INFO record and an empty queue after reading.
- [Pressure](pressure/README.md) distinguishes oversized messages, filtering
  and six full-queue refusals. It matches the two admitted records in order.

The scripts extract the archive and build a temporary Cargo project with
a path dependency on `coakka-logger-rs`. Keep the extracted tree available
while the program runs. The loader uses its build-time path. The scripts
remove the temporary project and build outputs on exit.

Dropping `Logger` calls stop and destroy. This Rust release exposes no
separate stop result. Delivery counts queue reads. For a service that keeps
running, [plan log output and shutdown](../../docs/coakka-logger/guides/ai-assisted-integration.md#run-a-long-lived-service).
