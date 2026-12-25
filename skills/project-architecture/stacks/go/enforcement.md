# Enforcing boundaries: Go

The bundled checker does not read this language. The go tool does much of the work: it rejects import cycles and imports of another tree's `internal/`. For the rest use depguard through golangci-lint. This is the version 2 format; replace `example.com/shop` with the module path from `go.mod`:

```yaml
version: "2"
linters:
  enable: [depguard]
  settings:
    depguard:
      rules:
        rules-know-no-database:
          list-mode: lax
          files: ["**/internal/orders/*.go"]
          deny:
            - pkg: database/sql
              desc: belongs in internal/orders/orderspg
            - pkg: net/http
              desc: belongs in internal/orders/ordershttp
        adapters-are-built-in-main:
          list-mode: lax
          files: ["**/internal/**/*.go", "!$test"]
          deny:
            - pkg: example.com/shop/internal/orders/orderspg
              desc: only cmd/ builds adapters
```

Each module needs its own pair of rules. Prove that they bite: import `database/sql` in `orders.go`, run `golangci-lint run`, see it fail, and remove the import.
