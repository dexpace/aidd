class Work {
    void run() {
        CompletableFuture.supplyAsync(this::load);
        CompletableFuture.runAsync(this::load);
        first.thenApplyAsync(this::parse);
        first.handleAsync(this::parse);
        first.whenCompleteAsync(this::note);
        first.applyToEitherAsync(second, this::parse);
        first.acceptEitherAsync(second, this::note);
        first.runAfterBothAsync(second, this::load);
        first.exceptionallyAsync(this::recover);
        first.completeAsync(this::load);
        items.parallelStream().forEach(this::note);
        items.stream().parallel().forEach(this::note);
    }
}
