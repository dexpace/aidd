suspend fun handled() {
    try { fetch() } catch (e: IOException) { note(e) }
    try { fetch() } catch (e: CancellationException) { throw e }
    try { fetch() } catch (e: HttpException) { note(e) }
}
