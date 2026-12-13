package nome.translate;

import java.util.Collections;
import java.util.Map;
import java.util.NavigableMap;
import java.util.TreeMap;
import nome.ast.SourceSpan;

/** Maps generated Java lines back to the Nome source that produced them. */
public final class SourceMap {

    private final String nomeFile;
    private final NavigableMap<Long, SourceSpan> spansByJavaLine;

    public SourceMap(String nomeFile, Map<Long, SourceSpan> spansByJavaLine) {
        this.nomeFile = nomeFile;
        this.spansByJavaLine = Collections.unmodifiableNavigableMap(new TreeMap<>(spansByJavaLine));
    }

    /**
     * The span of the nearest mapped Java line at or before {@code javaLine}. Lines before any
     * mapped line (the class wrapper) map to line 1 of the Nome file.
     */
    public SourceSpan nomeSpanFor(long javaLine) {
        Map.Entry<Long, SourceSpan> entry = spansByJavaLine.floorEntry(javaLine);
        return entry != null ? entry.getValue() : new SourceSpan(nomeFile, 1, 1);
    }
}
