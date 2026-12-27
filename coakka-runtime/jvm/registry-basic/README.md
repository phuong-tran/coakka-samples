# JVM Runtime 3.4.1: First Run

Choose Kotlin or Java. Both examples ask a local handler for a reply using
`io.github.phuong-tran.coakka:runtime:3.4.1` from Maven Central.

Use JDK 17 and a [Samples checkout](../../../docs/coakka-runtime/getting-started.md#get-the-examples).
Run the commands below from its root. The launcher uses the included Gradle
wrapper and the [standalone project](build.gradle.kts).

## Kotlin

~~~sh
bash run.sh coakka-runtime kotlin
~~~

The Gradle `run` task prints this reply.

~~~text
coakka_runtime_response payload=hello-runtime-jvm
~~~

Read [Main.kt](../basic/src/main/kotlin/coakka/samples/runtime/jvm/basic/Main.kt).
The application starts a local Runtime in a `use` block, registers a handler,
asks for work and closes when the block ends.

## Java

~~~sh
bash run.sh coakka-runtime java
~~~

The Gradle `runJava` task prints this reply.

~~~text
coakka_runtime_response payload=hello-runtime-java
~~~

Read [Main.java](../java-basic/src/main/java/coakka/samples/runtime/jvm/javabasic/Main.java).
It registers a text handler, sends a request, checks the reply and awaits
shutdown while preserving operation and close failures.

## Windows and application requirements

For direct Gradle runs on macOS or Linux, choose the matching task.

~~~sh
./gradlew -p coakka-runtime/jvm/registry-basic runJava
./gradlew -p coakka-runtime/jvm/registry-basic run
~~~

In Windows PowerShell, use the batch wrapper. Use an ARM64 JDK on native Windows ARM64.

~~~powershell
.\gradlew.bat -p coakka-runtime/jvm/registry-basic runJava
.\gradlew.bat -p coakka-runtime/jvm/registry-basic run
~~~

The sample build uses JDK 17. The plain Runtime library retains Java 8
compatibility, with ARM64 JDK 11 or later required on native Windows ARM64.
A separate Core installation is not needed.

## Native cache on an existing workstation

If the loader reports `native module cache is full`, set
`COAKKA_SAMPLE_WORK_ROOT` to a private, writable absolute directory before
running either command. The sample uses that directory for build output
and the native cache. On POSIX, give a precreated directory mode `0700`.

## Continue

- Add an HTTP route and read Logger records in the [Java](../../scenarios/stock-api-java/README.md) or [Kotlin](../../scenarios/stock-api-kotlin/README.md) Stock API.
- [Run a Spring Boot or Quarkus customer application](../../scenarios/customer-crud/framework-registry/README.md).
- [Choose another use case](../../../docs/coakka-runtime/guides/examples-and-use-cases.md).
- [Integrate Runtime in an application](../../../docs/coakka-runtime/guides/runtime-integration-guide.md).

`bash run.sh coakka-runtime jvm` selects the same Kotlin first run. Both
language commands also accept `registry-basic` explicitly. The separate
`jvm basic`, `jvm java-basic`, `jvm deadletter` and `jvm java-deadletter`
commands require [private candidate inputs](../../../docs/coakka-runtime/previews/3.0.0/runtime-jvm-candidate.md).

## Upgrade to CoAkka Runtime 3.4.1

Change the Runtime dependency to `io.github.phuong-tran.coakka:runtime:3.4.1` and run the same example.
