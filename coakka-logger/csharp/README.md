# C# Logger Samples

Use the .NET 8 runtime and SDK 8 or later for these `net8.0` samples.
Check `dotnet --list-runtimes` for `Microsoft.NETCore.App 8.0.x`.
The [NuGet record](../../docs/coakka-runtime/releases/2026-08-17-dotnet-nuget-app-host-baseline.md)
covers `CoAkka.Logger` 1.2.3 on .NET 8, 9 and 10 with native generation
`1.2.1+f50756ebff0d`. See the [C# Stock API](../../coakka-runtime/scenarios/stock-api-csharp/README.md)
for queue recovery during HTTP requests.

Run both examples from the Samples root.

```sh
bash run.sh coakka-logger csharp basic
bash run.sh coakka-logger csharp pressure
```
