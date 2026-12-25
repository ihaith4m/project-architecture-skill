# Enforcing boundaries: PHP

Use the [bundled checker](../../tools/README.md) with [architecture.json](architecture.json) for plain PHP and Symfony, or [architecture.laravel.json](architecture.laravel.json). With Composer available, Deptrac sees more.

## Deptrac

`composer require --dev deptrac/deptrac` (check on Packagist which PHP version it needs; 8.2 at the time of writing). Write `deptrac.yaml` in the project root yourself; Deptrac finds it. `deptrac init` may write a `deptrac.php` instead, which the baseline import below does not fit.

```yaml
deptrac:
  paths: [./app]
  layers:
    - name: Domain
      collectors: [{ type: classLike, value: ^App\\Modules\\\w+\\Domain\\.* }]
    - name: Contracts
      collectors: [{ type: classLike, value: ^App\\Modules\\\w+\\Contracts\\.* }]
    - name: Application
      collectors: [{ type: classLike, value: ^App\\Modules\\\w+\\Application\\.* }]
    - name: Infrastructure
      collectors: [{ type: classLike, value: ^App\\Modules\\\w+\\Infrastructure\\.* }]
    - name: Http
      collectors: [{ type: classLike, value: ^App\\Modules\\\w+\\Http\\.* }]
    - name: Framework
      collectors: [{ type: classLike, value: ^Illuminate\\.* }]
  ruleset:
    Domain: [Contracts]
    Contracts: ~
    Application: [Domain, Contracts, Infrastructure, Framework]
    Infrastructure: [Domain, Application, Contracts, Framework]
    Http: [Application, Domain, Contracts, Framework]
```

For a module with a `Domain` and its own interfaces, drop `Infrastructure` and `Framework` from `Application`.

Run `vendor/bin/deptrac analyse`. For existing code, `--formatter=baseline` writes `deptrac.baseline.yaml`; add it under a top-level `imports:` list.

This checks layers, not modules: `Orders\Infrastructure` using `Billing\Infrastructure` passes. Keep the bundled checker or a Pest rule for the module boundary. Plant one framework import in a `Domain` class and see the run fail, to confirm that the `Framework` layer catches classes from `vendor/`.

## Pest

If the project already tests with Pest:

```php
arch('no domain knows the framework')
    ->expect('App\Modules\*\Domain')        // the wildcard needs Pest 3.8 or newer
    ->not->toUse('Illuminate');

arch('orders keeps its storage out of its rules')
    ->expect('App\Modules\Orders\Domain')
    ->not->toUse('App\Modules\Orders\Infrastructure');
```
