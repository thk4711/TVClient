# Hardware and compatibility

**Audience: users.** Canonical hardware and supported-capability reference.

[Documentation index](README.md) · [Installation](installation.md) · [User manual](user-manual.md#before-you-begin)

## Hardware checklist

| Item | Requirement or recommendation |
|---|---|
| Computer | Raspberry Pi 4 Model B. The current development device has 4 GB RAM. A configurable low-memory playback profile targets the 1 GB variant, but actual 1 GB hardware does not yet have a published qualification result. Pi 3, Pi 5 and other boards are not supported by this image profile. |
| Power | A reliable Pi 4 USB-C supply rated 5.1 V / 3 A, such as the official Pi 4 supply. USB disks also need adequate power; use their own supply where required. |
| microSD | The card's usable byte capacity must exceed the extracted image size. An 8 GB or larger reputable card is recommended, not a measured hardware minimum. Larger cards do not automatically enlarge the image's data partition. |
| Cooling | A ventilated case and adequate cooling for sustained playback. No exact case/ambient-temperature combination has a published thermal qualification; check temperature and throttling in Status. |
| Display | HDMI TV or AV receiver and a micro-HDMI-to-HDMI cable for a bare Pi 4. The Argon ONE V2 exposes its own HDMI connectors. Normal TV output is 1080p50. |
| Network | Trusted, non-guest home LAN shared with the TV source and setup browser. Ethernet is recommended; Wi-Fi requires a visible WPA/WPA2 Personal network (mixed WPA2/WPA3 must accept WPA2). Open, enterprise and WPA3-only Wi-Fi are unsupported. |
| Setup controls | USB keyboard, required for Wi-Fi-only first boot. A phone, tablet or computer with a browser completes setup. |
| Infrared controls | Apple Remote A1294 plus GPIO23 IR receiver. Reference case: Argon ONE V2 for Pi 4. A separate receiver must be a 38 kHz demodulating part with 3.3 V supply/output; follow the [wiring guide](infrared.md). The packaged map covers ID 0xaa; other IDs require advanced learning. |
| Optional USB history | Dedicated USB storage with a supported ext4 filesystem. USB 3 SSD recommended; no particular disk model or guaranteed retention duration is qualified. Formatting erases the selected disk. |

The current source profile allocates 128 MiB boot, 768 MiB root and 256 MiB data,
plus partition overhead. These are build-profile sizes, not a substitute for
checking the downloaded release's actual extracted image size. A card must fit
that entire image; the ZIP's compressed size is not the required capacity.

The Telestar Digibit Twin with Astra 19.2°E, source 1 and conventional
LNB/multiswitch wiring is the SAT-IP reference setup. This is not a guarantee
for every SAT-IP server, Argon case revision, TV, remote ID or USB device.
Published image-specific release notes and qualification limits take precedence
over recommendations here.

## Television sources and formats

| Capability | Supported scope |
|---|---|
| SAT-IP | External network satellite tuner connected to a working satellite signal. First setup scans Astra 19.2°E tables; the Pi is a client, not a satellite tuner or SAT-IP server. |
| Enigma2 | Configured receiver with free tuner capacity, OpenWebif HTTP without authentication and raw streaming (normally port 8001) on a trusted private IPv4 LAN. HTTPS/authenticated source access and port 8002 transcoding are unsupported. See [source setup](enigma2.md). |
| TV video | Genuinely free-to-air H.264 HD and MPEG-2 SD channels. UHD/HEVC, encrypted/pay-TV, radio and arbitrary IPTV URLs are unsupported. A decrypting Enigma2 box is not evidence that a channel is free-to-air. |
| TV audio | Supported German main audio. Surround uses multichannel PCM when the programme and HDMI device support it; otherwise stereo. Volume control remains available. Compressed Dolby support on a TV alone does not imply multichannel PCM support. |
| Source lists | Separate SAT-IP and Enigma2 lineups. Mixed-source favourites are unsupported. The Enigma2 receiver allocates its own tuner. |
| Viewing ownership | HDMI TV, browser Live TV and channel scan/import are exclusive. Browser viewing pauses HDMI; stopping it returns control. Configured physical controls can take over. Source devices still need available tuner capacity. |
| Physical controls | Configured USB keyboard and Apple A1294 can work together. HDMI-CEC, Siri/Bluetooth remotes and arbitrary TV/Argon remote mappings are unsupported. |

## Optional features

**USB time shifting** supports HDMI TV pause, resume and seeking, not permanent
recording or browser-TV history. History is temporary and bounded by storage,
free-space reserve, duration and segment limits. Channel/source changes and
playback restart or reboot discard history. No usable USB drive means no
pause/seek; there is no SD-card fallback. The [time-shift guide](timeshift.md)
is the reference for retention behavior, controls and safe removal.

**YouTube** supports compatible public H.264/AAC videos up to 720p. Some public
videos cannot resolve; private, age-restricted or members-only videos and
automatic recommendations are unsupported. It is an unofficial integration,
not certified Chromecast/AirPlay. Internet and upstream YouTube availability
are required. Linked phones can control it even outside the LAN; disabling
YouTube retains pairing, while **Forget linked phones** removes it. See
[YouTube operation and privacy](youtube.md).

## Language, updates and qualification

HDMI menus and startup messages support English/German; English is the image
default. Browser setup and this manual are English. German browser/manual
localization is not currently available.

There is no automatic firmware updater or guaranteed cross-version backup
migration. Check the [backup compatibility guidance](device-settings.md#configuration-backup)
and target release notes before reflashing. Flashing erases saved settings.

Core features have been tested on real Pi 4 hardware within these limits, but
the development image profile does not yet have a complete fresh-card,
long-duration, power-loss and storage-fault qualification matrix. Recommendations
and live documentation checks do not establish those guarantees. See the
administrator [validation boundaries](validation.md).
