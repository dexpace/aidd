package com.example.http

// The root module's main sources, in Kotlin.
class Transport(private val client: Any) {
    fun close() {
        (client as? AutoCloseable)?.close()
    }

    fun closeChecked() {
        if (client is AutoCloseable) client.close()
    }

    fun closeQualified() {
        if (client is java.lang.AutoCloseable) client.close()
    }

    fun closeOnJdk21() {
        if (Runtime.version().feature() >= 21) {
            (client as AutoCloseable).close()
        }
    }

    val jdk: String = System.getProperty("java.version")
}
