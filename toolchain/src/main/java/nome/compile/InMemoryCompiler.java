package nome.compile;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.OutputStream;
import java.io.UncheckedIOException;
import java.net.URI;
import java.util.ArrayList;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import javax.tools.DiagnosticCollector;
import javax.tools.FileObject;
import javax.tools.ForwardingJavaFileManager;
import javax.tools.JavaCompiler;
import javax.tools.JavaFileManager;
import javax.tools.JavaFileObject;
import javax.tools.SimpleJavaFileObject;
import javax.tools.StandardJavaFileManager;
import nome.ast.Diagnostic;
import nome.ast.SourceSpan;

/**
 * Runs javac in-process on sources held in memory and keeps the class files in memory.
 * Diagnostics in translated Nome are mapped back to Nome lines through each unit's source map.
 */
public final class InMemoryCompiler {

    private final JavaCompiler javac;

    public InMemoryCompiler(JavaCompiler javac) {
        this.javac = javac;
    }

    public CompileResult compile(List<JavaUnit> units) {
        Map<JavaFileObject, JavaUnit> unitsBySource = new IdentityHashMap<>();
        for (JavaUnit unit : units) {
            unitsBySource.put(new SourceObject(unit), unit);
        }
        DiagnosticCollector<JavaFileObject> collector = new DiagnosticCollector<>();
        Map<String, byte[]> classes = new ConcurrentHashMap<>();
        // The classpath of this JVM, so generated code resolves nome.runtime and JUnit.
        List<String> options = List.of("-classpath", System.getProperty("java.class.path"), "-proc:none");

        StandardJavaFileManager standard = javac.getStandardFileManager(collector, Locale.ROOT, null);
        boolean success;
        try (JavaFileManager fileManager = new MemoryFileManager(standard, classes)) {
            success = javac.getTask(null, fileManager, collector, options, null, unitsBySource.keySet()).call();
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }

        List<Diagnostic> diagnostics = new ArrayList<>();
        for (javax.tools.Diagnostic<? extends JavaFileObject> d : collector.getDiagnostics()) {
            if (d.getKind() == javax.tools.Diagnostic.Kind.ERROR) {
                diagnostics.add(toNome(d, unitsBySource.get(d.getSource())));
            }
        }
        return new CompileResult(success, classes, diagnostics);
    }

    private static Diagnostic toNome(javax.tools.Diagnostic<? extends JavaFileObject> d, JavaUnit unit) {
        String message = d.getMessage(Locale.ROOT);
        if (unit == null) {
            return new Diagnostic(1, 1, message);
        }
        if (unit.sourceMap().isEmpty()) {
            return new Diagnostic((int) d.getLineNumber(), (int) d.getColumnNumber(),
                    "generated " + unit.className() + ".java: " + message);
        }
        SourceSpan span = unit.sourceMap().get().nomeSpanFor(d.getLineNumber());
        return new Diagnostic(span.line(), span.column(), message);
    }

    /** A Java source held in a String. */
    private static final class SourceObject extends SimpleJavaFileObject {

        private final String source;

        SourceObject(JavaUnit unit) {
            super(URI.create("string:///" + unit.className().replace('.', '/') + Kind.SOURCE.extension), Kind.SOURCE);
            this.source = unit.source();
        }

        @Override
        public CharSequence getCharContent(boolean ignoreEncodingErrors) {
            return source;
        }
    }

    /** A class file javac writes into {@code classes} under its binary name. */
    private static final class ClassObject extends SimpleJavaFileObject {

        private final String className;
        private final Map<String, byte[]> classes;

        ClassObject(String className, Map<String, byte[]> classes) {
            super(URI.create("mem:///" + className.replace('.', '/') + Kind.CLASS.extension), Kind.CLASS);
            this.className = className;
            this.classes = classes;
        }

        @Override
        public OutputStream openOutputStream() {
            return new ByteArrayOutputStream() {
                @Override
                public void close() {
                    classes.put(className, toByteArray());
                }
            };
        }
    }

    /** Sends javac's class output to memory; reading (the JDK, the classpath) stays standard. */
    private static final class MemoryFileManager extends ForwardingJavaFileManager<StandardJavaFileManager> {

        private final Map<String, byte[]> classes;

        MemoryFileManager(StandardJavaFileManager standard, Map<String, byte[]> classes) {
            super(standard);
            this.classes = classes;
        }

        @Override
        public JavaFileObject getJavaFileForOutput(Location location, String className, JavaFileObject.Kind kind,
                FileObject sibling) {
            return new ClassObject(className, classes);
        }
    }
}
