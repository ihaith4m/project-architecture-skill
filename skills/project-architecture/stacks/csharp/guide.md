# C# and .NET

Status: draft
Builds on: core

## Layout

Start with one project and a folder per business area:

```
Shop/
  Orders/
    OrdersApi.cs          public entry: AddOrders(services) and MapOrders(app)
    Domain/
    Application/          CancelOrder.cs
    Adapters/             EF Core, endpoints, clients
  Customers/
  Program.cs              wiring
Shop.Tests/
```

Split a module into its own project when its boundary needs the compiler's protection. `internal` then hides everything but the entry, and project references decide who may use whom. References are passed on to whoever references the project, unless `DisableTransitiveProjectReferences` is set. A project per layer from day one is a lot of files for a small application.

## Rules

- `internal` by default, `public` for the entry and for what the framework has to find. MVC controllers must be public, or their routes answer 404 with no error; minimal API endpoints can stay internal. It works per project, not per folder. Let the tests see inside with `<InternalsVisibleTo Include="Shop.Tests" />` in the project file.
- Enable nullable reference types from the start.
- Records for values, `decimal` for money. An entity that EF Core tracks is a class that changes in place: a record copied with `with` is a second object with the same key, which the context refuses to track.
- EF Core's `DbContext` is already a unit of work and its sets are already repositories. In a simple module use it directly. In a layered one, put it behind an interface the application defines.
- Register each module's services in one extension method, called from `Program.cs`.
- Bind configuration to typed options at the edge, with `ValidateOnStart`. The domain never sees `IConfiguration`.

## Example

Primary constructors need C# 12 (.NET 8) or newer.

```csharp
// Orders/Domain/Order.cs
internal enum OrderStatus { Placed, Shipped, Cancelled }

internal sealed class Order(string id, OrderStatus status)
{
    public string Id { get; } = id;
    public OrderStatus Status { get; private set; } = status;

    public void Cancel()
    {
        if (Status == OrderStatus.Shipped) throw new OrderAlreadyShippedException(Id);
        Status = OrderStatus.Cancelled;
    }
}

// Orders/Application/CancelOrder.cs
internal interface IOrders
{
    /// <summary>Loads, changes and saves in one transaction.</summary>
    Task UpdateAsync(string id, Action<Order> change, CancellationToken ct);
}

internal sealed class CancelOrder(IOrders orders)
{
    public Task RunAsync(string orderId, CancellationToken ct) =>
        orders.UpdateAsync(orderId, order => order.Cancel(), ct);
}
```

## Mistakes to catch

- A generic `IRepository<T>` over EF Core that forwards every call.
- An interface for every class.
- A mediator library added only so that controllers look thin.
- EF Core entities returned from endpoints.
- `Helpers`, `Common` and `Utils` projects.
