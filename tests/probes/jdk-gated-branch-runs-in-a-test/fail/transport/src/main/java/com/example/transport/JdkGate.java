package com.example.transport;

// A submodule's main sources, in Java.
final class JdkGate {
    private JdkGate() {}

    static void close(Object client) throws Exception {
        if (client instanceof AutoCloseable closeable) {
            closeable.close();
        }
    }

    static void closeOnJdk21(Object client) throws Exception {
        if (feature() >= 21) {
            ((AutoCloseable) client).close();
        }
    }

    static int feature() {
        return Integer.parseInt(System.getProperty("java.specification.version"));
    }

    static String vmSpecification() {
        return System.getProperty("java.vm.specification.version");
    }
}
