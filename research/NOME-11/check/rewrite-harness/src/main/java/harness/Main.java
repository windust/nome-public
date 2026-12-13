package harness;

import java.io.ByteArrayInputStream;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import java.util.stream.*;
import org.openrewrite.*;
import org.openrewrite.config.*;
import org.openrewrite.internal.InMemoryLargeSourceSet;
import org.openrewrite.java.JavaParser;

/**
 * Runs one declarative recipe over a Java source tree and writes the changed files.
 * Usage: Main <recipe.yml> <recipe name> <src dir> <out dir>
 * Prints a unified diff per changed file and the number of changed files.
 */
public final class Main {
    public static void main(String[] args) throws Exception {
        Path yml = Path.of(args[0]);
        String name = args[1];
        Path src = Path.of(args[2]);
        Path out = Path.of(args[3]);
        Environment env = Environment.builder()
            .scanRuntimeClasspath()
            .load(new YamlResourceLoader(new ByteArrayInputStream(Files.readAllBytes(yml)),
                    yml.toUri(), new Properties()))
            .build();
        Recipe recipe = env.activateRecipes(name);
        List<Path> files;
        try (Stream<Path> s = Files.walk(src)) {
            files = s.filter(p -> p.toString().endsWith(".java")).sorted().toList();
        }
        ExecutionContext ctx = new InMemoryExecutionContext(t -> System.err.println("ERROR: " + t));
        List<SourceFile> cus = JavaParser.fromJavaVersion().logCompilationWarningsAndErrors(true)
            .build().parse(files, src, ctx).toList();
        RecipeRun run = recipe.run(new InMemoryLargeSourceSet(cus), ctx);
        List<Result> results = run.getChangeset().getAllResults();
        copyTree(src, out);
        for (Result r : results) {
            System.out.println(r.diff());
            if (r.getAfter() != null) {
                Files.writeString(out.resolve(r.getAfter().getSourcePath()), r.getAfter().printAll());
            }
        }
        System.out.println("CHANGED FILES: " + results.size());
    }

    private static void copyTree(Path src, Path out) throws Exception {
        try (Stream<Path> s = Files.walk(src)) {
            for (Path p : s.toList()) {
                Path t = out.resolve(src.relativize(p).toString());
                if (Files.isDirectory(p)) Files.createDirectories(t);
                else Files.copy(p, t, StandardCopyOption.REPLACE_EXISTING);
            }
        }
    }
}
