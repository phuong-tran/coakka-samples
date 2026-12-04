# CoAkka Runtime framework sources 3.3.2

![CoAkka](https://raw.githubusercontent.com/phuong-tran/coakka-samples/main/docs/common/assets/brand/coakka-logo.png)

Use the existing Maven coordinates and set the version to `3.3.2`.

| App host | Maven dependency |
| --- | --- |
| Spring Boot | `io.github.phuong-tran.coakka:spring-boot-starter:3.3.2` |
| Quarkus JVM | `io.github.phuong-tran.coakka:quarkus-extension:3.3.2` |

The first two version components identify Core 3.3. The final `2` is
the second adapter revision on that Core generation. Check the
[current package ledger](https://github.com/phuong-tran/coakka-samples/blob/main/docs/common/current-packages.md)
for availability. See the [framework sample](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-runtime/scenarios/customer-crud/framework-registry).

Browse [CoAkka Samples](https://github.com/phuong-tran/coakka-samples) and
the [Runtime benchmark page](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-runtime/benchmark/README.md).
For HTTP servers and clients in Java or Kotlin, see
[CoAkka HTTP Runtime for JVM](https://github.com/phuong-tran/coakka-publish/tree/main/coakka-http-runtime/jvm).

## Build the adapters

The Spring Boot starter and Quarkus extension use Runtime JVM `3.3.2` and
Java 17 or later. The Runtime JAR supplies Core generation `3.3`, build
`16bdd692faf918d1a959c073ad20318392659f4b`, ABI `1`.
The SHA-256 of the selected Runtime JAR is
`7e836b46ad117f661ba9a7bb60f571e0f67b76f55888a8a82b3e746aafba7555`.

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
