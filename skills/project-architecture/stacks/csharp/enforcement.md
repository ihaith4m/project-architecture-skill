# Enforcing boundaries: C# and .NET

The bundled checker does not read this language. If modules are separate projects, the compiler already refuses a missing reference. Inside one project, use an architecture test. `NetArchTest.Rules` has had no release since 2021; prefer ArchUnitNET (`TngTech.ArchUnitNET.xUnit`) or the maintained fork `NetArchTest.eNhancedEdition`. In NetArchTest's syntax:

```csharp
var domain = Types.InAssembly(typeof(Order).Assembly)
    .That().ResideInNamespace("Shop.Orders.Domain");

Assert.NotEmpty(domain.GetTypes());   // a rule over no types passes and proves nothing

var result = domain
    .ShouldNot().HaveDependencyOnAny("Microsoft.EntityFrameworkCore", "Microsoft.AspNetCore", "Shop.Orders.Adapters")
    .GetResult();

Assert.True(result.IsSuccessful);
```

Check the names against the package you install; the fork has renamed some of them.
