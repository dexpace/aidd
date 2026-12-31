class PoolTest {
    void waits() throws Exception {
        latch.await();
        TimeUnit.SECONDS.sleep(1);
    }
}
