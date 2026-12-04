# Swift Runtime 3.3.2: First Run

Send one request to a Swift handler and print its reply.

**You need:** a [Samples checkout](../../../docs/coakka-runtime/getting-started.md#get-the-examples)
and a supported Swift installation: Apple Swift 6.2 on macOS, or Swift 6.0.3
on Linux/Windows x64. The package's language minimum is Swift 6.0.
Windows ARM64 alone remains preview.

## Run

From the Samples repository root:

~~~sh
cd coakka-runtime/swift/registry-basic
swift run --force-resolved-versions -c release CoAkkaFirstRun
~~~

Expected output:

~~~text
accepted-hello
~~~

Swift Package Manager resolves the exact 3.3.2 tag declared in
[Package.swift](Package.swift). No separate Core installation is needed.

### Windows x64

Install the Visual Studio 2022 x64 C++ tools and the Windows SDK, then install
[Swift for Windows](https://www.swift.org/install/windows/#previous-releases).
Use an x64 Visual Studio developer shell with the Swift toolchain and runtime
on `PATH`. The verified Swift 6.0.3 setup used Windows SDK 10.0.22621.0.

If an unpacked Swift toolchain reports `missing required module 'ucrt'`,
its module maps may be absent from the active Windows SDK. Use the Swift
installer for a standard setup. For an unpacked toolchain, set `SDKROOT` to
the Swift SDK directory ending in `Windows.sdk`. From PowerShell in the x64
developer environment and the sample directory, run the following. It maps
the files shipped with Swift into the compiler's view for this invocation.

~~~powershell
$ucrt = Join-Path $env:UniversalCRTSdkDir "Include\$env:UCRTVersion\ucrt"
$um = Join-Path $env:WindowsSdkDir "Include\$($env:WindowsSDKVersion.TrimEnd('\'))\um"
$vc = Join-Path $env:VCToolsInstallDir 'include'
$share = Join-Path $env:SDKROOT 'usr\share'

$maps = [ordered]@{}
$maps[(Join-Path $ucrt 'module.modulemap')] = 'ucrt.modulemap'
$maps[(Join-Path $um 'module.modulemap')] = 'winsdk.modulemap'
$maps[(Join-Path $vc 'module.modulemap')] = 'vcruntime.modulemap'
$maps[(Join-Path $vc 'vcruntime.apinotes')] = 'vcruntime.apinotes'
$roots = foreach ($target in $maps.Keys) {
    $source = Join-Path $share $maps[$target]
    @{
        type = 'file'
        name = $target.Replace('\', '/')
        'external-contents' = $source.Replace('\', '/')
    }
}

$overlay = New-TemporaryFile
try {
    $configuration = @{
        version = 0
        'case-sensitive' = $false
        'use-external-names' = $false
        roots = @($roots)
    }
    [IO.File]::WriteAllText($overlay.FullName, ($configuration | ConvertTo-Json -Depth 5))
    swift run --force-resolved-versions -c release -Xcc -ivfsoverlay -Xcc $overlay.FullName CoAkkaFirstRun
    if ($LASTEXITCODE -ne 0) { throw "Swift quickstart exited $LASTEXITCODE" }
} finally {
    Remove-Item -LiteralPath $overlay.FullName
}
~~~

### Linux and WSL2 toolchain libraries

Use a [Swift build for your Linux distribution](https://www.swift.org/install/linux/).
The Swift 6.0.3 build for Ubuntu 22.04 needs `libxml2.so.2` and its matching ICU
libraries. If a newer WSL2 distribution reports that `libxml2.so.2` is missing,
choose a matching toolchain or provide its compatible libraries for the Swift
command. For an existing directory of matching libraries, run this from the
sample directory.

~~~sh
LD_LIBRARY_PATH="/path/to/swift-compat-libs" \
  swift run --force-resolved-versions -c release CoAkkaFirstRun
~~~

### Linux ARM64 linker selection

If the linker reports a `LOAD segment with RWX permissions` on Raspberry Pi,
put `ld.lld` on `PATH` and use LLD for the Swift sample build.

~~~sh
swift run --force-resolved-versions -c release -Xswiftc -use-ld=lld CoAkkaFirstRun
~~~

## Read the code

Open [FirstRun.swift](Sources/CoAkkaFirstRun/FirstRun.swift). It starts a local
host, registers a handler, asks for work and checks its reply. It handles
throwing close and preserves both operation and cleanup failures.

When deploying an application, include its dynamic library and resource bundle.
This is a one-process example; use the [integration guide](../../../docs/coakka-runtime/guides/runtime-integration-guide.md)
and [use-case index](../../../docs/coakka-runtime/guides/examples-and-use-cases.md) for the next step.

[Platform requirements](../../../docs/coakka-runtime/reference/runtime-package-platform-evidence.md) ·
[Local-package evaluation](../../../docs/coakka-runtime/previews/README.md).
