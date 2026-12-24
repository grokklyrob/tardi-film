# Optional generation with your own account

The example, playground and renderer need no external generation. These adapters are for one optional take at a time. They use the [fal queue](https://fal.ai/docs/documentation/model-apis/inference/queue) or [Replicate official model predictions](https://replicate.com/docs/reference/http). Only the request JSON goes to the provider. There is no automatic media upload.

## Preview for free

```sh
uv run tardi take examples/providers/fal.json
uv run tardi take examples/providers/replicate.json
```

A dry run checks the local request shape, lists the endpoint and field names, and computes a digest. It never reads a token or contacts a provider. It cannot validate model availability, quote a price or verify your balance. The example shapes follow [Wan 2.2](https://fal.ai/models/fal-ai/wan/v2.2-a14b/text-to-video/api) and [MiniMax video-01](https://replicate.com/minimax/video-01/api/schema). Review the selected model's current requirements and terms.

Copy an example to work/take01.json. Keep the top-level fields **provider**, **model** and **input**. Use the model's own schema inside input. Treat everything inside input as data you are willing to send. Keep prompts, reference links, receipts and results private.

## Submit only after approval

Check the actual provider account, model, cost, permissions and exact request with the maker first. Set **FAL_KEY** or **REPLICATE_API_TOKEN** in the local environment using a secret manager. Do not put credentials in a request file, command line, agent prompt or tracked file. TARDI has no built-in billing limit. Use provider-side spending controls.

The following command can spend money. It makes one submission and reserves a new local receipt before the network call.

```sh
uv run tardi take work/take01.json --submit work/take01.receipt.json
```

Check the existing job once with

```sh
uv run tardi status work/take01.receipt.json
```

Only run status again if the job is still pending. The usual video result is an expiring URL. For other output formats, use the provider dashboard. Save the original returned video under work/ and review it before referencing it in a recipe. Never publish signed URLs or send the API token to a media URL.

If the submission times out, the receipt is uncertain. Check provider history and charges before deciding whether to submit again. Reusing a receipt path is blocked. A different receipt path can incur a duplicate charge. Tests use mocked responses. No paid generation is part of CI.

## ComfyUI is optional

TARDI doesn't include or require [ComfyUI](https://github.com/Comfy-Org/ComfyUI), and no ComfyUI output appears in *Soft Fault*. Consider it if you already run local models, need footage to stay on your machine, or want pose, depth or mask control. Export a clip and use it in TARDI like any other footage.
