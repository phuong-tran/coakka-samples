# C# Logger Basic

Use the [.NET 8 runtime and SDK 8 or later](../README.md).
The launcher installs `CoAkka.Logger` 1.2.3 from NuGet into a temporary `net8.0` console
project, emits one record, drains it, and prints logger counters.

```sh
bash run.sh coakka-logger csharp basic
```

Expect `emitted=1 delivered=1 dropped=0`. Next, try the [Stock API](../../../coakka-runtime/scenarios/stock-api-csharp/README.md).
