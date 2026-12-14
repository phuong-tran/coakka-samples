# CoAkka Runtime framework sources 3.4.1

![CoAkka](https://raw.githubusercontent.com/phuong-tran/coakka-samples/main/docs/common/assets/brand/coakka-logo.png)

**Your work. Your language. Connected.**

Use CoAkka Runtime inside a Spring Boot or Quarkus JVM app to register named handlers and exchange messages with other languages.

[CoAkka Portal](https://coakka.io) · [Technical support](mailto:support@coakka.io) · [General inquiries](mailto:contact@coakka.io)

| App host | Maven dependency |
| --- | --- |
| Spring Boot | `io.github.phuong-tran.coakka:spring-boot-starter:3.4.1` |
| Quarkus JVM | `io.github.phuong-tran.coakka:quarkus-extension:3.4.1` |

The first two version components identify Core 3.4. The final `1` is
the first adapter revision on that Core generation. Check the
[current package ledger](https://github.com/phuong-tran/coakka-samples/blob/main/docs/common/current-packages.md)
for availability. See the [framework sample](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-runtime/scenarios/customer-crud/framework-registry).

Browse [CoAkka Samples](https://github.com/phuong-tran/coakka-samples) and
the [Runtime benchmark page](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-runtime/benchmark/README.md).
For HTTP servers and clients in Java or Kotlin, see
[CoAkka HTTP Runtime for JVM](https://github.com/phuong-tran/coakka-publish/tree/main/coakka-http-runtime/jvm).

## Build the adapters

The Spring Boot starter and Quarkus extension use Runtime JVM `3.4.1` and
Java 17 or later. The Runtime JAR supplies Core generation `3.4`, build
`2af7d7bbff82400ef7a4193ea74e764c67c8e5e8`, ABI `1`.
The SHA-256 of the selected Runtime JAR is
`4edfcc0a35ba8d1a97a159475ccf3aff9d5c412831eaa180016b7cb3c0b39c34`.

Use Java 17, Python 3.11 or later, and the reviewed ProGuard 7.10
distribution. Point Gradle at the candidate Maven repository containing the
selected Runtime JAR and its metadata. The build checks the JAR digest before
compiling either adapter.

```sh
shasum -a 256 -c SOURCE-MANIFEST.sha256
./gradlew --no-daemon --max-workers=1 \
  -PcoakkaRuntimeRepository=/path/to/candidate-maven \
  -PcoakkaProguardJar=/path/to/proguard/lib/proguard.jar \
  -PcoakkaJava17Home=/path/to/jdk17 \
  :spring-boot-starter:build :quarkus-extension:build
```

Each module writes its release JAR under `build/distribution/`. The
`coakkaFrameworkBuildRoot` Gradle property redirects build outputs.
