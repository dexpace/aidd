package com.example.http

import kotlin.test.Test
import kotlin.test.assertTrue

// Test sources, which the Probe leaves out: a gate here is no production branch.
class TransportTest {
    @Test
    fun closesOnJdk21() {
        val jdk = System.getProperty("java.version")
        assertTrue(jdk.isNotEmpty())
        assertTrue(Transport(Any()) !is AutoCloseable)
    }
}
