plugins {
    kotlin("jvm") version "2.3.10"
    application
}

repositories {
    mavenCentral()
}

dependencies {
    implementation("io.github.phuong-tran.coakka:runtime:3.3.2")
}

kotlin {
    jvmToolchain(17)
}

application {
    mainClass.set("InferenceClientKt")
}
