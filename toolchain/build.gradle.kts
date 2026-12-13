plugins {
    java
    application
    antlr
}

group = "nome"
version = "0.1.0"

repositories { mavenCentral() }

java {
    toolchain { languageVersion = JavaLanguageVersion.of(25) }
}

dependencies {
    antlr("org.antlr:antlr4:4.13.2")
    implementation("org.antlr:antlr4-runtime:4.13.2")
    implementation("info.picocli:picocli:4.7.7")
    implementation("tools.jackson.core:jackson-databind:3.2.1")
    // The Exercism runner compiles and runs generated JUnit tests in-process, so JUnit is a
    // runtime dependency of the tool itself, not only of its own tests.
    implementation(platform("org.junit:junit-bom:5.13.4"))
    implementation("org.junit.jupiter:junit-jupiter-api")
    implementation("org.junit.platform:junit-platform-launcher")
    runtimeOnly("org.junit.jupiter:junit-jupiter-engine")
    implementation("org.slf4j:slf4j-api:2.0.17")
    runtimeOnly("ch.qos.logback:logback-classic:1.5.38")

    testImplementation("org.junit.jupiter:junit-jupiter")
    testImplementation("org.mockito:mockito-core:5.24.0")
}

// The antlr plugin makes `api` extend `antlr`, which would ship the whole ANTLR tool at
// runtime. Only antlr4-runtime is needed there.
configurations.named("api") {
    setExtendsFrom(extendsFrom.filter { it.name != "antlr" })
}

tasks.generateGrammarSource {
    // -visitor: generate Sketch0BaseVisitor, which the AST builder extends.
    arguments = arguments + listOf("-visitor", "-no-listener")
    packageName = "nome.grammar.sketch0"
}

application {
    mainClass = "nome.cli.NomeCommand"
    applicationName = "nome"
}

tasks.test {
    useJUnitPlatform()
}
