# Recover browser access

**Audience: developers and advanced administrators.** These steps change access
credentials. Card removal and reboot interrupt viewing; do not overlap scans,
imports, backup/restore or storage work.

[Documentation index](README.md) · [Password settings](device-settings.md#passwords--access)

## Recover a forgotten web password


You can reset the browser password yourself without erasing channels or settings.
This is an advanced recovery task, not part of ordinary first setup. It requires
root SSH or console access and changes only the web login.

If you already have root access, skip to the command below. Otherwise:

1. Power down the Pi before removing the microSD card. Use an available console
   or SSH connection to shut down cleanly if possible; avoid interrupting writes,
   scans, imports or backup/restore operations. Never remove a powered card.
2. Put the card in your computer. Open its visible boot/FAT partition and edit
   **satip-config.txt** as plain text. Preserve other entries; replace existing
   entries rather than adding duplicate keys. Set **ssh_enabled=yes** and
   **root_password=YOUR_NEW_ROOT_PASSWORD** with your chosen temporary root
   password. Remove obsolete entries such as **recovery_password_hash** or
   **ssh_authorized_key**; only the seven documented boot parameters are accepted.
   These recovery fields work after first setup as well.
3. Eject the card, put it back in the Pi and boot. Find its numeric address in
   your router if needed, then connect from your computer with
   **ssh root@RECEIVER_IP**. Check the host fingerprint rather than disabling
   host-key checking. Enter the root password you just set, not a web password.
4. In that root terminal on the Pi, run this command. It prompts privately for
   a new web password and its confirmation, so no password is placed in the
   command line or shell history:

~~~sh
PYTHONPATH=/opt/satip python3 -c 'import asyncio, getpass; from satip_appliance.device_client import request; p=getpass.getpass("New web password: "); c=getpass.getpass("Confirm web password: "); print(asyncio.run(request("web_password", {"password": p, "confirm": c}))["message"])'
~~~

5. Open the receiver in a new/private browser session and log in as **satip**
   with the new web password. The helper saves it; no image build is needed.
6. In Settings, replace any temporary root password and disable SSH if no longer
   needed. Check/remove plaintext recovery password entries from the boot file
   if they remain; store the card and credentials privately. Removing an initial
   recovery field does not delete the already saved password.

Do not edit or publish backend credential files to recover the browser login.
The [boot preferences reference](provisioning.md#allowlisted-preferences) gives
recovery-field details and restrictions. Firmware/SD-card replacement is not a
password-reset procedure.
