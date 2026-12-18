<!-- converted from HTML: https://code.claude.com/docs/en/champion-kit.md -->

#### Explain this file

It read across the repo to answer, which autocomplete canât do.

2Â minutes

BEST FOR
:   New hires, tech leads, skeptics

BEFORE YOU START
:   Pick a file nobody in the room fully understands.

Explain @src/billing/retry.ts and where it is called from

Read 6 files, searched code

src/billing/retry.ts

1 async function withRetry(call, opts) {

2  for (let i = 0; i < opts.max; i++) {

3  try { return await call() }

4  catch (e) { await backoff(i) }

5  }

6  throw new RetryError(opts.max)

7 }

withRetry wraps a call in exponential backoff and throws RetryError after opts.max attempts.

It has three callers: invoice sync, the webhook handler, and the nightly reconciler. Only the webhook handler passes its own limit.

? for shortcuts

An illustrated run, not live output.

1. `Explain @path/to/file and where it is called from`
2. Let it finish. Donât narrate over it.
3. Ask whoever owns that code: âIs that right?â

If it gets something wrong, say so and paste the correction. Thatâs the real workflow anyway.
