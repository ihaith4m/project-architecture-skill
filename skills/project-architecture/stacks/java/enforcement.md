# Enforcing boundaries: Java

The bundled checker does not read this language. Use ArchUnit as an ordinary test. Add `com.tngtech.archunit:archunit-junit5` as a test dependency; the rules are static imports from `ArchRuleDefinition`, `Architectures` and `SlicesRuleDefinition`.

```java
@AnalyzeClasses(packages = "com.shop", importOptions = ImportOption.DoNotIncludeTests.class)
class ArchitectureTest {
    @ArchTest
    static final ArchRule inward = layeredArchitecture().consideringOnlyDependenciesInLayers()
        .layer("Domain").definedBy("..domain..")
        .layer("Application").definedBy("..application..")
        .layer("Adapters").definedBy("..adapters..")
        .whereLayer("Adapters").mayNotBeAccessedByAnyLayer()
        .whereLayer("Application").mayOnlyBeAccessedByLayers("Adapters")
        .whereLayer("Domain").mayOnlyBeAccessedByLayers("Application", "Adapters");

    @ArchTest
    static final ArchRule domainIsPlain = noClasses().that().resideInAPackage("..domain..")
        .should().dependOnClassesThat().resideInAnyPackage("org.springframework..", "jakarta.persistence..");

    @ArchTest
    static final ArchRule ordersIsEnteredThroughItsApi = classes().that()
        .resideInAnyPackage("com.shop.orders.domain..", "com.shop.orders.application..", "com.shop.orders.adapters..")
        .should().onlyBeAccessed().byAnyPackage("com.shop.orders..");

    @ArchTest
    static final ArchRule noCycles = slices().matching("com.shop.(*)..").should().beFreeOfCycles();
}
```

The entry rule is written once per layered module. A layer that matches no class fails the layered rule, which is the wanted warning that the check is looking at nothing; while a project has no layered module yet, leave that rule out.

In a Spring Boot project, Spring Modulith can check module boundaries and cycles with `ApplicationModules.of(ShopApplication.class).verify()`, from `spring-modulith-starter-test`. It treats every subpackage of a module as internal, and it does not check layers, so keep the layered rule beside it.
