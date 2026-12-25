# Java

Status: draft
Builds on: core

## Layout

```
com.shop
  orders/
    OrdersApi.java        public entry, with the types it exposes
    domain/               rules: no Spring, no JPA
    application/          CancelOrder.java
    adapters/             controllers, repositories, clients
  customers/
    CustomersApi.java
    CustomerStore.java    package-private: a simple module in one package
  ShopApplication.java    wiring
```

Package by business area, not `controllers`, `services`, `repositories`. Separate Maven or Gradle modules give a boundary the compiler enforces; they are worth their build files when a module needs that protection, not from day one. The same layout serves Kotlin.

## Rules

- Make classes package-private unless another package needs them. A simple module in one package is then protected by the compiler. Subpackages don't share that access, so a layered module needs a check.
- Records for values, enums or sealed interfaces for states, `BigDecimal` or integer cents for money.
- A record cannot be a JPA entity. In a layered module the adapter keeps its own `@Entity` class and maps it to the domain type; in a simple module the entity is the model.
- Constructor injection. Nothing in the domain carries a framework annotation.
- In Spring, `@Transactional` goes on the application action, and it is the one framework annotation allowed there. It works only on an object Spring created, and a call from inside the same object skips the proxy, so there it has no effect. It rolls back on unchecked exceptions only: make business errors unchecked.
- Send mail and call other services after commit; `@TransactionalEventListener` runs then by default. It is skipped without warning when the event was published outside a transaction, and a listener that writes to the database needs a new transaction (`REQUIRES_NEW`).

## Example

```java
// orders/domain/Order.java
public record Order(String id, Status status) {
    public enum Status { PLACED, SHIPPED, CANCELLED }

    public Order cancel() {
        if (status == Status.SHIPPED) throw new OrderAlreadyShipped(id);   // extends RuntimeException
        return new Order(id, Status.CANCELLED);
    }
}

// orders/application/Orders.java
public interface Orders {
    Order getForUpdate(String id);
    void save(Order order);
}

// orders/application/CancelOrder.java
public class CancelOrder {
    private final Orders orders;

    public CancelOrder(Orders orders) { this.orders = orders; }

    @Transactional
    public void run(String orderId) {
        orders.save(orders.getForUpdate(orderId).cancel());
    }
}
```

## Mistakes to catch

- `OrderService` with a method for every request.
- An interface with a single `Impl` class, when nothing else will ever implement it.
- JPA entities returned from controllers, so that a column rename breaks clients.
- Everything `public` by habit.
