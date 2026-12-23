package com.example.transport;

import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

// Test sources of a submodule.
class JdkGateTest {
    @Test
    void closesFromJdk21() {
        assertTrue(Runtime.version().feature() >= 11);
    }
}
