# C# Runtime 3.4.1: First Run

Send one request to a C# handler and print its reply.

Install the .NET 8 runtime and SDK 8 or later. Use a
[Samples checkout](../../../docs/coakka-runtime/getting-started.md#get-the-examples).
The project uses CoAkka.Runtime 3.4.1 from NuGet.

## Run

Check `dotnet --list-runtimes` for `Microsoft.NETCore.App 8.0.x`.
The project targets `net8.0` even when a newer SDK builds it.
From the Samples root, run `bash run.sh coakka-runtime csharp` or
use the .NET CLI in a shell or PowerShell.

~~~sh
dotnet run --project coakka-runtime/csharp/registry-basic/CoAkkaRuntimeFirstRun.csproj
~~~

Expect this reply.

~~~text
accepted-hello
~~~

The app exits after closing Runtime. No separate service or Core build is
needed for this local example. Continue with the
[Stock API](../../scenarios/stock-api-csharp/README.md) to call the worker
from an HTTP route and read the log records.

## Read the code

Open [Program.cs](Program.cs). It starts a local host with await-using,
registers a text handler, sends a request and prints the result. Await-using
closes the host when the application ends.

[Choose a use case](../../../docs/coakka-runtime/guides/examples-and-use-cases.md) ·
[Add Runtime to an application](../../../docs/coakka-runtime/guides/runtime-integration-guide.md) ·
[Local-feed evaluation](../../../docs/coakka-runtime/previews/README.md).
