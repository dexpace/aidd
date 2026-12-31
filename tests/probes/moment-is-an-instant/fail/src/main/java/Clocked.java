class Clocked {
    LocalDateTime opened;
    Instant now = Instant.now();
    LocalDate day = LocalDate.now(ZoneId.of("Europe/Berlin"));
    ZonedDateTime there = ZonedDateTime.now(zone);
    Instant fixed = Instant.now(clock);
    Date date = new Date();
    long start = System.currentTimeMillis();
}
