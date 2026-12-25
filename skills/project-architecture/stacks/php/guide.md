# PHP

Status: trialled
Builds on: core

## Layout

Pick the one that matches the project:

| Project | Read |
|---|---|
| Laravel | [laravel.md](laravel.md) |
| Symfony | [symfony.md](symfony.md) |
| No framework | [plain.md](plain.md) |

## Rules

- `declare(strict_types=1);`, typed properties, `readonly` value objects, enums for states. These need PHP 8.1 or newer: check `require.php` in `composer.json` first.
- `final` for value objects and domain classes. Not for a Doctrine entity, unless the project uses native lazy objects (PHP 8.4), and not for a class the project's tests mock.
- Money as integers of the smallest unit. Floats lose cents.
- Actions take typed input, not a request object, so that a command, a job or a test can call them.
- Pass data between layers in small readonly classes rather than arrays with undocumented keys.

## Example

Layered depth, for plain PHP, Symfony, or a Laravel module with real rules: the domain decides, the application coordinates, infrastructure stores. A Laravel app at simple depth looks different; its example is in [laravel.md](laravel.md).

```php
// Domain/Order.php
final class Order
{
    private function __construct(
        public readonly string $id,
        private OrderStatus $status,
        private readonly int $totalCents,   // money as integers: floats lose cents
    ) {}

    public static function restore(string $id, OrderStatus $status, int $totalCents): self
    {
        return new self($id, $status, $totalCents);
    }

    public function cancel(): void
    {
        if ($this->status === OrderStatus::Shipped) {
            throw OrderCannotBeCancelled::alreadyShipped($this->id);
        }
        $this->status = OrderStatus::Cancelled;
    }

    public function status(): OrderStatus { return $this->status; }
    public function totalCents(): int { return $this->totalCents; }
}

// Application/Orders.php - the interface sits with the code that needs it
interface Orders
{
    public function get(string $id): Order;      // throws OrderNotFound
    public function save(Order $order): void;
}

// Application/Transaction.php
interface Transaction
{
    public function run(callable $work): mixed;
}

// Application/CancelOrder.php
final class CancelOrder
{
    public function __construct(private Orders $orders, private Transaction $transaction) {}

    public function __invoke(string $orderId): void
    {
        $this->transaction->run(function () use ($orderId): void {
            $order = $this->orders->get($orderId);
            $order->cancel();
            $this->orders->save($order);
        });
    }
}
```

`get` inside a transaction that then writes needs a row lock (`SELECT ... FOR UPDATE`, or `lockForUpdate()`) or a version check when two requests can act on the same record.

## Mistakes to catch

- `OrderService` that grows a method for every request. Split it by action.
- Business rules in Blade or Twig templates, model observers, or middleware, where nobody looks for them.
- Validation rules in a FormRequest standing in for business rules. Shape belongs there ("quantity is an integer"); "stock must be available" belongs further in.
- `app/Helpers.php`.
