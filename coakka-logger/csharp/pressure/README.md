# C# Logger Pressure

Use the [.NET 8 runtime and SDK 8 or later](../README.md).
The launcher installs `CoAkka.Logger` 1.2.3 from NuGet into a temporary `net8.0` project,
starts the logger with queue capacity `2`, verifies later writes are rejected,
then drains the accepted records and prints pressure counters.

```sh
bash run.sh coakka-logger csharp pressure
```

Expect `RecordTooLarge` for the separate 257-byte message with a 256-byte
limit. The next eight writes fit the message limit. Two enter the queue
and six return `false` before the reader starts. The final counters are
`emitted=2 delivered=2 dropped=6`. See [Program.cs](Program.cs).

Run the DEBUG check on its own Logger. In 1.2.3, `TryLog` returns true
with sequence zero and one drop. Nothing enters the queue. Start with
fresh counters for the burst, then check both admitted records in order.
