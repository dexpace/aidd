class Lookup {
    Optional<User> find(Map<String, User> users, String id) {
        return Optional.ofNullable(users.get(id));
    }

    public Optional<List<User>> all() {
        Optional<List<User>> found = query();
        return found;
    }

    String label(User user) {
        return name(user).orElse("none") + alias(user).orElseGet(this::load);
    }
}
