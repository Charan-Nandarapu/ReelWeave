# Content queue

Copy `examples/content_queue.example.csv` to `data/content_queue.csv`.

| Column | Required | Description |
|---|---|---|
| `content_id` | Yes | Stable unique ID for filenames and intermediate artefacts |
| `topic` | Yes | Video subject |
| `verified_facts` | Yes | Operator-reviewed claims; separate facts using semicolons or newlines |
| `source_url` | Recommended | Original material used to check the facts |
| `language` | Optional | Intended narration language |
| `status` | Yes | `PENDING` or `RETRY` items are selected |
| `generated_script` | Optional | Reserved for queue integrations |
| `notes` | Optional | Operator notes |

Content IDs are not tied to a numbering pattern. Examples: `ai-explainer-001`,
`robotics_story_v2`, `how-llms-work`. IDs must contain only letters, digits,
underscores or hyphens and must be unique.

The script generator treats supplied facts as its only factual input. It does not
independently verify them. Check original sources, dates, names, numbers and
qualifications before generation and before publication.

The included local preview reads pending rows but does not rewrite queue status.
Add persistence or a different queue backend if you need status synchronization.
