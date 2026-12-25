# Laravel

## Simple depth

The right default for most Laravel apps. Keep the framework's folders and add one: actions.

```
app/
  Http/Controllers/     thin: validate (FormRequest), authorize, call one action, respond
  Http/Requests/
  Http/Resources/       output shape only
  Actions/Orders/       PlaceOrder.php, CancelOrder.php - one public method, one business action
  Models/               Eloquent: relations, casts, scopes, small rules about one record
  Policies/             "may this user touch this record"; called from the controller or FormRequest
  Console/, Jobs/       entry points too: they call actions
  Livewire/, Listeners/ entry points too. A Livewire component is a controller: no rules in it
  Events/, Mail/, Notifications/
```

```php
// app/Actions/Orders/CancelOrder.php
final class CancelOrder
{
    public function __invoke(int $orderId): void
    {
        DB::transaction(function () use ($orderId): void {
            $order = Order::query()->lockForUpdate()->findOrFail($orderId);
            if ($order->status === OrderStatus::Shipped) {
                throw OrderCannotBeCancelled::alreadyShipped($orderId);
            }
            $order->status = OrderStatus::Cancelled;   // the model casts status to the enum
            $order->save();
        });
    }
}
```

- `Http` and `Console` are both ways in. Business rules in a controller are unreachable from a command or a queued job, and that is the reason to keep them out.
- A read with no rule may query the model straight from the controller. An action class for every `index` and `show` is ceremony.
- Eloquent is already the data access layer. Don't wrap it in repositories by default: a `UserRepository` with `find`, `all`, `save` forwards calls and hides nothing. A complex query used in several places can become a scope or a query class.
- An action takes typed input, not a `Request`, so a job or a test can call it. Two or three typed parameters are typed input; make a data class when there are more, or when the same set travels together.
- Inside one business area, actions calling actions turn into a hidden call graph with nested transactions. Share logic through the model or a domain class.
- Open the transaction in the action. Dispatch mail and jobs after commit (`DB::afterCommit`, or `afterCommit()` on the job), otherwise a worker can run before the row exists.
- Authorize at the entry point with a policy. An action called from a job or a command runs without a user, so a rule that must always hold ("shipped orders cannot be cancelled") belongs in the action or the model, not in the policy.
- Read settings with `config()`. Once the config is cached, `.env` is no longer loaded, so `env()` outside config files returns null for anything that lives only there.
- Test an action with a feature test against a real database (`RefreshDatabase`); don't mock Eloquent.

## With modules

Move to this when there are several business areas and they start reaching into each other.

```
app/
  Modules/
    Orders/
      OrdersServiceProvider.php   at the module root: binds contracts, loads routes and migrations
      Contracts/        the public entry: interfaces, data objects, events and exceptions others may use
      Application/      PlaceOrder.php, CancelOrder.php
      Domain/           rules without Illuminate - only if the module has real rules
      Infrastructure/   Eloquent models, API clients
      Database/         migrations for the tables this module owns
      Http/, Console/, Jobs/, Listeners/   ways in: controllers, requests, routes.php, commands, jobs
    Billing/
  Providers/
```

- Register each module's service provider in `bootstrap/providers.php`.
- Another module may use only `Contracts`. An action that needs another module calls an interface from that module's `Contracts`, which the owner's provider binds to an implementation. An Eloquent relation across modules (`$order->customer` where customer belongs elsewhere) is a reach inside; store the id and ask the owner. So is `DB::table('customers')` from another module, which no import check will catch.
- A module at simple depth has no `Domain`: its actions and controllers use its own Eloquent models directly. A module with a `Domain` keeps Eloquent in `Infrastructure`, behind an interface its `Application` defines, as in the [guide's example](guide.md).
- Plain namespaced folders are enough. A module package is worth adding only for something it does that you need.
