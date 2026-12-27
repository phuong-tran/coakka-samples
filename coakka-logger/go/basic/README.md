# Read one CoAkka Logger record in Go

[main.go](main.go) starts Logger, writes one INFO record and calls
`AwaitNext(1000)` to wait up to 1,000 ms for it. The program checks the
sequence returned by `Info`, the level, category and message, then reads
the counters and checks that the queue is empty.

## Run

Use Bash, Go 1.18 or newer and a C compiler for cgo on a
[supported platform](../README.md#use-the-module-in-your-application).
[run.sh](run.sh) pins `github.com/phuong-tran/coakka-logger-go@v1.2.6`
in a temporary module. From the Samples root, run

```sh
bash run.sh coakka-logger go basic
```

From this directory, use `bash run.sh`.

## Expected output

```text
coakka_logger_info abi=10 version=1.2.1 git=f50756ebff0d
coakka_logger_record sequence=1 level=info category=samples.logger.go.basic message={"event":"hello","language":"go"}
coakka_logger_stats emitted=1 delivered=1 dropped=0
```

On Linux, expect `git=unknown` on the first line. The [release notes](https://github.com/phuong-tran/coakka-logger-go/blob/v1.2.6/RELEASE_NOTES.md)
identify the packaged generation. A filtered write, a timeout or an
unexpected record or counter fails the run. After startup, `run` defers
`Close` so that even a failed check releases Logger. A close error also
causes a nonzero exit.

[Fill the queue](../pressure/README.md) · [Go Logger samples](../README.md)
