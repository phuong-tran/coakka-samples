# Exercise bounded Runtime admission in C

The [native launcher](../README.md#run-the-c-and-c-examples) verifies the
Core 3.4 archive and builds the C example against the installed SDK.
From the root of the Samples checkout, run

```sh
bash run.sh coakka-runtime native pressure
```

Expect output in this form.

```text
coakka_runtime_info abi=1 version=3.4 git=2af7d7bbff82400ef7a4193ea74e764c67c8e5e8 language=c
coakka_runtime_pressure attempts=64 delivered=<n> rejected=<n> capacity=2 highWatermark=<n> language=c
coakka_runtime_stats generation=1 routes=1 queueRejected=<n> deadletters=<n> language=c
```

The [C program](main.c) sets `queue_capacity` to 2 and `strict_no_drop`
to 1. The counts marked `<n>` vary with scheduling. The program checks
that deliveries and rejections account for all 64 attempts, that the
queue stays within capacity and that rejections produce deadletters.
