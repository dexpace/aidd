class Quiet {
    void run() {
        first.thenApply(this::parse);
        client.sendAsync(request, handler);
        items.stream().forEach(this::note);
    }
}
