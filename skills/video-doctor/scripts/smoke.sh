#!/usr/bin/env bash
# Prove the install by making a sample film of a few seconds, offline: voice -> timing -> HyperFrames render -> mix -> verify.
#   bash skills/video-doctor/scripts/smoke.sh [--manim]        (or ./setup.sh --smoke)
#   --manim   also render one small Manim scene
# Runs with every API key taken out of its environment: a finished file proves that no step needs one.
# Works in a new temporary folder and prints where the film is. Voice: macOS `say`; a computer without it gets a plain
# tone, because the free online voice (edge-tts) needs the network. Nothing is downloaded once ./setup.sh has run.
set -uo pipefail
MANIM=0
case "${1:-}" in
  --manim) MANIM=1 ;;
  "") ;;
  *) sed -n '2,7p' "$0" | sed 's/^# \{0,1\}//'; [[ "$1" == -h || "$1" == --help ]] && exit 0; exit 2 ;;
esac
HERE="$(cd "$(dirname "$0")" && pwd)"
SK="$(cd "$HERE/../../opus-video-pipeline/scripts" && pwd)"
# shellcheck source=../../opus-video-pipeline/scripts/env.sh
. "$SK/env.sh"
SAMPLE="$HERE/../sample"
GSAP="$HERE/../../course-kit/lib/gsap.min.js"
D="${TMPDIR:-/tmp}"; T="$(mktemp -d "${D%/}/video-smoke.XXXXXX")"
mkdir -p "$T/work" "$T/film" "$T/logs"
export HYPERFRAMES_SKIP_SKILLS=1 HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_NO_UPDATE_CHECK=1 PYTHONDONTWRITEBYTECODE=1
export npm_config_prefer_offline=true
KEYS="$(env | sed -nE 's/^([A-Z0-9_]*(API_KEY|AUTH_TOKEN|API_TOKEN|API_SECRET)|FAL_KEY|HF_KEY|AZURE_SPEECH_KEY|HF_CREDENTIALS)=.*/\1/p')"
[[ -z "$KEYS" ]] || unset $KEYS
: > "$T/empty.env"; export VIDEO_ENV="$T/empty.env" DELEGATE_HOME="$T"

step() { # <label> <command...>: quiet when it works, the end of its log when it does not
  local label="$1" log t0=$SECONDS; shift
  log="$T/logs/${label// /-}.log"
  if "$@" >"$log" 2>&1; then printf '  \033[32m ok \033[0m %-8s %s s\n' "$label" "$((SECONDS - t0))"
  else
    printf '  \033[31mFAIL\033[0m %-8s log: %s\n' "$label" "$log"; tail -8 "$log" | sed 's/^/       /'; exit 1
  fi
}
page() { # fill the sample page with the measured timing of the voice
  "$VIDEO_PYTHON" - "$SAMPLE/index.html" "$T/work/scenes.json" "$T/film/index.html" <<'PY'
import json, sys
page, timing, out = sys.argv[1:]
t = json.load(open(timing, encoding="utf-8"))
text = open(page, encoding="utf-8").read()
text = text.replace("__DURATION__", str(t["duration_sec"])).replace("__BOUNDARY__", str(t["scenes"][1]["span_start"]))
open(out, "w", encoding="utf-8").write(text)
PY
}
manim_scene() {
  cat > "$T/scene.py" <<'PY'
from manim import *
class Smoke(Scene):
    def construct(self):
        self.play(Create(Circle(color=BLUE).set_fill(BLUE, 0.8)), run_time=1)
PY
  "$VIDEO_PYTHON" -m manim -ql --fps 30 --media_dir "$T/manim" "$T/scene.py" Smoke
}

echo "sample film ($VIDEO_ENGINE, working in $T)"
VOICE=""
command -v say >/dev/null && VOICE="$("$VIDEO_PYTHON" "$SK/free_voice.py" choose --lang en --voice say 2>/dev/null | sed 's/^say://')"
if [[ -n "$VOICE" ]]; then
  step voice "$VIDEO_PYTHON" "$SK/narrate.py" --script "$SAMPLE/SCRIPT.md" --work "$T/work" --engine say --voice "$VOICE"
else
  echo "       no offline voice here: the sample gets a tone instead"
  step voice "$VIDEO_PYTHON" "$SK/narrate.py" --script "$SAMPLE/SCRIPT.md" --work "$T/work" --engine cmd \
    --cmd-template 'ffmpeg -v error -y -f lavfi -i "sine=frequency=220:duration=3,tremolo=f=4:d=0.7" {out}'
fi
step page page
cp "$GSAP" "$T/film/gsap.min.js"
# The engine renders one film at a time per user: this one waits its turn when another is rendering.
step render npx -y "$VIDEO_ENGINE" render "$T/film" --quality draft --fps 30 --workers 1 --output "$T/raw.mp4"
step mix "$VIDEO_PYTHON" "$SK/compose.py" --video "$T/raw.mp4" --voice "$T/work/narration.wav" --offset 0 \
  --subs "$T/work/captions.srt" --subs-mode soft --out "$T/sample.mp4"
step verify "$VIDEO_PYTHON" "$SK/verify.py" --final "$T/sample.mp4" --expect-size 1280x720 --expect-fps 30
[[ $MANIM -eq 1 ]] && step manim manim_scene
echo "sample film ready in $SECONDS s, made without any API key: $T/sample.mp4"
