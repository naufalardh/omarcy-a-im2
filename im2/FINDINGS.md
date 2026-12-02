# iPad mini 2 (J85 / J86 / J87) Bring-Up & GPU Acceleration Findings

Verified on physical hardware: **iPad mini 2 Cellular (`iPad4,5` / `J86AP`, 64 GB, iOS 12.5.8, Apple A7 S5L8960X, 1 GB RAM, PowerVR G6430)** using an **Apple Silicon Mac (macOS arm64)** and release [`im2-20261202-3a7051a`](https://github.com/naufalardh/omarcy-a-im2/releases/tag/im2-20261202-3a7051a).

---

## 1. A7 PowerVR G6430 GPU Acceleration (`exp_hw_support=1`)

### What we built
- **Kernel (`apple-4k`):** `OrchardLinux/linux` (`9eebaa99`, A7 compute hang fix from `linux#30`) + [`im2/patches/0001-pvr-apple-a7-opp-table.patch`](patches/0001-pvr-apple-a7-opp-table.patch) (live OPP-table reader from `linux#38`) + [`im2/patches/0002-arm64-dts-apple-mini2-gpu-opp.patch`](patches/0002-arm64-dts-apple-mini2-gpu-opp.patch) (enabling `&gpu` on `s5l8960x-mini2.dtsi` with 6 OPP rows covering J85/J86/J87).
- **Mesa (`aarch64`):** `mesa 1:27.0.0.4-2` built via [`im2/mesa/PKGBUILD`](mesa/PKGBUILD) from `OrchardLinux/mesa` (`45d17e96`, `a7/desktop`: PowerVR `imagination` Vulkan driver + Zink OpenGL/GLES + `llvmpipe`/`softpipe` fallback).
- **Userspace:** `OrchardLinux/omarchy-a` `main` (`GSK_RENDERER=vulkan`, 2x zram).

### Discovery on real J86 hardware
On first boot, the kernel powered up the A7 GPU and loaded the custom OPP table, then rejected the GPU revision with `-ENODEV` because the upstream PowerVR DRM driver gates this revision behind `exp_hw_support`:

```text
[   78.986010] powervr 201000000.gpu: GPU performance rows from this boot's ADT OPP table
[   78.993061] powervr 201000000.gpu: MISC_ACG was clear: set after the GPU's power
[   79.034515] powervr 201000000.gpu: A7 GPU: CORE_REVISION 0x00014600 CORE_ID 0x011b0403
[   79.034537] powervr 201000000.gpu: [drm] *ERROR* Unsupported GPU! Set 'exp_hw_support' to bypass this check.
[   79.045493] powervr 201000000.gpu: error -ENODEV: device init
```

### Fix (verified live without rebuilding)
Setting `options powervr exp_hw_support=1` in `/etc/modprobe.d/powervr.conf` (baked into [`system/overlay/etc/modprobe.d/60-omarchy-a-powervr.conf`](../system/overlay/etc/modprobe.d/60-omarchy-a-powervr.conf) for future builds) and reloading the module immediately brings up the GPU:

```sh
echo "options powervr exp_hw_support=1" | sudo tee /etc/modprobe.d/powervr.conf
sudo modprobe -r powervr && sudo modprobe powervr exp_hw_support=1
pkill -x labwc || true
sudo sh -c 'rm -f /run/greetd.run && systemctl restart greetd'
```
*(Note: `sudo systemctl restart greetd` alone leaves `/run/greetd.run` and the original `labwc` on `tty1` alive; killing `labwc` and removing `/run/greetd.run` forces `greetd` to re-run `arch-ipad-login-session` and `gpu-probe`.)*

Verified result on J86:

```text
crw-rw----+  1 root video  226,   0 card0
crw-rw----+  1 root video  226,   1 card1
crw-rw-rw-   1 root render 226, 128 renderD128

[ 1159.114159] powervr 201000000.gpu: GPU performance rows from this boot's ADT OPP table
[ 1159.155344] powervr 201000000.gpu: A7 GPU: CORE_REVISION 0x00014600 CORE_ID 0x011b0403
[ 1159.155366] powervr 201000000.gpu: [drm] Running on unsupported hardware; you may encounter bugs!
[ 1159.185398] [drm] Initialized powervr 1.0.0 for 201000000.gpu on minor 1
```

Because `powervr` loads from rootfs (around ~79s into boot), `/etc/modprobe.d/powervr.conf` persists across future boots without rebuilding the initramfs.

---

## 2. Apple Silicon Mac + A7 DFU & PongoOS Boot (`checkra1n 0.12.4` + `orchard-im2`)

### Problem
- Stock `orchard 0.3.14` bundles `checkra1n 0.1337.3`, which stalls after `Checkmate!` or kicks J86 back to Recovery Mode on Apple Silicon Macs (especially through a USB hub; see `OrchardLinux/tools#33`, `OrchardLinux/orchard#66`).
- On Apple Silicon Macs, there is a cable asymmetry on A7:
  - **USB hub + USB-A-to-Lightning:** enters DFU reliably and completes `checkra1n 0.12.4`, but PongoOS does not enumerate on USB through the hub afterward.
  - **Direct USB-C-to-Lightning:** cannot enter DFU on A7, **but** cleanly enumerates `PongoOS USB Device` (`CPID 8960`, `BDID 0c`) when plugged in after the iPad reaches the bright black PongoOS screen.
- Stock `orchard` refuses to start `install` or `launch` if the device is already in `pongo` mode.

### Solution built in this fork
1. **`pongo-0124.bin`** ([`.github/workflows/build-pongo-0124.yml`](../.github/workflows/build-pongo-0124.yml), [`im2/patches/pongo-0124-entry.patch`](patches/pongo-0124-entry.patch)):
   - Builds Orchard's quiet PongoOS (`palera1n/PongoOS` `e98323f8` + Orchard's `boot/quiet/pongo.patch`) with the `checkra1n 0.12.4` pre-2.6.0 entry-register adapter (`x8`/`x9` → `x30` in `src/boot/entry.S`).
