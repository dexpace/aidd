class User {
    Optional<String> name;
    private Optional<String> alias = Optional.empty();
    Optional<List<String>> tags;
    final Optional<Map<String, List<Tag>>> index2;
    List<Optional<String>> parts;
    Map<String, Optional<Tag>> byName;

    void rename(Optional<String> to, int times) {}

    void retag(int times, Optional<List<String>> to) {}

    String label() {
        return find().orElse(load());
    }

    Tag tag() {
        return first().orElse(new Tag());
    }
}
