# Runtime JVM 3.3.2 build inputs

Verify the source inventory and use the qualified Runtime JAR as the native
input. The input JAR SHA-256 is `7e836b46ad117f661ba9a7bb60f571e0f67b76f55888a8a82b3e746aafba7555`.

```sh
shasum -a 256 -c SOURCE-MANIFEST.sha256
./gradlew --no-daemon \
  -PcoakkaNativeInputJar=/absolute/runtime-3.3.2.jar \
  -PcoakkaRuntimeJava8Home=/absolute/jdk8 \
  -PcoakkaRuntimeProguardJar=/absolute/proguard/lib/proguard.jar \
  assembleCentralBaseArtifacts
```

Use a Java 17 build toolchain, an Azul JDK 8 and ProGuard 7.10.0. See the [host requirements](JVM_COMPATIBILITY.md)
for application execution.
