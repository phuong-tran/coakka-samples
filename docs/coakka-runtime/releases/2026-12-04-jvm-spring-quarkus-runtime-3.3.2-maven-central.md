# JVM, Spring Boot and Quarkus 3.3.2 on Maven Central

Released on 2026-12-04. This is the second JVM and framework revision on
Core 3.3 build `16bdd692faf918d1a959c073ad20318392659f4b`, ABI 1. This revision
adds package READMEs, updated contact details and the CoAkka Portal link.

| Maven artifact in `io.github.phuong-tran.coakka` | Minimum JVM | Main JAR SHA-256 |
| --- | --- | --- |
| [runtime](https://central.sonatype.com/artifact/io.github.phuong-tran.coakka/runtime/3.3.2) | Java 8 | `7e836b46ad117f661ba9a7bb60f571e0f67b76f55888a8a82b3e746aafba7555` |
| [spring-boot-starter](https://central.sonatype.com/artifact/io.github.phuong-tran.coakka/spring-boot-starter/3.3.2) | Java 17 | `e1ba2caf9be51e3782a473f71ce32094218aba42e7bdb54a8d20ec7e8ed2803f` |
| [quarkus-extension](https://central.sonatype.com/artifact/io.github.phuong-tran.coakka/quarkus-extension/3.3.2) | Java 17 | `d2db95ae9e51f3840823e4a78aa46bf9bee835bf9c1b19e576a6ec4a9d1913e3` |

Use the existing Maven coordinates with version `3.3.2`. The Spring Boot and
Quarkus packages depend on `runtime:3.3.2`. Linux requires glibc 2.36 or newer,
and native Windows ARM64 requires JDK 11 or newer.

The main JAR bytecode and five native Core/JNI pairs match 3.3.1. The installed
3.3.2 verification covered Java 8, macOS 13, glibc 2.36 and native Windows ARM64
with JDK 11. Spring Boot and Quarkus consumers resolved the exact packages
and were exercised on Java 17. All three signed Maven artifact sets were
downloaded from Maven Central and checked against the release bundle.

- [Installation and configuration](https://github.com/phuong-tran/coakka-publish/blob/main/coakka-runtime/jvm/README.md)
- [Java and Kotlin examples](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-runtime/jvm/registry-basic)
- [Framework examples](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-runtime/scenarios/customer-crud/framework-registry)
- [JVM source tag](https://github.com/phuong-tran/coakka-samples/tree/runtime-jvm-3.3.2/source-mirrors/runtime-jvm/3.3.2)
- [Framework source tag](https://github.com/phuong-tran/coakka-samples/tree/framework-adapters-3.3.2/source-mirrors/framework-adapters/3.3.2)
- [CoAkka Portal](https://coakka.io) · [Support](mailto:support@coakka.io) · [Contact](mailto:contact@coakka.io)
