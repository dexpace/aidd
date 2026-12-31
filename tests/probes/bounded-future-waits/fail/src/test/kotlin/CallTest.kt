class CallTest {
    fun waits() {
        future.get()
        thread.join()
        Thread.sleep(50)
    }
}
