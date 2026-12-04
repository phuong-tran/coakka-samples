# Runtime JVM host compatibility

The managed library targets Java 8. Native Windows ARM64 needs an ARM64
JVM. Select a supported host by architecture and check the package
qualification record for the JDK that executed each native pair.

The Runtime 3.3.2 package pairs its desktop native images with Core 3.3
build `16bdd692faf918d1a959c073ad20318392659f4b`, ABI 1. Consult the [release qualification](RELEASE.md)
for the platform and evidence scope.

| Platform | Verified minimum |
| --- | --- |
| macOS ARM64 | macOS 13, Java 8 |
| Linux ARM64 / x64 | glibc 2.36, Java 8 |
| Windows x64 | Java 8 with an ASCII native cache path |
| Windows ARM64 | Native JDK 11, focused correctness |

## Independent Evidence Axes

JVM version, OS version, CPU architecture, native pair and shrunk JAR identity
are separate axes. A successful Java8 Mac run does not certify another target;
a newer build JVM does not prove consumer execution. Historical public
Java11/17/21/25/latest-feature results belong to their released artifact, not
automatically to 3.3.2. Qualification uses the exact package, native loading
policy and ordinary diagnostics for each advertised JVM/platform pair.

The main artifact keeps one Java8-compatible surface. Higher-JVM facilities
may be optional only when a concrete capability needs them and ownership,
lifecycle, memory and performance evidence supports that boundary. Do not
select implementations implicitly by reflection or JVM number. No virtual-thread
or FFM extension is certified by these candidate tests.

## Native And Shrinker Boundary

The bridge registers a fixed private surface at load. The connector does not
use reflection, a separate implementation binding dependency or a second native
policy engine. Pair integrity and callback lifetimes remain required under
shrink/obfuscation. Narrow keep rules retain necessary lookup names; keeping
the whole package is not an acceptable shrink test.

Run the installed package against Runtime, File and Stream lifecycle cases
on each qualified host. Scoped native memory and race evidence remains
separate from wrapper and callback collection.

Framework adapters retain their owning framework's minimum and lifecycle law.
Java8 connector qualification does not certify Spring/Quarkus or raise/lower
their baseline. Promotion must reconcile those consumers, minimum OS/wider
targets, legal/signing and coordinated downstream evidence.
