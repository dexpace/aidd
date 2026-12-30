class Lookup {
    Optional<User> find(Map<String, User> users, String id) {
        return Optional.ofNullable(users.get(id));
    }

    public Optional<List<User>> all() {
        Optional<List<User>> found = query();
        return found;
    }

    private final Supplier<Optional<String>> source = this::find;
    private static final Function<String, Optional<User>> PARSE = User::parse;

    private Map<String, User> index(Function<String, Optional<User>> parse) {
        return Map.of();
    }

    String label(User user) {
        return name(user).orElse("none") + alias(user).orElseGet(this::load);
    }
}