2. **`orchard-im2-macos-arm64`** ([`.github/workflows/build-orchard-pongo.yml`](../.github/workflows/build-orchard-pongo.yml)):
   - Patches `OrchardLinux/tools` so `orchard` accepts a device already in `Mode::Pongo` and skips `checkra1n` for both `install` and `launch`:
     ```diff
     --- a/crates/runtime/src/lib.rs
     +++ b/crates/runtime/src/lib.rs
     -        orchard_usb::Mode::Dfu => UsbMode::Dfu,
     +        orchard_usb::Mode::Dfu | orchard_usb::Mode::Pongo => UsbMode::Dfu,

     --- a/crates/runtime/src/chain.rs
     +++ b/crates/runtime/src/chain.rs
      fn into_pongo(executor: &Executor, session: &mut Session<Host>, pongo_image: &std::path::Path, with: Tool) -> Result<()> {
     +    if now_in(session, Mode::Pongo)? {
     +        return Ok(());
     +    }
     ```
3. **One-command helper script:** [`im2/install-from-pongo.sh`](install-from-pongo.sh) automates downloading both binaries, launching `checkra1n 0.12.4`, waiting for the USB-C swap to enumerate `pongo`, and running `install` or `launch`.

### Working Install & Cold-Boot Flow (Apple Silicon Mac)

**One-time download on Mac:**
```sh
mkdir -p ~/omarchy-im2 ~/.local/bin
curl -fsSL -o ~/omarchy-im2/pongo-0124.bin \
  https://github.com/naufalardh/omarcy-a-im2/releases/download/im2-20261202-3a7051a/pongo-0124.bin
curl -fsSL -o ~/.local/bin/orchard-im2 \
  https://github.com/naufalardh/omarcy-a-im2/releases/download/im2-20261202-3a7051a/orchard-im2-macos-arm64
chmod +x ~/.local/bin/orchard-im2
```

**Boot to PongoOS (bright black screen):**
1. Connect the iPad using **USB hub + USB-A-to-Lightning**.
2. Launch the checkra1n 0.12.4 GUI with `pongo-0124.bin`:
   ```sh
   /Applications/checkra1n.app/Contents/MacOS/checkra1n -p -k ~/omarchy-im2/pongo-0124.bin
   ```
3. Click **Start** and follow the DFU countdown until the iPad shows a **bright black screen** after the Apple logo (that is quiet PongoOS waiting on USB).
4. Swap to a **direct USB-C-to-Lightning cable** (confirm with `~/.local/bin/orchard-im2 devices` → `pongo | 8960 | 0c | PongoOS USB Device`).

**Install (first time):**
```sh
~/.local/bin/orchard-im2 install --no-split --yes --ssh \
  https://github.com/naufalardh/omarcy-a-im2/releases/download/im2-20261202-3a7051a/index.toml
```

**Cold boot into Omarchy A (after install):**
```sh
~/.local/bin/orchard-im2 launch
```

---

## 3. Resize APFS Notes on Jailbroken iOS 12.5.8

- **macOS Python TLS fix:** Framework Python 3.11 on macOS fails `prepare --ios 12` with `CERTIFICATE_VERIFY_FAILED`. Run with:
  ```sh
  SSL_CERT_FILE=/etc/ssl/cert.pem python3 ...
  ```
- **`orig-fs` snapshot:** On a jailbroken iOS 12 device, `orig-fs` pins blocks near the end of disk (~63.3 GB minimum on a 64 GB iPad). Use **Remove `orig-fs`** inside Resize APFS on the iPad to unlock shrinking down to ~6–8 GB.

---

## 4. Day-to-Day Operation & Known J86 Notes

- **Tethered boot:** A full reboot (`sudo reboot` or power off) always boots back into signed iOS due to Apple's A7 Secure Boot ROM.
  - To restart the desktop/compositor without leaving Linux: `sudo systemctl restart greetd`.
  - Day-to-day: put the iPad to **sleep** instead of shutting down (suspend/resume works).
- **USB Ethernet SSH (`en5`):** On macOS, `orchard-im2 shell` over USB (`172.16.42.1:22` via `en5`) may return `Host is down`. Use the on-device Terminal app or SSH over Wi-Fi (`ssh tablet@<ipad-ip>`).
- **Memory & browsers (1 GB RAM):** PowerVR GPU acceleration adds ~190 MB pinned RAM; Epiphany and Chromium are documented as stable on A7, while Firefox can freeze.
- **Known J86 hardware gaps in Linux:** No cellular modem, no cameras, no USB host, no hardware HEVC decode.
