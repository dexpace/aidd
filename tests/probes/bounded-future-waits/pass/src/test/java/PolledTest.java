class PolledTest {
    void waits() {
        Awaitility.await().atMost(30, SECONDS).until(() -> done);
        Awaitility.with().pollInterval(interval).await().until(() -> done);
        clock.sleep(Duration.ofSeconds(1));
        verify(sleeper).sleep(any());
    }
}
