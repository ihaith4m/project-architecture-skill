# Plain PHP

Without a framework you decide the entry point and wiring, and that is where these projects usually go wrong.

```
public/index.php        the only file the web server can reach: boot, route, send response
config/                 returns arrays; reads the environment here and nowhere else
bootstrap.php           wiring: builds PDO, repositories and actions in one place
src/
  Http/                 router glue, controllers, request/response
  Modules/Orders/{Domain,Application,Infrastructure,Contracts}   Contracts: what other modules may use
  Shared/
templates/              output only; escape every value with htmlspecialchars
migrations/
tests/
```

- Point the web root at `public/`. Source, `.env` and uploads must not be downloadable. On shared hosting that can't do this, block the other folders in the server config and say so in the report.
- Composer with PSR-4 autoloading replaces `require` chains. If Composer can't be used, a 10-line `spl_autoload_register` following PSR-4 keeps the same layout and an easy move later.
- PDO with prepared statements and `ERRMODE_EXCEPTION`, only in `Infrastructure`.
- Sessions, `$_GET`, `$_POST` and `$_SERVER` are read in `Http` only. Pass plain values inward.
- Every form that changes something needs a CSRF token, and passwords use `password_hash`.
