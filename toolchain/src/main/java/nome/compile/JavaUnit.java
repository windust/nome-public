package nome.compile;

import java.util.Optional;
import nome.translate.SourceMap;

/**
 * One Java source to compile. Translated Nome carries its source map; generated code (tests)
 * has none, so its diagnostics keep their Java lines.
 */
public record JavaUnit(String className, String source, Optional<SourceMap> sourceMap) {
}
