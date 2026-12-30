class Quiet {
    // A read whose count nothing keeps, and a copy: neither is a loop over a source.
    void skip() throws IOException {
        in.read();
        in.transferTo(out);
        boolean same = n == 3; in.read();
    }
}
