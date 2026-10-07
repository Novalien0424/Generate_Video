/**
 * video-timeline.ts — copy into a Remotion project's src/ (Remotion engine path only).
 *
 * MV mode: reads scripts/analyze_music.py (timeline.json) and scripts/align_lyrics.py (lyrics.json).
 * Explainer mode: reads scripts/narrate.py (scenes.json, captions.json) — see useNarration() below. Every musical time is kept in float seconds and converted from the current
 * frame at the last moment, so rounding never accumulates across a 4-minute song.
 *
 *   import timeline from "../public/timeline.json";
 *   import lyrics from "../public/lyrics.json";
 *   const m = useMusic(timeline as Timeline, lyrics as LyricsDoc);
 *   const scale = 1 + 0.08 * m.pulse("kick");          // bass-reactive punch
 *   if (m.section.level === "high") { ... }             // chorus treatment
 *   <Lyric line={m.lyric?.line} progress={m.lyric?.wordProgress} />
 *
 * Set the composition length from the song (calculateMetadata):
 *   durationInFrames: Math.round(timeline.duration_sec * fps)
 */
import { useCurrentFrame, useVideoConfig } from "remotion";

export type Section = { id: string; start: number; end: number; level: "low" | "mid" | "high"; energy_db: number; beats: number };
export type KeyMoment = { t: number; type: "surge" | "breakdown" | "peak_section" | "silence"; db?: number; until?: number; section?: string };
export type Timeline = {
  schema: string;
  duration_sec: number;
  fps: number;
  tempo: { bpm: number; period_sec: number; steady: boolean; octave_ambiguous: boolean };
  beats_sec: number[];
  downbeats_sec: number[];
  sections: Section[];
  key_moments: KeyMoment[];
  onsets: { kick: [number, number][]; snare: [number, number][]; hihat: [number, number][]; accents: [number, number][] };
  energy: { hz: number; values: number[] };
  vocal_regions: [number, number][] | null;
};
export type LyricWord = { text: string; start: number; end: number; how: "exact" | "approx" | "interp"; space_after?: boolean };
export type LyricLine = { i: number; section: string | null; backing: boolean; text: string; start: number; end: number; words: LyricWord[]; confidence: number };
export type LyricsDoc = { lines: LyricLine[] };

/** Index of the last element ≤ t in a sorted array (-1 if none). Binary search. */
export const lastIndexAtOrBefore = (xs: number[], t: number): number => {
  let lo = 0, hi = xs.length - 1, ans = -1;
  while (lo <= hi) {
    const mid = (lo + hi) >> 1;
    if (xs[mid] <= t) { ans = mid; lo = mid + 1; } else hi = mid - 1;
  }
  return ans;
};

export const secToFrame = (t: number, fps: number): number => Math.round(t * fps);

export type BeatInfo = { index: number; phase: number; sinceBeat: number; bar: number; beatInBar: number; isDownbeat: boolean };

/** Where are we in the beat grid? phase 0→1 between this beat and the next. */
export const beatAt = (tl: Timeline, t: number): BeatInfo => {
  const b = tl.beats_sec;
  const i = lastIndexAtOrBefore(b, t);
  if (i < 0) return { index: -1, phase: 0, sinceBeat: Infinity, bar: -1, beatInBar: -1, isDownbeat: false };
  const next = i + 1 < b.length ? b[i + 1] : b[i] + tl.tempo.period_sec;
  const bar = lastIndexAtOrBefore(tl.downbeats_sec, t);
  const barStart = bar >= 0 ? tl.downbeats_sec[bar] : 0;
  const beatInBar = Math.max(0, i - lastIndexAtOrBefore(b, barStart - 1e-3) - 1);
  return { index: i, phase: (t - b[i]) / Math.max(1e-6, next - b[i]), sinceBeat: t - b[i], bar, beatInBar,
           isDownbeat: bar >= 0 && Math.abs(b[i] - barStart) < 1e-3 };
};

export const sectionAt = (tl: Timeline, t: number): Section =>
  tl.sections[Math.max(0, lastIndexAtOrBefore(tl.sections.map((s) => s.start), t))];

