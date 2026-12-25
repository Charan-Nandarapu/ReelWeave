# Content queue format

ReelWeave uses CSV by default so a new user can run it without a database or external spreadsheet account.

Copy `examples/content_queue.example.csv` to `data/content_queue.csv`.

| Column | Required | Purpose |
|---|---|---|
| `content_id` | Yes | Stable unique ID for intermediate and output filenames |
| `topic` | Yes | Subject of the video |
| `verified_facts` | Yes | Facts reviewed by the operator; separate multiple facts with semicolons or newlines |
| `source_url` | Recommended | Source used to review the facts |
| `language` | Optional | Intended narration language |
| `status` | Yes | `PENDING` or `RETRY` items are selected |
| `generated_script` | Optional | Reserved for integrations that persist generated output |
| `notes` | Optional | Operator notes |

## IDs

IDs are not fixed to a numbering pattern. Examples include `sample-ai-explainer-001`, `robotics_story_v2`, or `how-llms-work`. They must contain only letters, digits, underscores, or hyphens and must be unique in the queue.

## Review expectations

The script prompt treats `verified_facts` as the only factual input. It cannot independently verify those facts. Check the original sources, dates, names, numbers, and context before moving a queue item forward.

The current local preview runner reads pending rows but does not rewrite queue status or upload results. You can implement state persistence in your preferred queue backend.
