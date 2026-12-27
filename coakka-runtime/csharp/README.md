# C# Runtime samples

Use the [3.4.1 first run](registry-basic/README.md) and see the
[package ledger](../../docs/common/current-packages.md) for registry availability.

From the Samples root, run `bash run.sh coakka-runtime csharp` for
`accepted-hello` or use the .NET CLI below. Install the .NET 8 runtime
and SDK 8 or later. To add HTTP and Logger, run the
[Stock API](../scenarios/stock-api-csharp/README.md).

```sh
dotnet run --project coakka-runtime/csharp/registry-basic/CoAkkaRuntimeFirstRun.csproj
```

The 3.4.1 package includes Core 3.4. Migrate and recompile 2.x
applications when adopting the 3.x managed API.

## Local-feed qualification

The separate `basic` runner verifies an exact local package/catalog. Use the
[admitted candidate guide](../../docs/coakka-runtime/previews/3.0.0/runtime-csharp-candidate.md) for the
standard .NET8/C#12/ILLink build and matching-host scope.

```sh
bash run.sh coakka-runtime csharp basic
```

Set the explicit candidate/work/cache roots in the guide first. The basic
example starts one host, registers a text handler, sends an ask, observes a
matched route miss and awaits asynchronous disposal after success or failure. No application
queue/transport/capability default is guessed; the package projects Core truth.
Keep ASP.NET Core/HTTP at the external edge and application business policy
above the runtime. File/Stream and other integrations require the exact package
API and their separate ownership/evidence, not translated identifiers.
