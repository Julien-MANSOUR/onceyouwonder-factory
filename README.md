# onceyouwonder video factory

From an idea to a finished vertical video, online, with no computer left on.

- `brain/` asks Claude to choose a subject, check it on the web and write the story (`brain.py`, rules in `rules.md`).
- `engine/` turns a story into a video: voice, captions, animated scenes, sound (`make_video.sh story.json`).
- `stories/` keeps every story that was made, with its caption, hashtags, sources and cost.

## Make one video by hand

Tab **Actions**, workflow **Make a video (brain + factory, no posting)**, button **Run workflow**.
Leave the subject empty to let the brain choose, or type one. The video, caption and a contact sheet are in the run's **Artifacts**.

## Not here yet

- Automatic posting (Metricool).
- The daily timer.
