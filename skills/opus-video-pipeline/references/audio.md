# Audio tiers — code/local demo → paid final (checked 2026-10-15)

Policy is in [cost-policy.md](cost-policy.md): demos use only the left column. The right column
needs the user's OK of the demo and is called explicitly.

| Role | Demo (free, local or code) | Final (paid, explicit) |
|---|---|---|
| zh-TW narration | `edge-tts` HsiaoChen / YunJhe / HsiaoYu: the only free voices with a real Taiwan accent; unofficial, so demo only. Offline: macOS `say` Meijia. Local neural: BreezyVoice (MediaTek's Taiwan CosyVoice; inline bopomofo fixes `好[:ㄏㄠ3]`; needs a ~5 s reference clip; own Python 3.10 env, CPU) or VoxCPM2 clone (~8 GB, MPS) | Azure TTS with the same zh-TW neural voices (licensed, no accent surprise vs the demo), or ElevenLabs `eleven_v4` with a Taiwan-accent voice. Pick by the blind A/B below |
| English narration | Kokoro (installed, via HyperFrames `tts`) or `say` | ElevenLabs `eleven_v4` (~$0.08 / 1k chars ≈ $0.07/min) |
| Song with vocals | ACE-Step 1.5 sketch (references/songwriting.md §3) | Suno v6 on the user's plan (exported by hand) |
| Instrumental bed | Tone.js rendered offline (`Tone.Offline` in headless Chrome); Stable Audio 3 Small (Mac support unverified). MusicGen (CC-BY-NC) is not installed | Suno v6 instrumental or ElevenLabs Music |
| SFX | Local libraries / Stable Audio 3 Small | ElevenLabs SFX v2 |

Prices and model ids change: confirm them on the provider's pricing/docs page before quoting a batch.

Not usable here:

- Google Chirp 3 HD: no cmn-TW.
- Qwen3-TTS, IndexTTS2, Kokoro zh: mainland accent.
- MiniMax Music API: closed to new users.
- Unofficial Suno API wrappers.

## Blind A/B before any final voice spend

1. Generate the same two sentences from the script with the free demo voice and with each paid
   candidate. Paid samples are a few hundred characters; quote them first.
2. Name the files A/B/C with no provider in the name, and give them to the user.
3. The user picks. Record the voice id, model, provider and the user's note in BRIEF.md. Then quote
   the full batch (script characters × rate) and wait for the user's OK.

## Final voice through `narrate.py --engine cmd`

Keys are read at call time with `scripts/secret.sh` (exported variable → owner-only `.env` →
Keychain), so the key never sits in Claude Code's environment, where skills could auto-detect it.
Never run `secret.sh` bare: it prints the key. The output may be MP3: narrate re-encodes `{out}` to
WAV. JSON braces are doubled because the template goes through Python `str.format`.

ElevenLabs (untested here: costs money; check the model id in the current docs):

```bash
narrate.py --script $P/SCRIPT.md --work $P/work --engine cmd --voice <voice_id> --cmd-template \
 'jq -Rs "{{text: ., model_id: \"eleven_v4\"}}" {text_file} | curl -sf -X POST "https://api.elevenlabs.io/v1/text-to-speech/{voice}?output_format=mp3_44100_192" -H "xi-api-key: $(bash skills/opus-video-pipeline/scripts/secret.sh ELEVENLABS_API_KEY)" -H "Content-Type: application/json" -d @- -o {out}'
```

Azure TTS needs SSML with XML-escaped text. When it is first chosen, write a 20-line wrapper
(`scripts/tts_azure.py --text-file --voice --out`, getting `AZURE_SPEECH_KEY` / `AZURE_SPEECH_REGION` via `secret.sh`)
and test it on one sentence.

Re-voice a single scene with `--scene S03` to save characters.

## Mixing (compose.py already does this)

- Loudness: −14 LUFS integrated, −1 dBTP (YouTube; also a safe single master for Reels and TikTok).
  Use `--tp -1.5` if the AAC encode overshoots.
- Bed: −20 dB, side-chain ducked (ratio 8, attack 20 ms, release 400 ms).
- Clean a recorded voice before use: high-pass ~80 Hz, de-ess, ~3:1 compression. See the cleanup
  chain in `videos/hemorrhoid-surgery-tw/AUDIT.md`.
