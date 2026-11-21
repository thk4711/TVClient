# Time-shift seek observations — 20 November 2026

Historical software checks copied from the living qualification guide. These
observations concern an in-place development installation, not acceptance of a
qualified image. An exact source commit and image digest were not recorded in
the original summary; do not infer them from this document's Git commit.
Private raw measurements were not copied or published.

## Native input and short-session checks

An isolated virtual-input check on the development Pi also forced a real kernel
queue overflow while Right remained held. Repeats continued after key-state
resynchronization, accelerated after two seconds and reset on release/repress.
This validates native evdev recovery without controlling TV; it does not prove
that overflow caused the originally reported physical-remote stall.
The updated player also confirmed all eight ZDF HD forward/backward/alternating
burst targets across two pause/resume cycles, with unchanged capture identity
and paused seek state. These are software position checks, not physical
picture/audio acceptance or a long-history accelerated-hold qualification.

## Longer-history checks


A Pi 4/ZDF HD checkpoint on 20 November 2026 exercised the existing paused USB
session with 44.6 minutes of retained history (3.88 GiB), positioned 26.7 minutes
behind live. Eight current-session cycles covered 32 five-forward, five-backward,
alternating and single-backward cases. All requested positions were confirmed,
with no lost presses, capture/player restart or new capture/copier/seek failure.
Cleanup restored the starting position, pause state and volume while USB capture
continued. No service restart or Return to live was used.

| Measurement | Median | Range |
|---|---:|---:|
| Controller cache-hit seek | 0.219 s | 0.121–0.358 s |
| Controller cache-miss reader handover/target confirmation | 0.746 s | 0.707–0.822 s |
| Five forward presses, +50 s | 1.362 s | 1.319–1.436 s |
| Five backward presses, −50 s | 1.929 s | 1.880–2.007 s |
| Alternating presses, net +10 s | 1.611 s | 1.586–1.653 s |
| Single backward press, −10 s | 0.779 s | 0.743–0.853 s |

Burst timings include event generation and 0.4 seconds of stable-position
confirmation; they are not individual seek or first-visible-picture times.
The earlier short-session burst medians were respectively 1.438, 2.046, 1.427
and 0.999 seconds: this checkpoint did not reproduce the large progressive
slowdown. Unchanged timeline refresh at 1,396 retained segments had a 0.039 ms
median, consistent with the bounded cached-refresh cost.

This is evidence that the fixes helped in this longer session, not a controlled
same-history pre/post latency comparison, a full one-hour soak, sustained
playing/resume qualification or physical HDMI/audio acceptance. The pre-update
baseline dropped two of five forward presses, so its failed target timeout is
not a valid latency comparison. Repeatedly seeking this area also warms USB
file data; unrelated cold-history seeks and slow media may still take longer.
Private raw measurements remain on the development receiver and were not
reviewed or included in this public summary.
