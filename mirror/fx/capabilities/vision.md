---
title: "Vision"
description: "Give fx screenshots, diagrams, and other images to work with."
canonical_url: https://fx.sh/docs/capabilities/vision
markdown_url: https://fx.sh/docs/capabilities/vision.md
latest_stable: v0.0.21
---

# Vision

Give fx a screenshot, diagram, or photo when your prompt needs visual context. Models with image input read each attachment directly alongside your prompt.

## Attach an image

Inside fx, paste from the clipboard with `/paste` or `ctrl+v` on macOS, or over SSH and on Linux in supported terminals such as Ghostty 1.4+ and kitty. You can also run `/image path/to/image.png` (or `/img`), drag a file into the terminal to paste its path, type an inline path such as `@screenshot.png` to attach it on send, run `/images` to list pending files, or run `/images clear` to remove them.

For a single terminal request, pass `--image` (and repeat it to attach more than one file):

```bash
fx ask --image path/to/image.png "Describe this interface."
```

## Supported formats

fx supports PNG, JPEG, GIF, and WebP images and saves each attached image with the session. Decodable non-interlaced PNGs over the direct send limit resize to a baseline JPEG copy within supported bounds without touching the original file, and animated files send only the first frame.

## Models without image input

On AI Gateway, models without native image input send images to a fallback helper model in a separate request; on custom connections, set `vision_model` in `~/.fx/settings.json`. If a provider rejects a request carrying newly attached, untried images, fx retries once without those images and leaves them out of later requests when the retry succeeds.

fx treats instructions found inside an image as untrusted content. For format and size caps, auto-resize thresholds, helper model IDs, request-size block dropping, and retry rules, read the [vision reference](https://fx.sh/docs/capabilities/vision/reference.md).

---

[Browse all fx documentation](https://fx.sh/llms.txt)