/** Song loudness 0..1, linearly interpolated from the 10 Hz curve. */
export const energyAt = (tl: Timeline, t: number): number => {
  const v = tl.energy.values, x = t * tl.energy.hz;
  const i = Math.max(0, Math.min(v.length - 2, Math.floor(x)));
  const f = Math.max(0, Math.min(1, x - i));
  return v.length ? v[i] * (1 - f) + v[i + 1] * f : 0;
};

/** Decaying envelope (1 at a hit → 0) for kick/snare/hihat/accents, scaled by hit strength. */
export const pulseAt = (tl: Timeline, kind: keyof Timeline["onsets"], t: number, decaySec = 0.18): number => {
  const hits = tl.onsets[kind];
  const i = lastIndexAtOrBefore(hits.map((h) => h[0]), t);
  if (i < 0) return 0;
  const dt = t - hits[i][0];
  return dt > decaySec * 4 ? 0 : hits[i][1] * Math.exp(-dt / decaySec);
};

export type LyricState = { line: LyricLine; wordIndex: number; wordProgress: number; lineProgress: number } | null;

/** Active lead (non-backing) lyric line, current word and fill progress. */
export const lyricAt = (doc: LyricsDoc | undefined, t: number, includeBacking = false): LyricState => {
  if (!doc) return null;
  const line = doc.lines.find((l) => (includeBacking || !l.backing) && t >= l.start && t < l.end);
  if (!line) return null;
  const w = lastIndexAtOrBefore(line.words.map((x) => x.start), t);
  const word = line.words[Math.max(0, w)];
  const wp = w < 0 ? 0 : Math.min(1, (t - word.start) / Math.max(1e-3, word.end - word.start));
  return { line, wordIndex: w, wordProgress: wp, lineProgress: (t - line.start) / Math.max(1e-3, line.end - line.start) };
};

/** One hook for compositions: everything about "now" in the song. */
export const useMusic = (tl: Timeline, lyrics?: LyricsDoc) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  return {
    t,
    beat: beatAt(tl, t),
    section: sectionAt(tl, t),
    energy: energyAt(tl, t),
    pulse: (kind: keyof Timeline["onsets"] = "kick", decaySec?: number) => pulseAt(tl, kind, t, decaySec),
    lyric: lyricAt(lyrics, t),
    inVocals: !!tl.vocal_regions?.some(([a, b]) => t >= a && t < b),
  };
};

// ---------------------------------------------------------------- explainer mode (narration is the clock)
export type Scene = { id: string; title: string; text: string; audio_start: number; audio_end: number;
  span_start: number; span_end: number; span_sec: number; speech_sec: number };
export type ScenesDoc = { duration_sec: number; lang: string; scenes: Scene[] };
export type Caption = { scene: string; text: string; start: number; end: number };
export type CaptionsDoc = { lines: Caption[] };

/** Scene whose span contains t (spans tile 0 → duration, so there is always one). */
export const sceneAt = (doc: ScenesDoc, t: number) => {
  const i = Math.max(0, lastIndexAtOrBefore(doc.scenes.map((s) => s.span_start), t));
  const s = doc.scenes[i];
  return { index: i, scene: s, local: t - s.span_start, progress: (t - s.span_start) / Math.max(1e-3, s.span_sec),
           speaking: t >= s.audio_start && t < s.audio_end };
};

export const captionAt = (doc: CaptionsDoc | undefined, t: number): Caption | null =>
  doc?.lines.find((c) => t >= c.start && t < c.end) ?? null;

/**
 * Explainer hook. Build each scene as its own component and mount it in a <Sequence> at
 * from={Math.round(scene.span_start * fps)} durationInFrames={Math.round(scene.span_sec * fps)}:
 * the visuals then always last exactly as long as the voice took.
 */
export const useNarration = (scenes: ScenesDoc, captions?: CaptionsDoc) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  return { t, ...sceneAt(scenes, t), caption: captionAt(captions, t) };
};
