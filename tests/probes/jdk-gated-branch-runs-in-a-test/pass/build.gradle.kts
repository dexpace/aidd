plugins {
    kotlin("jvm") version "2.1.0"
}

// A build script, not main sources: what it reads picks no runtime branch.
val buildJdk: String = System.getProperty("java.version")
