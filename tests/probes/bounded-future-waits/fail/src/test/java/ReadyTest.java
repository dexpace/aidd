class ReadyTest {
    void waits() throws Exception {
        ready.await();
        MILLISECONDS.sleep(50);
        TimeUnit.MINUTES.sleep(1);
        Awaitility.await().pollInSameThread().until(() -> future.get() == 1);
    }
}
