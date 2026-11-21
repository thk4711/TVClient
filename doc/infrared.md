# Infrared receiver and Apple Remote

**Audience: users.**

[User manual](user-manual.md#using-an-infrared-remote) · [Controls](usage.md#television-controls)

A Raspberry Pi 4 needs an external IR receiver to receive an infrared remote's
signals. The appliance image enables a GPIO receiver and provides a keymap for
the silver Apple Remote A1294. A USB keyboard can be used alongside it.

## Use the Argon ONE V2 case

The reference hardware is the **Argon ONE V2 for Raspberry Pi 4**, including its
GPIO23 IR receiver. Assemble the case/daughterboard using the case instructions,
with power disconnected. Check the GPIO connector seating and keep the IR window
clear. The appliance image supplies the IR driver and keymap; no additional
Argon IR application is needed for television controls. This does not imply
support for every Argon case revision or its own remote/power-button features.
See [reference hardware](reference-setup.md) and the [Argon40 website](https://argon40.com/).

Do not wire a separate receiver output to GPIO23 while the case's receiver is
connected. Do not join two digital outputs together.

## Wire a separate three-pin receiver

Choose a **38 kHz demodulating receiver** rated for **3.3 V** operation and a
3.3 V-compatible logic output. Its pins may be named VCC/VS, GND and OUT/S.
A phototransistor or IR transmit LED is not the same component. Pin order differs
between bare sensors and modules: use the specific part's datasheet.

| Receiver terminal | Pi signal | Physical header pin |
|---|---|---|
| VCC / VS | 3.3 V | 1 |
| GND | Ground | 6 |
| OUT / S | GPIO23 | 16 |

![Three-pin IR wiring: physical pin 1 supplies 3.3 V, pin 6 is ground, and pin 16 is GPIO23. Receiver terminals are labelled by function, not package-leg order.](images/manual-ir-wiring.png)

1. Shut down and disconnect the Pi's power and any accessory that could feed power.
2. Locate physical pin 1 from the board marking. Physical pin numbers describe
   header positions; **GPIO23 is physical pin 16, not GPIO16**. On a bare Pi 4,
   component-side up with USB/Ethernet on the right, the header is along the upper
   edge. Pin 1 is at the left end of the inner row nearest the board centre; odd
   pins run along the inner row and even pins along the outer row. For an Argon
   breakout, follow its own pin markings rather than assuming the same orientation.
3. Identify the receiver's terminals using its datasheet. Wire the three signals
   in the table. Use short insulated leads and secure each connector.
4. Include the supply filtering recommended by the part manufacturer. A module
   may already include the required components.
5. Check polarity, shorts and the selected header pins before reconnecting power.
6. Point the Apple Remote at the sensor and test a button as described below.

**Never use 5 V on a GPIO input.** The Pi's GPIO inputs are not 5 V tolerant.
This example powers the receiver from pin 1 (3.3 V), not pins 2 or 4 (5 V).
It does not depict a universal left-to-right pin order or receiver viewing angle.

The image already contains the boot configuration

dtoverlay=gpio-ir,gpio_pin=23,rc-map-name=rc-empty

and loads the Apple keymap automatically. Do not add another overlay or change
GPIO numbers when using the wiring above. GPIO receiver and standard USB keyboard
inputs are enabled together, including hotplug of the keyboard.

## Check the remote

The supported remote is the Apple **A1294**, with a separate Play/Pause button.
Siri/Bluetooth remotes and arbitrary TV/Argon remotes are not supported by this
keymap. Check the battery, aim at the receiving face/window and use short taps.

During first setup, press an arrow or Centre button and look for **Button received**
in the browser. Infrared receiver connected to GPIO means the input device is
present; it does not by itself prove a valid remote signal or matching keymap.
After setup, Centre opens favourites, Up/Down changes channels, Right/Left changes
volume while playing, and Play/Pause controls configured USB time shifting.

If the keyboard works but IR does not, check these in order:

1. Battery and line of sight; avoid covering the sensor inside an opaque case.
2. Receiver voltage, correct part pinout and physical header-pin positions.
3. GPIO connector seating, or the Argon daughterboard seating.
4. The remote model and keymap ID, as described below.

Disconnect power before any wiring correction. Do not reset channels or reflash
the card just to fix an IR problem.

## Learn another Apple Remote ID

The packaged map covers Apple A1294 remote ID **0xaa**. Another A1294 may
use a different ID even though it is the same model. There is currently no
browser-guided ID learning. Keep a USB keyboard available if the remote does
not respond after the hardware checks above.

The one-time [administrator learning procedure](infrared-administration.md#learn-another-apple-remote-id)
requires SSH and the source tool; it interrupts the input consumer but needs no
image build. It changes the Pi's mapping, not the remote's pairing. A configuration
backup includes the learned map; a channel-only backup does not.
