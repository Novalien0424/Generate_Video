// macOS 27+. Probe first-party playback at 1x, muted. Observed buffers are a
// sampling diagnostic. Use verify.py for full decode, format and audio checks.
import AVFoundation
import CoreVideo
import Foundation
import QuartzCore

func fail(_ reason: String) -> Never {
    FileHandle.standardError.write(Data(("playback: " + reason + "\n").utf8))
    exit(1)
}

let usage = "swift skills/codex-harness/playback.swift LOCAL_MOVIE"
if CommandLine.arguments.dropFirst().first == "--help" { print(usage); exit(0) }
guard CommandLine.arguments.count == 2 else { fail(usage) }
let url = URL(fileURLWithPath: CommandLine.arguments[1]).resolvingSymlinksInPath()
guard ["mp4", "m4v", "mov"].contains(url.pathExtension.lowercased()),
      (try? url.resourceValues(forKeys: [.isRegularFileKey]).isRegularFile) == true
else { fail("expected a local MP4, M4V or MOV file") }

guard #available(macOS 27, *) else { fail("requires macOS 27 or later") }
let item = AVPlayerItem(url: url)
let frames = AVPlayerItemVideoOutput(pixelBufferAttributes: CVPixelBufferAttributes())
item.add(frames)
let player = AVPlayer(playerItem: item)
player.isMuted = true
player.actionAtItemEnd = .pause
var start: Double?
var timeout = CACurrentMediaTime() + 15
var first: Double?
var last = -1.0
var count = 0
var longestStep = 0.0
var waits = 0
var waiting = false
var duration = 0.0
var ended = false

while CACurrentMediaTime() < timeout {
    RunLoop.current.run(until: Date(timeIntervalSinceNow: 0.002))
    if item.status == .failed { fail("AVPlayer could not load or decode this file") }
    guard item.status == .readyToPlay else { continue }
    if start == nil {
        duration = item.duration.seconds
        guard duration.isFinite && duration > 0 else { continue }
        start = CACurrentMediaTime()
        timeout = CACurrentMediaTime() + duration * 1.25 + 15
        player.playImmediately(atRate: 1.0)
    }
    let t = item.currentTime()
    if frames.hasNewPixelBuffer(forItemTime: t) {
        let (picture, time) = frames.pixelBufferAndDisplayTime(forItemTime: t)
        if picture != nil && time.seconds.isFinite && time.seconds > last {
            if first != nil {
                longestStep = max(longestStep, time.seconds - last)
            } else {
                first = time.seconds
            }
            last = time.seconds
            count += 1
        }
    }
    if t.seconds > 0 && player.timeControlStatus == .waitingToPlayAtSpecifiedRate {
        if !waiting { waits += 1 }
        waiting = true
    } else { waiting = false }
    if abs(t.seconds - duration) < 0.0001 && player.rate == 0 {
        ended = true
        break
    }
}
player.pause()
guard let start, let first else { fail("no video samples before timeout") }
let result: [String: Any] = [
    "movie": url.lastPathComponent, "player": "AVPlayer", "rate": 1, "muted": true,
    "ended": ended, "duration": duration, "elapsed": CACurrentMediaTime() - start,
    "first_pts": first, "last_pts": last, "sampled_presentations": count,
    "max_sampled_pts_step": longestStep, "waits_after_clock_started": waits
]
let data = try JSONSerialization.data(withJSONObject: result, options: [.prettyPrinted, .sortedKeys])
FileHandle.standardOutput.write(data)
print("")
if !ended { fail("playback did not reach the end") }
