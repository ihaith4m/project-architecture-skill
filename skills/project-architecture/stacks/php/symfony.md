# Symfony

- Organise with namespaces under `src/`: `App\Modules\Orders\{Domain,Application,Infrastructure,Http,Contracts}`, the same tree as [plain.md](plain.md). Bundles are for code shared between applications, not for structure within one.
- Controllers are a few lines of glue: map input, call an application service, return the response.
- Constructor injection with autowiring. Classes in `src/` that nothing injects are dropped from the container, so entities need no special exclusion.
- Doctrine entities can be the domain model when the mapping doesn't bend the rules. Attributes are metadata, so if the domain has to be free of Doctrine imports, use XML mapping. Decide once and record it; the shipped check needs one line changed for the first choice, as its note says.
- Doctrine doesn't save itself the way Eloquent does, so a repository interface in the application layer with a Doctrine implementation costs little and is normal here.
- With Messenger, a handler is an entry point or an application action. Pick one meaning and stay with it.
