# Video Caption Editor: cut, caption and reframe footage, add music, and record app demos with Claude

Turns recorded footage into a finished video: pauses out, face in frame, captions word by word, sound at the right level. It also fits music to a finished video and films a demo of your web app. No editing app, and no upload to an editing service.

## What to ask

- "Cut the pauses out of this talking-head video and add captions"
- "Put the list up next to me while I say it"
- "Find the three best clips in this podcast and make them vertical"
- "My iPhone video looks washed out, fix it"
- "Make this video smaller without it looking bad"
- "Fit this song to my video and land the drop at 12 seconds"
- "Record a demo of my app that zooms in on each click"

## Install

In Claude Code, this installs all eleven skills:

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

**Can Claude record a product demo of my website or app?**
Yes, if it runs in a browser. You or Claude write the steps in a short file. It clicks and types like a person, the camera moves to what changed, and the same file films it again after you change the app. Example: [the repair board](../ui-motion).

**Can it make a song fit the exact length of a video?**
Yes. It cuts or repeats the song on bar lines, keeps the real ending when that fits, and can land the big moment on a second you choose. It was tested on a made-up song with a steady beat, at 27, 40 and 95 seconds. Songs that change tempo need a closer look.

**What does it need?**
ffmpeg and Python. It installs OpenCV to find faces, faster-whisper for the words, librosa to find the beat and Playwright to film a web app. To make a video from nothing, use [motion-graphics-studio](../motion-graphics-studio).

## Files

Instructions: [SKILL.md](SKILL.md). Included: `scripts/cut.py` (cut, crop, captions, HDR to normal color, loudness), `scripts/words.py` (speech to timed words), `scripts/present.py` (lists, numbers and pictures above a person talking), `scripts/finish.py` (music, narration and sound effects), `scripts/record.mjs` and `scripts/demo.py` (film a web app).

License: MIT. Part of [Claude creative skills](../../README.md).
