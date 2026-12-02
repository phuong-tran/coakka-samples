# Runtime JVM 3.3.1 release qualification

The Maven coordinate is `io.github.phuong-tran.coakka:runtime:3.3.1`. Its main JAR embeds
Core 3.3 build `16bdd692faf918d1a959c073ad20318392659f4b`, ABI 1. The JAR SHA-256 is `de34a82607d05d64d03f0b7e8c901b6c7a0c3098d60fe1d0e2f9afd37377a94e`.

All five native pairs include TLS/mTLS, File Lane and Stream Lane.
Installed Java consumers verify the loaded images before exercising the
runtime. Java 8 is the managed floor. Native Windows ARM64 uses JDK 11
or newer. See [the compatibility table](JVM_COMPATIBILITY.md).
