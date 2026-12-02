---
name: sketch
description: Pop up a drawing canvas for the user, then read their drawing as an image. Use when the user says "let me draw/sketch this", wants to show a diagram, wireframe, layout or annotation instead of describing it, or asks for the sketch/drawing screen.
---

Run `sketch.py`, which sits in the same directory as this SKILL.md. It opens a drawing window, blocks until the user clicks Send, then prints the PNG path to stdout.

```bash
<directory of this SKILL.md>/sketch.py
```

- Run it in the foreground with a generous timeout (the user may take several minutes). The user is drawing; do not background it.
- Exit code 1 means cancelled or closed. Say so and ask what they want, don't retry.
- On success, view the PNG at the printed path with your image-capable read tool (or attach it however your harness supports images). Then respond to the sketch and the user's accompanying message.
- Optional: `-o path.png` to keep the file somewhere specific. Default is a temp file.
- Describe what you see back briefly before acting on it, since hand-drawn sketches are ambiguous.
- If the harness cannot view images, tell the user and give them the path.
