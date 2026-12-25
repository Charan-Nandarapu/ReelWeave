# Contextual visual storytelling

A storyboard connects narration to a sequence of visual scenes. ReelWeave's generator requests 4–6 scenes and the normalizer checks that each scene's narration is an exact excerpt from the voiceover, in the same order.

## Three visual modes

### 1. Literal visuals
Use when the narration discusses a visible object, process, product category, place, or action.

Example: narration about a robot assembling a component → search for industrial robotic assembly footage.

### 2. Comparative visuals
Use when the narration contrasts two systems, behaviours, outcomes, or levels of capability.

Example: narration compares a well-performing model with a poorly performing one → use clearly contrasting visual metaphors, provided the viewer can understand the comparison.

### 3. Metaphorical visuals
Use when an idea is abstract or difficult to depict directly.

Example: narration describes a system getting confused → a visual metaphor for confusion may make the idea more accessible.

## Practical scene-writing rules

- Keep narration excerpts exact and consecutive.
- Give each scene one concrete, searchable visual idea.
- Prefer a visual that communicates the spoken meaning rather than a generic technology montage.
- Make metaphor and humour understandable in context.
- Do not present metaphorical footage as documentary evidence.
- Avoid visuals that imply a person, organization, product, or event did something that the source does not support.
- Use visual variety while preserving one coherent story arc.

## Example storyboard

```json
[
  {
    "narration": "A language model predicts the next token from the context it has received.",
    "visual_query": "abstract sequence of words being predicted on a computer screen",
    "visual_type": "video"
  },
  {
    "narration": "Small changes in context can change the response.",
    "visual_query": "two branching paths from the same starting point",
    "visual_type": "video"
  }
]
```
