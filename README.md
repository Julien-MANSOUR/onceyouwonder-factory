# onceyouwonder video factory

Makes one finished vertical video (voice, captions, animation, sound) with one command, on a computer or on GitHub's cloud.

    ./make_video.sh episodes/portal 35.2 37

Arguments: the episode folder, the second where the voice must end, the film length in seconds.
The result is in `episodes/<name>/out/deliver/<name>.mp4`, with a word check in `out/words_check.txt`.

## Test on GitHub (no posting, no keys)

Open the repository on github.com, tab **Actions**, choose **Test video (no posting)**, press **Run workflow**.
After about 15 minutes, open the finished run and download **test-video**.

## What is not here yet

- Automatic ideas and scripts (needs a Claude API key).
- Automatic posting (needs a Metricool key).
- A daily timer.
