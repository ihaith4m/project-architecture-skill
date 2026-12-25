# Go

Status: draft
Builds on: core

## Layout

```
cmd/shop/main.go          wiring
internal/
  orders/
    orders.go             public entry: rules, actions and the interfaces they need
    cancel.go             one file per action keeps the package readable
    orderspg/             adapter: imports orders, never the other way round
    ordershttp/           handlers
  customers/
    customers.go
go.mod
```

A Go package is the module and its exported names are the public entry. One package usually holds both rules and actions, and one method per action on a small `Service` is Go's form of "one unit per action". Separate `domain` and `application` packages are worth it only when the package has become hard to read.

## Rules

- The package that uses an interface defines it, and keeps it small. Return concrete types.
- Nothing outside the parent of an `internal/` folder can import what is in it. The go tool enforces that, and it also rejects import cycles.
- Name packages for what they provide (`orders`), never `util`, `common` or `models`. Don't name an adapter package `http` or `sql`: it hides the standard package from every file that imports both.
- `context.Context` is the first argument of anything that does input or output. Pure rules don't take one.
- Expected failures are sentinel or typed errors. Wrap with `%w` when adding context, and check with `errors.Is` and `errors.As`.
- No mutable package-level state and no work in `init`. `main` builds everything and passes it in.
- Fakes for tests live in `_test.go` files, next to the test that uses them.

## Example

```go
// internal/orders/orders.go
package orders

import (
	"context"
	"errors"
)

type Status string

const (
	Placed    Status = "placed"
	Shipped   Status = "shipped"
	Cancelled Status = "cancelled"
)

var ErrAlreadyShipped = errors.New("order has already shipped")

type Order struct {
	ID     string
	Status Status
}

func (o *Order) Cancel() error {
	if o.Status == Shipped {
		return ErrAlreadyShipped
	}
	o.Status = Cancelled
	return nil
}

// Store loads, changes and saves in one transaction, and rolls back when change returns an error.
type Store interface {
	Update(ctx context.Context, id string, change func(*Order) error) error
}

type Service struct{ store Store }

func NewService(store Store) *Service { return &Service{store: store} }

// internal/orders/cancel.go
func (s *Service) Cancel(ctx context.Context, id string) error {
	return s.store.Update(ctx, id, (*Order).Cancel)
}
```

## Mistakes to catch

- Four layers of packages copied from another language, each with one small file.
- An interface declared beside its only implementation.
- A generic `Repository[T]` with `Get`, `List` and `Save` that every package must squeeze into.
- Database structs with tags used as the API response.
- A `pkg/` folder in an application that nobody imports.
