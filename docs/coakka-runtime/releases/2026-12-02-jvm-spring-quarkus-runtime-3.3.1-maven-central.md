# JVM, Spring Boot and Quarkus 3.3.1 on Maven Central

Released on 2026-12-02. The existing Java and Kotlin connector and both
framework adapters use Core 3.3 build `16bdd692faf918d1a959c073ad20318392659f4b`, ABI 1.
All five native pairs include TCP with TLS/mTLS, File Lane and Stream Lane.

| Maven artifact in `io.github.phuong-tran.coakka` | Minimum JVM | Main JAR SHA-256 |
| --- | --- | --- |
| [runtime](https://central.sonatype.com/artifact/io.github.phuong-tran.coakka/runtime/3.3.1) | Java 8 | `de34a82607d05d64d03f0b7e8c901b6c7a0c3098d60fe1d0e2f9afd37377a94e` |
| [spring-boot-starter](https://central.sonatype.com/artifact/io.github.phuong-tran.coakka/spring-boot-starter/3.3.1) | Java 17 | `2a73cfc737a5392f6371cf4c4e52bb1e06b40133e75a50feed6dc312e642b5aa` |
| [quarkus-extension](https://central.sonatype.com/artifact/io.github.phuong-tran.coakka/quarkus-extension/3.3.1) | Java 17 | `82ee46655a141ac41d87939c2d12d787b558c49bede4d13dbb42e4554e13a310` |

Use the same Maven coordinate and set the version to `3.3.1`. Framework
applications manage their own Spring Boot or Quarkus version. Linux requires
glibc 2.36 or newer. For the native Windows ARM64 target use JDK 11 or newer.

The public artifacts, detached signatures and checksum files match the sealed
release bundle. The Java 8 consumer passed using published Gradle and Maven
POM metadata. The Spring Boot and Quarkus applications resolved the published
packages and returned their expected replies on Java 17.

[Java and Kotlin examples](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-runtime/jvm/registry-basic) · [Framework examples](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-runtime/scenarios/customer-crud/framework-registry) · [JVM source tag](https://github.com/phuong-tran/coakka-samples/tree/runtime-jvm-3.3.1/source-mirrors/runtime-jvm/3.3.1) · [Framework source tag](https://github.com/phuong-tran/coakka-samples/tree/framework-adapters-3.3.1/source-mirrors/framework-adapters/3.3.1)
