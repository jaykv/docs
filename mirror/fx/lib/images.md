---
title: "Images"
description: "Send images alongside a prompt."
canonical_url: https://fx.sh/docs/lib/images
markdown_url: https://fx.sh/docs/lib/images.md
latest_stable: v0.0.21
---

# Images

Send text and images in the same prompt. Choose a model with image input; libfx doesn't send images to a separate fallback model.

## Send an image

Sessions store each prompt as JSON before running it, so a session prompt takes image data as a base64 string. Set `IMAGE_MODEL` to the ID of an image-capable model from [your model catalog](https://fx.sh/docs/lib/models.md#find-a-model), then run:

```js
import { readFile } from 'node:fs/promises'
import { createFxAgent } from 'libfx'

const agent = createFxAgent({ model: process.env.IMAGE_MODEL })

const data = (await readFile('screenshot.png')).toString('base64')
const turn = agent.session().prompt([
  { type: 'text', text: 'Describe this screenshot.' },
  { type: 'image', data, mimeType: 'image/png' },
])
for await (const event of turn) {
  if (event.type === 'text_delta') process.stdout.write(event.delta)
}
await agent.close()
```

Use your own `screenshot.png`. An engine from `createFxEngine()` also takes raw bytes, a `Blob`, or a `File`, such as `file` from a file input:

```js
const turn = engine.prompt([
  { type: 'text', text: 'Describe this screenshot.' },
  { type: 'image', data: file },
])
```

Set a `Blob`'s `type` to a supported image format unless `resizeImage` converts it. Reading a `Blob` happens after `prompt()` returns, and a failed read rejects `turn.result`.

## Supported images

libfx supports PNG, JPEG, GIF, and WebP, and the file contents must match `mimeType` or the `Blob`'s `type`. `prompt()` throws on invalid base64, an unsupported type, or mismatched contents in both engines and sessions. Durable agents run this check before storing a prompt, so a refused prompt is never stored. With `resizeImage`, libfx checks the type and contents of the returned image when the turn runs. An engine reads a `Blob` after `prompt()` returns, so a `Blob` whose contents don't match rejects `turn.result` instead.

Each prompt takes up to 8 images, with at most 3.75 MiB of raw data per image and 6 MiB in total. Text, encoded images, and metadata must fit in an 8 MiB frame.

libfx sends images unchanged and doesn't resize them on its own. Model requests take images up to 8,000 pixels per side, or up to 2,000 when the request carries more than 20 images, including images from earlier turns and from tools. Any image over that limit isn't sent, and the model sees a note in its place.

For durable sessions, the input, caller context, and session settings must fit within the [8 MiB JSON input limit](https://fx.sh/docs/lib/durability/reference.md#input-limits) before anything is stored. This check runs before `resizeImage` can reduce an image, so prepare oversized input in your app before calling `prompt()` or `steer()`.

## Prepare images

Pass a `resizeImage` callback to resize or convert prompt images before they're sent. With `sharp` in Node.js:

```js
import sharp from 'sharp'
import { createFxAgent } from 'libfx'

const agent = createFxAgent({
  model: process.env.IMAGE_MODEL,
  async resizeImage({ bytes }) {
    const resized = await sharp(bytes)
      .resize({ width: 1568, withoutEnlargement: true })
      .png().toBuffer()
    return { bytes: resized, mimeType: 'image/png' }
  },
})
```

Install `sharp` in your application to use this callback. In a browser, use your own image code and return an `ArrayBuffer` or typed array. The limits apply to the callback's output. If the callback fails, a session's turn ends with `stopReason: 'error'` and the reason in `error`, and an engine turn's `result` rejects. The callback runs only on prompt images; tool results skip it.

## Keep an original reference

Add a `sourceRef`, up to 512 bytes of text, to name an original your application stores:

```js
{ type: 'image', data, mimeType: 'image/png', sourceRef: 'uploads:screenshot-1' }
```

You can also omit `data` and send the reference with its MIME type. libfx doesn't fetch the original. If an image can't be sent, the model receives the reference so your tools can provide a suitable copy. An image with a `sourceRef` that exceeds the prompt's size limits is sent as its reference alone instead of failing the prompt. In durable sessions, the [8 MiB JSON admission check](https://fx.sh/docs/lib/durability/reference.md#input-limits) runs before libfx strips oversized `sourceRef` data, so a prompt whose total JSON exceeds 8 MiB still throws `FX_INPUT_TOO_LARGE`. Your application authorizes access to the original, and reference-only blocks don't save the original file.

## Saved images

Durable agents save each image once with their session, whether a prompt, a steer, or one of your [tools](https://fx.sh/docs/lib/tools.md) carries it. The saved conversation refers to each image by name, so images don't count toward the session's 4 MiB checkpoint limit. Sending the same image again doesn't store it twice.

Each session keeps its newest 4,096 images, up to 512 MiB of them, counting prompt and tool images together. Older images leave the conversation, and the model sees a note in place of each.

These keep image data inline instead, so it counts toward their 4 MiB limit:

- [Checkpoints](https://fx.sh/docs/lib/checkpoints.md) you save yourself hold image data and references.
- An engine with a `persistence` store of its own keeps images inside its records and checkpoints. For a conversation with many images, use a [durable agent](https://fx.sh/docs/lib/durability.md).

Every model request carries the conversation's images again. When they would make a request too large to send, libfx leaves the oldest ones out of that request, each replaced by a note, and the conversation still keeps them.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
