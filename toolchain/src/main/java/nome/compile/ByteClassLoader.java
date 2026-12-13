package nome.compile;

import java.util.Map;

/** Loads classes compiled in memory; everything else comes from the parent loader. */
public final class ByteClassLoader extends ClassLoader {

    private final Map<String, byte[]> classes;

    public ByteClassLoader(Map<String, byte[]> classes, ClassLoader parent) {
        super(parent);
        this.classes = Map.copyOf(classes);
    }

    @Override
    protected Class<?> findClass(String name) throws ClassNotFoundException {
        byte[] bytes = classes.get(name);
        if (bytes == null) {
            throw new ClassNotFoundException(name);
        }
        return defineClass(name, bytes, 0, bytes.length);
    }
}
