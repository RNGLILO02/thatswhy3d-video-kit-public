---
name: shot-planning
description: Plan a 9:16 shot list with durations, captions, and camera moves before any render. Use when turning a storyboard into shots.json.
---

# Shot planning

`examples/cinematic-stills/shots.json` is the pattern. `docs/treatment-storyboard.md` is the scene list it came from.

## Shape

```json
{
  "format": {"width": 1080, "height": 1920, "fps": 30, "frames": 1170},
  "total_duration_s": 39,
  "disclaimer": "Educational visualization · not medical advice",
  "look_bible": {"lens": "", "grade": "", "lighting": "", "negative": ""},
  "shots": []
}
```

Each shot needs `id`, `start_frame`, `duration_s`, `caption`, `camera_move`, `transition_out`, `filename`, and `flow_prompt`. `start_frame` is the running sum of earlier durations times fps. Frame 0 is the first frame. The end frame is exclusive.

## Timing

Keep the film inside the range you were given (the cinematic edit is 30–40 s, the procedure ad is 15–20 s). Commercial beats are about 0.8–2 s. Holds for credits and disclaimers are at least 1.5 s, and the procedure ad keeps the disclaimer on every frame.

## Safe areas

Type sits inside 84 px side margins on the cinematic edit and 60 px on the procedure ad. Leave the top ~150 px and the bottom ~250 px for platform chrome, except a small disclaimer. Do not put the point of interest under the type. Say that in the image prompt: subject in the middle band, 10% crop room at the sides.

## Negatives

Write the negatives once in `look_bible.negative` and repeat them on every still prompt: no text, logos, faces, blood, identifiers, or malformed tools. The image tool will otherwise draw labels you then have to hide.

## Do not start the render

A planning pass writes the shot list and the render brief. It does not generate images and it does not call HyperFrames.
