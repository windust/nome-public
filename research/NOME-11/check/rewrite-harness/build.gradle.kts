plugins { java; application }
repositories { mavenCentral() }
java { toolchain { languageVersion = JavaLanguageVersion.of(21) } }
dependencies {
    implementation(platform("org.openrewrite:rewrite-bom:8.90.4"))
    implementation("org.openrewrite:rewrite-java")
    implementation("org.openrewrite:rewrite-java-21")
    runtimeOnly("org.slf4j:slf4j-nop:2.0.17")
}
application { mainClass = "harness.Main" }
