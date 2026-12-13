package nome.translate;

import nome.ast.Module;

/**
 * Translates a Nome module into one readable Java class: records become nested records,
 * functions become static methods. Stateless; each call works on its own {@link ModuleTranslator}.
 */
public final class Translator {

    /** @throws TranslateException for sketch 0 rules javac would not report at the Nome level. */
    public Translation translate(Module module) {
        return new ModuleTranslator(module).translate();
    }
}
