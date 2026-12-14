# JVM, Spring Boot and Quarkus Runtime 3.4.1 on Maven Central

Version 3.4.1 uses Core 3.4, build `2af7d7bbff82400ef7a4193ea74e764c67c8e5e8`, and C ABI 1.
Core preserves the original deadline across eligible failover and
isolates late replies to the expired stream on multiplexed TCP.

| Maven Central coordinate | Published JAR SHA-256 |
| --- | --- |
| [`io.github.phuong-tran.coakka:runtime:3.4.1`](https://central.sonatype.com/artifact/io.github.phuong-tran.coakka/runtime/3.4.1) | `4edfcc0a35ba8d1a97a159475ccf3aff9d5c412831eaa180016b7cb3c0b39c34` |
| [`io.github.phuong-tran.coakka:spring-boot-starter:3.4.1`](https://central.sonatype.com/artifact/io.github.phuong-tran.coakka/spring-boot-starter/3.4.1) | `f9d282d2297ee84ff761aed219d4cc2758d80a9a7287caa55b79b6f498c55c1e` |
| [`io.github.phuong-tran.coakka:quarkus-extension:3.4.1`](https://central.sonatype.com/artifact/io.github.phuong-tran.coakka/quarkus-extension/3.4.1) | `a0d20ffb96edf1a6f770122828831e93ec282056d88393564021916a7ebe483a` |

## Install and verify

The Runtime JAR supports Java 8 or later. The Spring Boot and Quarkus
samples use Java 17. Keep the adapter and any explicit Runtime
dependency on the same connector version.

The three published JARs were installed from Maven Central and checked
against the qualified distribution. Request/reply and shutdown ran
through the installed packages with the mapped Core image verified.

[JVM first run](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-runtime/jvm/registry-basic) ·
[Spring Boot and Quarkus samples](https://github.com/phuong-tran/coakka-samples/tree/main/coakka-runtime/scenarios/customer-crud/framework-registry) ·
[JVM source](https://github.com/phuong-tran/coakka-samples/tree/runtime-jvm-3.4.1/source-mirrors/runtime-jvm/3.4.1) ·
[Adapter source](https://github.com/phuong-tran/coakka-samples/tree/framework-adapters-3.4.1/source-mirrors/framework-adapters/3.4.1)
