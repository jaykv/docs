---
title: "Save and restore reference"
description: "Persistence store interface, mid-run lifecycle, and checkpoint and journal format compatibility for libfx."
canonical_url: https://fx.sh/docs/lib/checkpoints/reference
markdown_url: https://fx.sh/docs/lib/checkpoints/reference.md
latest_stable: v0.0.21
---

# Save and restore reference

[Save and restore](https://fx.sh/docs/lib/checkpoints.md) / Save and restore reference

Custom persistence contract, mid-run resume semantics, and checkpoint and journal format compatibility for libfx.

## Record as it runs

To save an engine's conversation in your own storage as it happens, pass a `persistence` store instead of a checkpoint. The engine appends records while each turn runs, so a new engine on the same store can continue a turn the last process left open:

```js
const engine = await createFxEngine({ apiKey, persistence: store })

const turn = engine.resume() // the open turn, or null when there is none
```

Stores implement two required methods and can add `saveCheckpoint()`. Because the bytes are opaque, your store never needs to parse them:

```ts
import type { FxBytes } from 'libfx'

type FxJournalMark =
  | { start: string }
  | { end: true }
  | { yield: true }
  | { accepted: string }
  | { step: string }

interface Persistence {
  load(): Promise<{
    checkpoint?: { data: FxBytes; through: string }
    journal?: Iterable<JournalRecord> | AsyncIterable<JournalRecord>
    head?: string | null
  }>
  append(input: {
    expected: string | null
    idempotencyKey: string
    data: Uint8Array
    barrier: boolean
    marks?: FxJournalMark[]
  }): Promise<{ cursor: string }>
  saveCheckpoint?(input: { through: string; data: Uint8Array }): Promise<void>
  marks?: boolean
}

interface JournalRecord {
  cursor: string
  data: FxBytes
}
```

In the shipped declarations, `load()` accepts `FxBytes` (`ArrayBuffer | ArrayBufferView`), `append()` and `saveCheckpoint()` receive `Uint8Array`, and `marks` uses `FxJournalMark[]`. `libfx` exports `FxBytes`, `JournalRecord`, and `Persistence` directly; `FxJournalMark` lives in `libfx.d.cts` and is referenced by `Persistence['append']` without a top-level re-export in `0.0.21`. See [Persistence](https://fx.sh/docs/lib/api.md#persistence) for the full contract.

| Member | Behavior |
| --- | --- |
| `load()` | Returns the latest checkpoint and later records, oldest first, or `{}` for a new conversation. If your store appends entries of its own after the last record, return that cursor as `head` for the next `append()`. |
| `append()` | Stores one record and returns its cursor. Reject with `FxFencedError` when `expected` isn't the last stored cursor, stopping two processes from writing one conversation. The engine sends one `append()` at a time. |
| `barrier` | Set to `true` when execution waits for the record, such as before a tool call with effects or at turn end. Stores may acknowledge `barrier: false` records before they're durable if they stay ordered and each `barrier: true` call acknowledges only after it and every earlier record are durable. |
| `saveCheckpoint()` | Stores a checkpoint covering records through `through` so `load()` can skip them. Between turns, once records since the last checkpoint reach 1 MiB, the engine writes a new one; set `checkpointAfterBytes` to change that threshold. |
| `marks` | Set `marks: true` to receive each record's `marks`, noting where turns start, yield, end, step, or accept inputs without reading opaque bytes. |

`createMemoryPersistence()` provides an in-memory reference store for tests. When a resumed turn left a tool call running, libfx calls the `onAmbiguous` callback passed to `resume()`. Return `'rerun'` to run the call again under the same `executionId`.

With a store, `prompt()` and `resume()` also accept `yieldAt`, a timestamp in milliseconds since the epoch. The turn stops before its first model request after that time with stop reason `yielded`, and the next `resume()` continues it without telling the model it was interrupted.

When a turn's `result` resolves, its closing record is already stored. If that record can't be stored, `result` rejects.

Resumed turns first replay any reply the last process had already started as `text_delta` events, because the new engine saw none of it. If the last process saved the final reply but not the turn's end, `resume()` ends the turn with that reply instead of calling the model again.

## Compatibility

Checkpoints retain image data and source references within the 4 MiB limit. libfx restores checkpoints from earlier versions, but versions before 0.0.13 cannot restore checkpoints made by 0.0.13 or later. Earlier libfx versions can't read journals or snapshots using the saved-image references introduced in 0.0.15.

In 0.0.16, saved turns with context updates bumped journal, snapshot, and checkpoint formats to version 4, which libfx 0.0.15 can't read. In `v0.0.21`, the journal format reaches version 7 (version 5 adds `turn_resumed` events, version 6 adds `turn_cancelling` events, and version 7 adds steering handoffs) and the checkpoint format reaches version 5 (adding steering handoffs). libfx writes the lowest version each record needs and reads earlier formats. Any journal or checkpoint newer than the reader supports fails to load with `FxJournalVersionError`, so upgrade every worker sharing a session store before starting new turns.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
