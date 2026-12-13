package nome.cli;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.io.PrintWriter;
import java.io.StringWriter;
import org.junit.jupiter.api.Test;
import picocli.CommandLine;

class NomeCommandTest {

    @Test
    void versionPrintsName() {
        StringWriter out = new StringWriter();
        CommandLine cli = new CommandLine(new NomeCommand());
        cli.setOut(new PrintWriter(out));

        int exitCode = cli.execute("--version");

        assertEquals(0, exitCode);
        assertTrue(out.toString().contains("nome 0.1.0"), out.toString());
    }
}
