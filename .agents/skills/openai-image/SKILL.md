---
name: openai-image
description: Prepare OpenAI still assets for video, including reference plates, consistent series and Images API batches.
---

# OpenAI stills

Use the [project contract](../../../skills/opus-video-pipeline/references/project-contract.md). For ordinary stills and edits use the built-in `imagegen` skill and `image_gen`, following its reference and transparency rules. Preserve the original, prompt and chosen asset. A still-image approval covers only stills.

Compose for the final crop, including space for action and type. Choose an anchor image for a series and edit from it to avoid accumulated drift. Check identity, eyeline, lens, light direction and edge detail across shots. Render exact titles, interface evidence and brand assets from authoritative sources. Build any requested motion with real scene geometry or articulated layers.

For an explicitly selected Images API route, use the [maintained workflow](../../../skills/openai-image/SKILL.md) for the standing stills approval, model choices and ledger. Check current availability when selecting a model. Ask before substituting a different requested route.

Run `.venv-mv/bin/python skills/openai-image/scripts/oai_image.py --help`. Inspect `gen --dry-run` or `edit --dry-run` offline. Use `--project` and versioned paths. In `batch` put the base first and verify any existing files skipped on resume. Some POST failures retry and the ledger records completions only. Check saved files and account usage after uncertainty. Record total spend and protect private prompts, errors and credentials.
