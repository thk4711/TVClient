# Apple Remote ID learning

**Audience: developers and advanced administrators.**

[Documentation index](README.md) · [User hardware checks](infrared.md#check-the-remote)

## Learn another Apple Remote ID


The bundled map was captured from remote ID **0xaa**. Another A1294 can have a
different ID. Learning is a one-time advanced operation; it needs SSH and a copy
of the project's source checkout on your computer, but no new image build.
It records button presses, not Wi-Fi or web passwords. Do not learn or probe
input while the normal player is using it.

1. In Settings, set a root password and enable SSH. Connect from your computer
   using the Pi's numeric address and normal SSH host-key verification.
2. From the source checkout on your computer, copy the guided tool:

~~~sh
ssh root@RECEIVER_IP 'umask 077; cat > /root/learn_apple_remote.py' < validation/learn_apple_remote.py
ssh root@RECEIVER_IP
~~~

3. Finish scans, imports and browser Live TV. On the Pi, stop the owned player,
   create a private output directory and run the learner. A cleanup trap restarts
   the player if the learning command fails or you close this shell normally:

~~~sh
export PYTHONPATH=/opt/satip SATIP_RUNTIME_ROOT=/run
python3 -m satip_appliance.supervisor player stop
trap 'python3 -m satip_appliance.supervisor player start' EXIT INT TERM
work=$(mktemp -d /root/ir-learning.XXXXXX)
python3 /root/learn_apple_remote.py --output-dir "$work" --this-remote-only --apply
~~~

4. Tap each requested button once and release it. Wait for **COMPLETE** and the
   reported keymap/result paths. If learning fails, do not replace the saved map;
   inspect the message, correct the problem and retry. Do not use --all-remote-ids:
   it exceeds the tested Pi's keytable size limit.
5. After successful learning and readback, back up the current persistent map and
   replace it with the **exact reported** generated file. Replace the placeholder
   with that file's path, not a wildcard or an incomplete result:

~~~sh
cp /etc/rc_keymaps/apple-a1294-satip.toml "$work/previous-persistent-map.toml"
cp /root/ir-learning.XXXXXX/apple-remote-TIMESTAMP/apple-a1294-satip.toml /etc/rc_keymaps/apple-a1294-satip.toml
chmod 644 /etc/rc_keymaps/apple-a1294-satip.toml
python3 -m satip_appliance.supervisor player start
trap - EXIT INT TERM
~~~

6. Test controls and reboot once to verify that the saved map loads automatically.
   The map lives in persistent input settings on the appliance. A full configuration
   backup includes it; a channel-only backup does not. Reflashing without restoring
   that configuration returns to the packaged map.

The learner selects only gpio_ir_recv, not HDMI CEC, and checks the kernel
keytable after loading. For tool details, see the [validation tools](../validation/README.md).
Learning changes the local Pi mapping; it does not pair/reconfigure the remote.
