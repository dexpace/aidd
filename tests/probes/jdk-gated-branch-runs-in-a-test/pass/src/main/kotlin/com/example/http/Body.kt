package com.example.http

import java.io.Closeable
import java.io.InputStream

// Main sources that name nothing the Probe looks for: Closeable is not the type HttpClient
// implements from JDK 21, and no property here is a version.
class Body(private val stream: InputStream) : Closeable {
    override fun close() = stream.close()

    val agent: String = "probe (" + System.getProperty("java.vendor") + ")"
    val home: String = System.getProperty("java.home")
    val cores: Int = Runtime.getRuntime().availableProcessors()
}
