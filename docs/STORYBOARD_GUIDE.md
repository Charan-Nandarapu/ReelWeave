# Contextual visual storytelling

A storyboard connects a narration sequence to a sequence of visual scenes. ReelWeave
requests 4–6 scenes and validates that each narration excerpt appears exactly in the
voiceover and in the same order.

## Three visual modes

### Literal
Use when narration discusses a visible subject or process. Example: industrial
robot assembly narration → search for industrial robotic assembly footage.

### Comparative
Use when narration contrasts outcomes, capability or behaviour. Example: compare a
well-performing model with a poor one using clearly contrasting visual metaphors.

### Metaphorical
Use when a concept is abstract. Example: a system becoming confused could be shown
with a visual analogy for confusion.

## Rules of thumb

- Keep excerpts exact and consecutive.
- Give each scene one concrete, searchable visual idea.
- Use meaningful visuals rather than generic technology montages.
- Let humour and metaphor support the message.
- Do not imply that a metaphor is documentary evidence.
- Avoid implying that real people, organizations or products did something that the
  source does not support.
- Use visual variety while maintaining one coherent story arc.

## Example

```json
[
  {
    "narration": "A language model predicts the next token from the context it receives.",
    "visual_query": "words appearing one by one on a computer display",
    "visual_type": "video"
  },
  {
    "narration": "Small changes in context can change the response.",
    "visual_query": "two branching paths from one starting point",
    "visual_type": "video"
  }
]
```
