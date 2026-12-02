# Runtime JVM 3.3.1 build inputs

Verify the source inventory and use the qualified Runtime JAR as the native
input. The input JAR SHA-256 is `de34a82607d05d64d03f0b7e8c901b6c7a0c3098d60fe1d0e2f9afd37377a94e`.

```sh
shasum -a 256 -c SOURCE-MANIFEST.sha256
./gradlew --no-daemon \
  -PcoakkaNativeInputJar=/absolute/runtime-3.3.1.jar \
  -PcoakkaRuntimeJava8Home=/absolute/jdk8 \
  -PcoakkaRuntimeProguardJar=/absolute/proguard/lib/proguard.jar \
  assembleCentralBaseArtifacts
```

Use a Java 17 build toolchain, an Azul JDK 8 and ProGuard 7.10.0. See the [host requirements](JVM_COMPATIBILITY.md)
for application execution.
