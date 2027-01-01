# Video Caption Editor: cut, caption and reframe footage with Claude

Turns recorded footage into a finished video: pauses out, face in frame, captions word by word, sound at the right level. No editing app, and no upload to an editing service.

## What to ask

- "Cut the pauses out of this talking-head video and add captions"
- "Find the three best clips in this podcast and make them vertical"
- "My iPhone video looks washed out, fix it"
- "Make this video smaller without it looking bad"

## Install

In Claude Code, this installs all ten skills:

```
/plugin marketplace add mnueman/claude-creative-skills
/plugin install mnueman-creative-skills@mnueman-skills
```

Only this one, for Claude Code, Codex, Cursor and others:

```bash
npx skills add mnueman/claude-creative-skills --skill video-caption-editor
```

For the Claude app, see the [main page](../../README.md#install).

## Questions

**Can Claude edit a video I already have?**
Yes. It writes down when each word is spoken, decides what stays, and one script cuts, crops, captions and levels the sound in a single pass. Your original file is never changed.

**Does my video get uploaded anywhere for editing?**
The skill doesn't send it to a transcription or editing service. Speech is turned into text on the same computer Claude is working on, which is yours in Claude Code and a cloud workspace in the Claude app.

**How does it turn a wide video into a vertical one?**
It finds the face in each piece and crops around it. The crop holds still inside a piece, because a drifting one looks like a mistake.

**What does it need?**
ffmpeg and Python. It installs OpenCV to find faces and faster-whisper for the words. To make a video from nothing, use [motion-graphics-studio](../motion-graphics-studio).

## Files

Instructions: [SKILL.md](SKILL.md). Included: `scripts/cut.py` (cut, crop, captions, HDR to normal color, loudness), `scripts/words.py` (speech to timed words).

License: MIT. Part of [Claude creative skills](../../README.md).
