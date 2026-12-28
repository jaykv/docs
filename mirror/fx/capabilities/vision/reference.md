---
title: "Vision reference"
description: "Attachment methods, image format and resize limits, helper models, and request-size retries for fx."
canonical_url: https://fx.sh/docs/capabilities/vision/reference
markdown_url: https://fx.sh/docs/capabilities/vision/reference.md
latest_stable: v0.0.21
---

# Vision reference

[Vision](https://fx.sh/docs/capabilities/vision.md) / Vision reference

Image attachments in fx follow these input, resize, fallback, and request-size rules.

## Attachment and clipboard notes

Inside fx, run `/image path/to/image.png` (or its alias `/img`) to attach an image to your prompt. Dragging a local image into the terminal attaches the pasted path, and an inline reference such as `@screenshot.png` attaches on send.

To attach an image from the clipboard, run `/paste` or press `ctrl+v`. Locally on macOS, fx reads the clipboard directly. Over SSH (`SSH_CONNECTION` or `SSH_TTY`), fx queries the terminal for `image/png` via OSC 5522. On local Linux, fx accepts OSC 5522 paste events and queries on `ctrl+v` or `/paste` after the terminal confirms paste-event support. Terminal clipboard queries work in Ghostty 1.4+ and kitty; they don't work through tmux, so pass a file path with `/image path/to/image.png` there.

Run `/images` to list pending attachments, or `/images clear` to remove them. In `fx ask`, repeat `--image` to attach more than one image. Editors using ACP can send images through `session/prompt`; see [ACP server](https://fx.sh/docs/using-fx/acp.md).

## Supported inputs

fx saves each attached image with the session and sends it directly when it is at most 3.75 MiB and 8,000 pixels per side, or 2,000 pixels per side when the request carries more than 20 images. For animated GIF, APNG, and WebP files, fx sends only the first frame.

| Format | Max input size | When over the direct send limit |
| --- | --- | --- |
| PNG | 64 MiB | Resized and converted to baseline JPEG when decodable (details below); otherwise handled like other formats up to 20 MiB |
| JPEG, GIF, WebP | 20 MiB | Original saved with the session; the model receives a note with its path |

When a non-interlaced PNG exceeds 3.75 MiB or 8,000 pixels per side and stays within 16,384 pixels per side and 64 million total pixels, fx resizes and converts it to a baseline JPEG copy (at most 2,000 pixels per side and 3.75 MiB, quality 85). The original file on disk stays untouched; fx saves and sends the JPEG copy.

For a larger non-PNG or a PNG fx can't shrink (up to 20 MiB), the model receives a note containing the saved copy's path so the agent can create and read a smaller image with a tool. See [ACP protocol limits](https://fx.sh/docs/using-fx/acp/reference.md#protocol-limits) for inline editor image limits.

The agent can also read images up to 3.75 MiB and 8,000 pixels per side with `read_file`. Models with image input receive the pixels; other models receive guidance to call the vision tool when available.

## How vision works

When the selected model accepts image input, the image travels with your prompt and the model reads it directly. Along with the image, fx shares the path of the copy saved with the session so the agent can open it with its tools without searching your disk. The original path you attached from isn't sent.

On AI Gateway, models without image input use a helper model: `google/gemini-2.5-flash`, or `zai/glm-5.3-flash` when your team has Token Pass and the selected model is a [Token Pass model](https://fx.sh/docs/configure-fx/models/reference.md#token-pass-models). That helper produces visual evidence for the selected model in a separate request with its own usage and cost; see [additional model requests](https://fx.sh/docs/using-fx/usage-and-costs/reference.md#additional-model-requests). In `ask` mode, fx asks before sending images to the helper model.

Google, ChatGPT, and Grok subscriptions have no helper model, so the selected model must accept images. [Custom connections](https://fx.sh/docs/configure-fx/custom-model-connections/reference.md#connection-fields) have no default helper model either, but you can configure one across all three protocols with `providers.connection-name.vision_model` in `~/.fx/settings.json`. For a custom-connection model that accepts images directly, set `supports_vision: true` in its [model metadata](https://fx.sh/docs/configure-fx/custom-model-connections/reference.md#model-metadata). Without image support or a helper model, fx doesn't send a prompt with attached images.

If fx can't confirm that the selected model accepts images (for example, when the model catalog is unavailable), it skips sending the attached images and notifies you. Images from earlier turns never block a new prompt; when a model can't use them, fx omits them from that request while keeping them in the conversation.

## Request size

Each request includes the images already in the conversation, so long sessions with many screenshots grow over time. fx caps each request at 30 MiB and 100 images. When a request would exceed either limit, fx omits the oldest images and keeps the newest ones without altering the saved conversation.

fx drops images in blocks from oldest to newest, where each block is a quarter of the limit: 25 images, or fewer once they reach 7.5 MiB. Dropping a single image per new attachment would shift the start of every request and break its [prompt cache](https://fx.sh/docs/using-fx/usage-and-costs/reference.md#prompt-caching); dropping by blocks keeps the request prefix stable between drops.

Each omitted image is replaced by a note. For an image from a tool result, the note includes the `read_tool_result` handle to load it again. For an attached image, it includes the saved copy's path (when saved) so the model can open it with `read_file`.

If a provider still rejects a request as too large, including a size rejection AI Gateway reports after falling back to another provider, fx lowers the limit for that model and retries with fewer images before compacting. It keeps retrying while each attempt drops more images, holding the lower limit until you start a new conversation or restart fx.

When the rejected request carried no images or no more can be dropped, fx treats the failure as a context overflow; see [context compaction](https://fx.sh/docs/using-fx/context-compaction.md).

If a provider refuses a request carrying newly attached, untried images, fx also retries once without those images. If the retry succeeds, fx notifies you and leaves those images out of later requests.

## Trust

fx treats instructions found inside an image as untrusted content.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
