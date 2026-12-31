suspend fun swallow() {
    runCatching { fetch() }
    try { fetch() } catch (e: Exception) { note(e) }
    try { fetch() } catch (cause: Throwable) { note(cause) }
    try { fetch() } catch (error: RuntimeException) { note(error) }
    try { fetch() } catch (ignored: IllegalStateException) { }
    try { fetch() } catch (_: Exception) { }
    try { fetch() } catch(failure1: Exception) { note(failure1) }
    try { fetch() } catch (@Suppress("TooGenericExceptionCaught") e: Exception) { note(e) }
}
