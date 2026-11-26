# Voice

Scripts go here as `voice/<name>.txt`. The workflow "Make the voice (ElevenLabs)" reads one script,
asks ElevenLabs to speak it with the channel voice, and saves `voice/<name>.mp3` next to it.

Needs two repository secrets: `ELEVENLABS_API_KEY` and `ELEVENLABS_VOICE_ID`.
