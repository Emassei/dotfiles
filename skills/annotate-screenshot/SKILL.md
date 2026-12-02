---
name: annotate-screenshot
description: Let the user take a screenshot and draw on it with Flameshot, then read the annotated image. Use when the user wants to point at something on screen, mark up a UI/bug/layout, or says "let me screenshot this", "I'll circle it", or asks for the annotate/screenshot tool.
---

Run `annotate.sh`, which sits in the same directory as this SKILL.md. It opens Flameshot's capture overlay (X11). The user selects a region, draws arrows/boxes/text, then confirms. The PNG path is printed to stdout.

```bash
<directory of this SKILL.md>/annotate.sh
```

- Run it in the foreground with a generous timeout. The user is working in the overlay; do not background it.
- In Flameshot the user must press Enter (or click the checkmark) to finish. Esc cancels.
- Exit code 1 means cancelled or empty. Say so and ask what they want, don't retry.
- On success, view the PNG at the printed path with your image-capable read tool. Then respond to it and the user's accompanying message.
- Flameshot opens on the monitor under the cursor, so the script moves the cursor to a different monitor than the one the terminal is on (and restores it after). Use `-m N` (index from `xrandr --listmonitors`) to pick one explicitly. With a single monitor it just uses that one.
- Optional: pass a path as the last argument to keep the file somewhere specific. Default is a temp file in /tmp.
- Briefly describe what you see (including the annotations) before acting, since marks can be ambiguous.
- If the harness cannot view images, tell the user and give them the path.
