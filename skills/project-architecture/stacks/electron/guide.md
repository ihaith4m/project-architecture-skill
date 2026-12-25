# Electron

Status: trialled
Builds on: typescript

Contents: [Layout](#layout) · [Rules](#rules) · [Example](#example) · [Mistakes to catch](#mistakes-to-catch)

## Layout

Modules and layers work as in [TypeScript](../typescript/guide.md). This guide covers what the process split adds.

### Processes

| Process | Has | Its job |
|---|---|---|
| main | Node and Electron | windows, menus, IPC, wiring; one per app, and if it blocks, every window freezes |
| preload | a narrow bridge | expose named functions to the page |
| renderer | a web page | show state, report events; treat it as untrusted |
| utility process | Node | heavy, crash-prone or untrusted work |

The renderer is a client and main is its server. Design the IPC between them as you would a public API.

### Folders

```
src/
  shared/ipc.ts         the contract: channel names, input and output types. No Electron, no Node
  modules/
    notes/
      index.ts
      domain/           rules - no Electron, no Node
      application/      save-note.ts, export-note.ts - no Electron
      adapters/         SQLite, files, safeStorage
  platform/             plumbing for adapters: opens the database, runs transactions
  main/
    index.ts            start-up and wiring only
    windows.ts          creates windows with safe defaults
    ipc/notes.ts        handlers: check sender, validate, call one action
  workers/              utility process entry files: wiring only, like main, with no window APIs
  preload/index.ts
  renderer/             any UI framework, or none; imports only shared/ and itself
```

Because `domain` and `application` don't import Electron, their tests run in plain Node without starting an app, and the same code can move to a utility process, a command line tool or a server. Keep a few end-to-end tests that launch the built app, for the preload bridge and the window settings.

If the app is tiny (one window, one or two operations), keep the process folders and the contract and let `modules/` be a few files. The process split and the security settings are never optional; the layers are.

## Rules

Read [security.md](security.md) before creating a window. It is not optional, however small the app.

### Files and data

- The renderer names a thing (`noteId`), not a path. Main decides where it lives.
- When a path must be accepted, resolve it first and then compare. `target.startsWith(base)` alone accepts `base/../../secret` and `base-other/file`. If users can put files in that folder, compare `fs.realpath` results too, since a link inside the folder can point outside it:

```ts
const target = path.resolve(base, name);
const relative = path.relative(base, target);
if (!relative || relative === '..' || relative.startsWith('..' + path.sep) || path.isAbsolute(relative)) {
  throw new Error('outside the data folder');
}
```

- Data goes under `app.getPath('userData')`, never beside the executable, which updates replace and normal users can't write to.
- Write files to a temporary name and rename, so a crash can't leave half a file.
- Version the stored data from the first release and migrate at start-up. Installed copies upgrade from any old version, and you can't fix them by hand.

### Heavy work

Anything over a few tens of milliseconds in main is felt as a freeze. Use `utilityProcess` (or a worker thread for pure calculation), and report progress as events. `utilityProcess.fork` works only after `ready`, and a utility process has full Node access: it isolates crashes, not permissions. Native modules such as SQLite bindings must be built for Electron's version of Node.

### Several windows

State lives in main, never in one window. A window asks for it over IPC, and main sends a change event to every window. A handler that needs to know which window called uses `BrowserWindow.fromWebContents(event.sender)`.

## Example

One contract file is used by all three sides, so a renamed channel fails to compile instead of failing silently.

```ts
// shared/ipc.ts
export const IPC = { notesSave: 'notes:save' } as const;
export type SaveNoteInput = { id: string; text: string };
export type Result<T> = { ok: true; value: T } | { ok: false; code: string };
export interface NotesApi { save(input: SaveNoteInput): Promise<Result<{ savedAt: string }>> }

// preload/index.ts
import { contextBridge, ipcRenderer } from 'electron';
import { IPC, type NotesApi } from '../shared/ipc';

const notes: NotesApi = { save: (input) => ipcRenderer.invoke(IPC.notesSave, input) };
contextBridge.exposeInMainWorld('notes', notes);

// renderer/global.d.ts - the page sees the same contract
import type { NotesApi } from '../shared/ipc';
declare global { interface Window { notes: NotesApi } }

// main/ipc/handle.ts - every handler goes through this, so no one forgets a check
import { ipcMain, type IpcMainInvokeEvent } from 'electron';

export function handle<I, O>(channel: string, parse: (raw: unknown) => I, run: (input: I) => Promise<O>) {
  ipcMain.handle(channel, async (event, raw: unknown) => {
    assertTrustedSender(event);
    return run(parse(raw));
  });
}

function assertTrustedSender(event: IpcMainInvokeEvent) {
  // senderFrame is null once the frame has gone away. Compare the origin, not the URL.
  const origin = event.senderFrame?.origin;
  if (!origin || !TRUSTED_ORIGINS.has(origin)) throw new Error('IPC from an untrusted frame');
}
```

- `TRUSTED_ORIGINS` holds the app's own origin (`app://bundle`), and the dev server's origin only when `!app.isPackaged`. Log the origin once during development to confirm the value. Never add `'null'` or `'file://'` to the list: if that is what gets logged, the scheme is not registered as standard (see [security.md](security.md)).
- A sandboxed preload can `require` only `electron`: no project files, no Node built-ins, no ESM. Bundle the preload into one CommonJS file.
- Expose one function per operation. Exposing `ipcRenderer`, or a generic `send(channel, data)`, gives the page every channel at once. For events from main, wrap the listener so that the Electron event object isn't passed to the page, and return an unsubscribe function.
- Error classes don't survive IPC intact. Return expected failures as data (`{ ok: false, code }`).
- Handlers hold no business logic: check, parse, call one action, map the result.
- `invoke`/`handle` for requests. `sendSync` freezes the window.

## Mistakes to catch

- `main/index.ts` with everything in it.
- The same rule implemented in the renderer and in main. The renderer may repeat a check for quick feedback; main's version is the one that counts.
- `import { app } from 'electron'` in the middle of business code to get a folder. Pass the folder in from the wiring.
- `@electron/remote`, or turning off `sandbox` to make an import work. Bundle the preload instead.
