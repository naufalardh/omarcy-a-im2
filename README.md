# Omarchy A — iPad mini 2 (`omarcy-a-im2`)

Focused fork of [OrchardLinux/omarchy-a](https://github.com/OrchardLinux/omarchy-a) for the **iPad mini 2 (J85 / J86 / J87, Apple A7)** with **PowerVR G6430 hardware GPU acceleration** and an **Apple Silicon Mac `checkra1n 0.12.4` / direct-PongoOS ("bright black screen")** install & boot workflow.

- **Verified hardware:** iPad mini 2 Cellular (`iPad4,5` / `J86AP`, 64 GB, iOS 12.5.8) — `[drm] Initialized powervr 1.0.0 for 201000000.gpu on minor 1` (`/dev/dri/renderD128`)
- **Full findings, GPU discovery & patch details:** [`im2/FINDINGS.md`](im2/FINDINGS.md)
- **Latest release:** [`im2-20261202-3a7051a`](https://github.com/naufalardh/omarcy-a-im2/releases/tag/im2-20261202-3a7051a) (includes `pongo-0124.bin` and `orchard-im2-macos-arm64`)

### Quick Install & Boot from Bright Black Screen (PongoOS) on Apple Silicon Mac

Stock `orchard` uses `checkra1n 0.1337.3`, which kicks A7 iPads back to Recovery Mode on Apple Silicon Macs, and refuses to start when the iPad is already in PongoOS. This fork ships [`pongo-0124.bin`](https://github.com/naufalardh/omarcy-a-im2/releases/download/im2-20261202-3a7051a/pongo-0124.bin) + [`orchard-im2-macos-arm64`](https://github.com/naufalardh/omarcy-a-im2/releases/download/im2-20261202-3a7051a/orchard-im2-macos-arm64) so you can boot straight into the bright black PongoOS screen with **checkra1n 0.12.4** and install/launch directly from it.

**Prerequisites:** Back up your iPad, shrink iOS with [Resize APFS](https://github.com/OrchardLinux/resize-apfs) (see [`im2/FINDINGS.md`](im2/FINDINGS.md#3-resize-apfs-notes-on-jailbroken-ios-1258) for the `orig-fs` and macOS TLS notes), and have `checkra1n 0.12.4` in `/Applications/checkra1n.app`.

**One-command helper (Apple Silicon Mac):**
```sh
# Install Omarchy A (launches checkra1n 0.12.4 if not already on bright black screen, waits for USB-C swap, then installs)
curl -fsSL https://raw.githubusercontent.com/naufalardh/omarcy-a-im2/main/im2/install-from-pongo.sh | sh

# Future cold boots (same flow, launches installed Omarchy A)
curl -fsSL https://raw.githubusercontent.com/naufalardh/omarcy-a-im2/main/im2/install-from-pongo.sh | sh -s -- launch
```

**Or run manually step-by-step:**
1. Download `pongo-0124.bin` and `orchard-im2` once:
   ```sh
   mkdir -p ~/omarchy-im2 ~/.local/bin
   curl -fsSL -o ~/omarchy-im2/pongo-0124.bin \
     https://github.com/naufalardh/omarcy-a-im2/releases/download/im2-20261202-3a7051a/pongo-0124.bin
   curl -fsSL -o ~/.local/bin/orchard-im2 \
     https://github.com/naufalardh/omarcy-a-im2/releases/download/im2-20261202-3a7051a/orchard-im2-macos-arm64
   chmod +x ~/.local/bin/orchard-im2
   ```
2. On a **USB hub + USB-A-to-Lightning** cable, boot to the **bright black screen** (quiet PongoOS):
   ```sh
   /Applications/checkra1n.app/Contents/MacOS/checkra1n -p -k ~/omarchy-im2/pongo-0124.bin
   ```
3. Once the iPad hits the **bright black screen** after the Apple logo, swap to a **direct USB-C-to-Lightning** cable and run:
   ```sh
   # First-time install:
   ~/.local/bin/orchard-im2 install --no-split --yes --ssh \
     https://github.com/naufalardh/omarcy-a-im2/releases/download/im2-20261202-3a7051a/index.toml

   # Future cold boots:
   ~/.local/bin/orchard-im2 launch
   ```
4. **Enable PowerVR GPU acceleration on `im2-20261202-3a7051a`** (already baked into future builds via `60-omarchy-a-powervr.conf`):
   Run once in the iPad's Terminal app:
   ```sh
   echo "options powervr exp_hw_support=1" | sudo tee /etc/modprobe.d/powervr.conf
   sudo modprobe -r powervr && sudo modprobe powervr exp_hw_support=1
   pkill -x labwc || true
   sudo sh -c 'rm -f /run/greetd.run && systemctl restart greetd'
   ```

---

## Upstream Omarchy A

The full [Omarchy](https://omarchy.org/) desktop for Apple A-series iPads, iPhones and iPods. Built on Arch Linux ARM, with Omarchy's look and feel reworked for touch.

<!-- supported:start -->

**For the whole Apple A-series platform, A5 to A13.** Installs confirmed on A5, A7, A8, A8X, A9, A10, A10X, A11 and A12.

**Installed and running on** the iPad mini 1, iPad Air, iPad mini 2, iPad mini 4, iPod touch 6, iPad Air 2, iPad 5, iPhone 6s Plus, iPad 6, iPad 7, iPad Pro 2 (12.9-inch), iPhone X and iPhone XR.

**Fully GPU-accelerated desktop on** the iPad mini 4, iPod touch 6, iPad 5, iPhone 6s Plus, iPad 6 and iPad 7.

<!-- supported:end -->

Every device and feature: [Does my device work?](https://github.com/OrchardLinux/orchard/blob/main/docs/compatibility.md#does-my-device-work)

## Install

As with installing any system, back up anything on the device you want to keep. Then, on a Mac or Linux computer, run:

```sh
curl -fsSL https://github.com/OrchardLinux/omarchy-a/releases/latest/download/install.sh | sh
```

**Install Omarchy A** opens and guides you through the rest. Apple's USB-C to Lightning cable isn't supported; use any other USB-C to Lightning cable or a USB-A to Lightning cable. It works with these [devices](https://github.com/OrchardLinux/orchard/blob/main/docs/compatibility.md).

For the terminal instead, add `-s -- --cli` to the command.

Update from the device with **Update > Omarchy** in the menu. To get every merged change as it lands instead of waiting for a release, run `omarchy-channel nightly` in a terminal on the device; `omarchy-channel stable` goes back. The Linux storage is not encrypted. For problems, see [Troubleshooting](docs/troubleshooting.md).

## How it works

An iPad cannot boot a Linux installer like a PC boots an ISO. [How Omarchy A gets from DFU to desktop](docs/how-it-works.md) explains the boot path, release format, device runtime, and installation lifecycle.

## Contribute or bring up a device

- **Desktop:** improve touch interaction, the shell, applications, and Omarchy integration here.
- **Hardware and host tooling:** contribute kernel patches, device trees, firmware recipes, runtime support, device adapters, boot transports and installation workflows to [orchard](https://github.com/OrchardLinux/orchard).
- **Create your own remix:** customize the desktop, root filesystem, and image policy using the same release format; [minimal-linux](https://github.com/OrchardLinux/minimal-linux) provides a smaller, Alpine-based example.

See [CONTRIBUTING.md](CONTRIBUTING.md) for bring-up guidance and [BUILD.md](BUILD.md) for image assembly and validation.

## Development

This repository is the distribution: desktop, root filesystem and release. The
hardware support lives in [orchard](https://github.com/OrchardLinux/orchard) and
the `orchard` command in [tools](https://github.com/OrchardLinux/tools); install
the command once:

```sh
curl -fsSL https://github.com/OrchardLinux/tools/releases/latest/download/install.sh | sh
```

Here, `orchard` builds from orchard's newest nightly, whose kernels, m1n1, Pongo
and tools this build then takes as they are. To work against your own orchard
checkout, e.g. a branch with a driver you need, run that checkout's launcher
instead (`../orchard-installer/bin/orchard build`): it is the same command on
that checkout. To test package changes (Labwc,
wlroots, Mesa, …) before they are published, keep a checkout of
[OrchardLinux/packages](https://github.com/OrchardLinux/packages) beside this one
(`../packages`): `orchard build` then builds every package of the image whose
recipe there differs from the published one, caches it by recipe, installs it in
place of `[orchard]`'s, and prints which packages it built. A checkout elsewhere
is `--packages DIR`. A gitignored `orchard.local.toml` may hold your board and
that choice:

```toml
device = "j71b"
# packages = "../somewhere/packages"   # another checkout; false: published packages only
```

`orchard.toml` (its `[release]` table) makes this checkout an orchard distribution:

```sh
orchard build        # every component that changed, then a release in out/releases/dev-DATE-TIME
orchard run          # build, then start that release's recovery on the attached iPad, from RAM
orchard install      # install the last build
../orchard/bin/orchard python -m unittest discover -s tests   # in an orchard checkout's Python environment
```

`orchard build` runs `tools/build.py`, which keeps each component (desktop,
base, artwork, …) in `out/components/` and rebuilds it only when its files
change; orchard brings Pongo, the recovery tools and the kernels.
[BUILD.md](BUILD.md) describes the steps one by one.

RAM experiments and device bring-up happen in orchard itself, with its
[examples](https://github.com/OrchardLinux/orchard/tree/main/examples) and
[bring-up guide](https://github.com/OrchardLinux/orchard/blob/main/docs/device-bring-up.md).

## More than an installer

Hardware work before and after installation (recovery boot, device-tree capture, firmware preparation, RAM experiments, bringing up a new device) happens with [orchard](https://github.com/OrchardLinux/orchard) from a checkout; see its [device bring-up guide](https://github.com/OrchardLinux/orchard/blob/main/docs/device-bring-up.md).

## Troubleshooting

See [Troubleshooting](docs/troubleshooting.md) for USB connectivity, diagnostics, and failed installations.
