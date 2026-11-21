# Configurable Pi 4 low-memory playback: in-place evidence

Date: 2026-11-21. Source: reviewed working-tree memory-mode changes; not a
released image or fresh-card qualification.

## Hardware and scope

- Raspberry Pi 4 Model B with 4 GB physical RAM and existing configured Buildroot
  card; Linux 6.12.61-v8, mpv 0.40.0, H.264 V4L2 M2M copy decoding.
- Firmware total_mem=1024 temporarily capped this board; Linux reported
  927,000 KiB (about 905 MiB) usable RAM. This is not an actual 1 GB board.
- VC4 CMA remained 512 MiB throughout. No CMA reduction, swap, zram, resolution
  reduction, feature removal or recovery-service removal was necessary.
- Normal and Low memory were compared on the same 720p H.264 channel and
  1080p50 HDMI output, preserving saved volume/mute, channels and credentials.

## Findings and resulting policy

After a fresh player start and cache warm-up on the unrestricted 4 GB device,
Normal mpv PSS was approximately 189–193 MiB, versus 69–70 MiB for Low memory.
Normal packet-cache occupancy was approximately 96 MiB; Low memory was about
2–3 MiB. Both retained advancing video/audio, hardware decoding and a roughly
one-second live startup cushion. These are short samples, not endurance maxima.
The original already-used player had approximately 413 MiB PSS; restarting alone
also reduces high-water allocations, so that figure is not a controlled savings
comparison.

The initial 24/8 MiB archive forward/backward proposal passed basic controls but
failed a stricter five-forward burst-seek target check. Exact seeks preload
15 seconds before the target, exceeding that forward budget on high-bitrate HD.
The final policy therefore retains **64 MiB forward and 8 MiB backward** for
archive readers. Raw live/YouTube use 16/0 MiB, without backward seek retention.
The owned mpv receives glibc arena/trim limits. USB RAM segments retain the
existing 64 MiB/20-second policy.

Testing also found that Return to live shares the archive reload callback.
The final code explicitly restores the raw-live limits and one-second
read-ahead on that transition, covered by a regression test and an installed
mpv property check.

## Capped-device checks

- Boot and playback readiness recovered after applying the cap. Auto resolved
  to Low memory from actual MemTotal.
- Nine timed changes across Das Erste HD, DF1 HD and RTL Television completed,
  using H.264 hardware decoding or the existing MPEG-2 SD software/filter policy.
  Main audio and filter checks passed; at most one subscription was observed.
  No sampled cache pauses occurred in the three-second post-switch windows.
  Some 720p switches recorded rendering drops, so no zero-drop claim is made.
- USB virtual-remote controls passed pause-position preservation, backward/
  forward seeking, resume, live return, overlay navigation, one-minute rolling
  retention and paused expiry. The temporary duration marker was restored.
- Real Chrome decoded HD video at 1280×720 and SD preview at 640×360, with
  decoded audio and no browser video errors. Both preview sessions stopped.
- With the final 64/8 MiB archive policy, burst seeks passed five-forward,
  five-backward, alternating and single-backward target checks while paused.
  Sampled target errors were 0–0.08 seconds; settle times were 1.37–3.31 seconds.
- Return-to-live properties verified 16 MiB forward, zero backward, seekable
  cache off and one-second read-ahead, with H.264 hardware decoding active.
- A final post-seek snapshot had 264,112 KiB available RAM (about 258 MiB) and
  mpv PSS 190,233 KiB (about 186 MiB), reflecting retained archive high-water
  allocations. No kernel OOM events were observed during capped testing.
- An earlier 40-sample, five-second-interval monitor of the initial candidate
  recorded minimum available RAM 265,504 KiB with no player errors. Those
  samples must not be treated as endurance results for the final archive policy.

## Reproduction tools

Use the boot-cap/rollback procedure in [Operations](../../doc/operations.md#low-memory-playback).
Run installed-device checks with PYTHONPATH=/opt/satip and
SATIP_RUNTIME_ROOT=/run, without starting another HDMI player:

- validation/measure_switching_on_pi.py with --confirm-interrupt, channels
  Das Erste HD / DF1 HD / RTL Television, --rounds 3 and --settle-seconds 3.
- validation/exercise_timeshift_controls_on_pi.py.
- validation/measure_timeshift_seeking_on_pi.py with --confirm-interrupt,
  --cycles 1 and --wait-seconds 65.
- validation/check_preview_browser.cjs with explicit receiver URL, selected
  saved service UUIDs, interrupt confirmation and an isolated Chrome profile.

Virtual controls require the already-installed uinput module to be loaded.
Ordinary Python/unit/UI tests remain isolated; live checks are explicit opt-in.
Private rollback archives and raw measurements remain on the development device,
not in the public repository.

## Remaining qualification

Actual 1 GB hardware, overnight endurance, physical HDMI picture/sound, 1080i
field-timing qualification, surround audio, live YouTube, scan/import and backup/
restore/recovery under the cap were not fully qualified in this session.
Existing isolated tests cover settings persistence, old-client merges, cache
isolation, archive/live transitions and configuration-backup schema validation.
No new image was built. The temporary boot cap is restored after testing; the
software Low memory setting remains available for further testing.
