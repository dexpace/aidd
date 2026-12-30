class BoundedTest {
    fun waits() {
        future.get(30, TimeUnit.SECONDS)
        check(latch.await(30, TimeUnit.SECONDS))
        thread.join(30_000)
    }
}
