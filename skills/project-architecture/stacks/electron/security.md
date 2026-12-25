# Windows and security

Create every window through one function so that the settings can't drift:

- `contextIsolation: true`, `sandbox: true`, `nodeIntegration: false`, `webSecurity` left on. These are the current defaults; the check to make is that nobody turned them off.
- A Content Security Policy without `unsafe-eval`, and no remote scripts.
- Serve the app's pages through a custom protocol rather than `file://`, which has wider rights. Call `protocol.registerSchemesAsPrivileged` once before `ready`, with `{ standard: true, secure: true, supportFetchAPI: true }`, then `protocol.handle`. Without `standard` the page has no real origin: relative addresses and storage break, and the IPC sender check has nothing to compare. In the handler, resolve the requested path and refuse anything outside the bundle folder.
- Deny navigation (`will-navigate`) and new windows (`setWindowOpenHandler`) unless the address is on a list. Pass only checked `https:` addresses to `shell.openExternal`.
- Answer permission requests explicitly (`session.setPermissionRequestHandler`).
- Store secrets with `safeStorage`, never in the renderer, `localStorage` or a plain JSON file. It only encrypts: main keeps the returned bytes in a file under `userData`. Look up the current method names before writing the calls, because recent versions replace the synchronous methods with asynchronous ones. On Linux, when `getSelectedStorageBackend()` returns `basic_text` there is no real protection, so tell the user rather than pretend.
- Keep Electron on a supported version, since it carries Chromium's security fixes.

Before the first release:

- Switch off the fuses the app doesn't need, with `@electron/fuses`: `runAsNode`, `enableNodeCliInspectArguments` and, since pages come from a custom protocol, `grantFileProtocolExtraPrivileges`. Switch on `onlyLoadAppFromAsar` and `enableEmbeddedAsarIntegrityValidation`.
- Decide code signing and the update channel. macOS refuses to update an unsigned app, Linux has no built-in updater, and the updater shipped in the first version is the one that must fetch every later version. The updater belongs in `main/` wiring, not in a module.
