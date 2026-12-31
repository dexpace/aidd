class User {
    Optional<String> name;
    private Optional<String> alias = Optional.empty();
    Optional<List<String>> tags;
    final Optional<Map<String, List<Tag>>> index2;
    List<Optional<String>> parts;
    Map<String, Optional<Tag>> byName;
    Map<List<String>, Optional<Tag>> byNames;
    Set<Optional<Tag>> some;
    Collection<Optional<Tag>> all;
    Queue<Optional<Tag>> waiting;
    protected Optional<Tag> first = Optional.empty();
    public static final Optional<Tag> NONE = Optional.empty();
    public Optional<Tag> open = Optional.empty();
    static Optional<Tag> last = Optional.empty();

    void rename(Optional<String> to, int times) {}

    void retag(int times, Optional<List<String>> to) {}

    void tagAll(Optional<String>... to) {}

    void wrapped(
            int times,
            Optional<String> to
    ) {}

    String label() {
        return find().orElse(load());
    }

    Tag tag() {
        return first().orElse(new Tag());
    }
}
