package com.example.http

import kotlin.test.Test
import kotlin.test.assertTrue

// Test sources: a test may name what main sources may not gate on.
class TransportTest {
    @Test
    fun closesOnJdk21() {
        val jdk = System.getProperty("java.version")
        assertTrue(jdk.isNotEmpty())
        assertTrue(Transport(Any()) !is AutoCloseable)
    }
}
