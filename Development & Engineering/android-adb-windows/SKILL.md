---
name: android-adb-windows
version: 1.0.0
author: Hermes Agent
license: MIT
description: Use for adb/fastboot device work from the Windows host.
metadata:
  hermes:
    tags: [android, adb, fastboot, drivers, windows]
---

# Android device work over adb/fastboot (Windows host)

## When to Use

Use when an Android phone/tablet is (or should be) attached to this Windows PC over USB: identifying the device, entering fastboot/bootloader mode, fixing missing Windows drivers, or checking bootloader lock state.

## Always-on rules

- Identify the device from its OWN property output before acting on web advice — `adb devices -l` gives model/codename, then `adb shell getprop` for `ro.product.model`, `ro.build.version.release`, `ro.product.cpu.abi`, `ro.build.fingerprint`. ROM advice on the web is per-variant; a wrong-variant image can hard-brick.
- Before flashing ANYTHING, state the rollback path aloud. If there is no backup of the partition being flashed and no stock image on hand, stop and obtain one first.
- Check ROM availability honestly: consult the official LineageOS device list and say plainly when a device is unsupported. 'Android Go' is an OEM build configuration, not a flashable ROM — never propose it as a ROM change.

## Procedure

1. **Inventory.** `adb devices -l` on this host AND on any LAN Linux box (the device attaches to whichever it's plugged into). Empty list but user says it's connected → device may have booted out of its previous USB mode; check Windows PnP (`Get-PnpDevice` filtered on the expected VID) to see what the PC actually sees.
2. **Enter fastboot:** `adb reboot bootloader` (needs USB debugging enabled). Escape hatch that always works: hold the power button ~10s for a normal reboot — never leave a user's device stranded in a mode they can't exit.
3. **Fix missing fastboot driver (the usual blocker).** Symptom: `fastboot devices` hangs on 'waiting for any device' while `Get-PnpDevice` shows `fastboot Gadget` (typically `USB\VID_18D1&PID_0FFF`) with Status `Error`. Install WinUSB silently with Zadig's CLI:
   ```
   curl -sL -o zadig.exe https://github.com/pbatard/libwdi/releases/latest/download/zadig-2.9.exe
   cmd //c "zadig.exe /S /U <VID>:<PID>"   # e.g. 18D1:0FFF — installs WinUSB, no GUI
   ```
   Verify with `Get-PnpDevice` → Status `OK`, class `USBDevice`, driver `oem*.inf` (libwdi). Do NOT drive the Zadig GUI with computer_use: its manifest demands admin (High integrity), and UIPI drops medium-integrity synthetic input — the CLI mode exists precisely to avoid the GUI. Ignore `--help`; it is a GUI app and prints nothing.
4. **After the driver binds, re-enumerate.** If `fastboot devices` still finds nothing while PnP shows OK, the device needs a physical USB unplug/replug — post-install re-enumeration cannot be triggered without admin (`pnputil /restart-device` → Access denied). Ask the user to replug; tell them the 10s power-hold escape hatch in the same message.
5. **Bootloader state (Huawei/older OEMs):** `fastboot oem get-bootinfo` → `unlocked`/`locked`. Old OEM unlock pages are dead; third-party paid unlock services are the only remaining route — say so rather than pointing at dead URLs.

## Pitfalls

- `pnputil /enum-devices /class USB` from git-bash: MSYS mangles leading-slash flags into paths. Run pnputil/powershell through `cmd //c` with doubled slashes, or single-quote the whole PowerShell command (unquoted `$_` gets expanded by bash first).
- `fastboot devices` prints and exits; only fastboot COMMANDS wait on 'waiting for any device' — a hang in a chained command means the listing was empty, read it that way.
- Windows driver state is the ground truth for fastboot visibility; adb (normal boot) and fastboot (bootloader) are separate USB interfaces with separate drivers.
