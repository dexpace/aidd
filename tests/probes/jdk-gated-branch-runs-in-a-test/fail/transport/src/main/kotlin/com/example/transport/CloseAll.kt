package com.example.transport

// A submodule's main sources, in Kotlin.
fun closeAll(clients: List<Any>) = clients.filterIsInstance<AutoCloseable>().forEach { it.close() }
