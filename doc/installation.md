# Install the Raspberry Pi receiver

**Audience: users.** Hardware and image-writing reference; the
[User manual](user-manual.md#first-time-setup) contains the detailed setup procedure.

[Documentation index](README.md) · [First-boot checklist](buildroot-first-boot-setup.md)

## Requirements

Use the [hardware checklist](compatibility.md#hardware-checklist) before buying
parts or flashing a card. It covers Pi 4, power, cooling, HDMI, controls, network
and optional USB storage, and distinguishes tested examples from recommendations.
The card must fit the full extracted image, not its compressed ZIP.

The Pi needs an external SAT-IP tuner or compatible Enigma2 receiver; it has no
coaxial satellite tuner. Television is free-to-air HD/SD with German main audio.
See [supported sources, formats and viewing modes](compatibility.md#television-sources-and-formats)
for the complete restrictions, including stereo or surround HDMI sound.

## Obtain and write the image

Download the image ZIP and checksum assets from the
[GitHub v0.1.1 release](https://github.com/thk4711/TVClient/releases/tag/v0.1.1).
Use the appliance image, not Raspberry Pi OS or GitHub’s source-code archive. If supplied zipped,
extract **sdcard.img** first. In Raspberry Pi Imager choose **Use custom**, select
the image and correct card, then write and verify it. Do not use Imager's OS
customisation. See the [illustrated flashing steps](user-manual.md#1-flash-the-microsd-card).

**Writing the image erases the entire selected card, including saved receiver settings.**
Keep a private configuration backup before replacing an existing installation;
see [backup compatibility](device-settings.md#configuration-backup).

If you need to build an image, the developer [Buildroot guide](../buildroot/README.md)
explains how. The current image profile is a development profile, not a fully
qualified release image.

## Connect and set up

With power disconnected, insert the card and connect HDMI, controls and Ethernet
if available. Then power on. No configuration-file edits or service installation
are required. Without Ethernet, use the USB keyboard to join Wi-Fi on the TV.

Open the exact browser URL or QR code shown on HDMI and follow the
[setup checklist](buildroot-first-boot-setup.md). Choose SAT-IP and scan, or
Enigma2 and import bouquets, then save your favourites to start TV. First setup
requires no password. Settings and favourites survive restarts.

## If setup does not work

Start with the [manual's troubleshooting checks](user-manual.md#troubleshooting).
SSH is optional advanced recovery access, not a prerequisite for installation.
For shell-based diagnosis, see the administrator [Troubleshooting](troubleshooting.md)
and [Operations](operations.md) guides.
