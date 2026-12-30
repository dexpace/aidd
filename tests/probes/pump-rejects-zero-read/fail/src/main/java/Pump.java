class Pump {
    void inLoop() throws IOException {
        while ((n = in.read(buf)) != -1) {
            out.write(buf, 0, n);
        }
    }

    void field() throws IOException {
        n = this.in.read(buf);
        out.write(buf, 0, n);
    }

    void call() throws IOException {
        n = source().read(buf);
        out.write(buf, 0, n);
    }

    void unkept() throws IOException {
        while (in.read(buf) > 0) {
            count++;
        }
    }
}
