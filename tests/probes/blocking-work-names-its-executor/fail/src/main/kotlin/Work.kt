fun load() = CompletableFuture.supplyAsync { fetch() }
