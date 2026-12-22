# Disk management on remote Linux hosts

## Sudo-free pass first (often beats the sudo-gated playbook)

Run this before the root-gated items — dev-tool caches and Docker junk routinely total 5-10 GB and need no privilege. Work per filesystem and re-run `df -h / /home` after EVERY batch: caches you assume live in /home may be redirected onto / (npm's cache dir is configurable), so predict which fs benefits only from the `df` delta, never from the path name.

When the sudo-free pass doesn't explain the usage, re-survey with sudo BEFORE proposing anything: `sudo du -xh -d2 /var /usr /root` — a non-root du silently undercounts root-only dirs (`/var/lib/containerd`, `/var/lib/docker`, `/root`) and can miss the biggest eater entirely (seen: /var reading 8G without sudo, 25G with). Do not diagnose from the undercount.

- **Docker**: `docker system df` for the survey; remove dead one-off containers by name (random-name test containers are safe), then `docker image prune -f` (dangling) and `docker image prune -a -f` only after checking nothing stopped-but-wanted holds them. Afterwards re-verify services (see SKILL.md step 9) before reporting.
- **npm**: `npm cache clean --force` does NOT touch `~/.npm/_npx` (often the larger half) — `rm -rf ~/.npm/_npx ~/.npm/_logs` directly; both are re-downloadable.
- **bun**: the CLI may not be on the non-login SSH PATH — don't chase it; `rm -rf ~/.bun/install/cache` is the same thing `bun pm cache rm` does.
- **pnpm**: the binary can be gone while its store remains. `~/.local/share/pnpm/store` is content-addressable and hardlinked into existing node_modules, so deleting it never breaks installed projects — they keep their links; only future installs re-download.
- **Browser/IDE profile dirs** (`~/.config/google-chrome`, `~/.config/Code`): the headline size is mostly non-cache data (history, IndexedDB, WebStorage, extensions). Survey the actual cache subdirs (`Cache`, `Code Cache`, `GPUCache`, `Service Worker/CacheStorage`, `CachedExtensionVSIXs`) before promising wins — usually a few hundred MB, not GBs. Only clean with the app not running (check the profile's `SingletonLock`, not `pgrep -f chrome` — the pgrep pattern matches your own ssh command line).
- **Old language runtimes** (nvm versions, pyenv): check nothing runs from them (`pgrep -af "nvm/versions/node/<ver>"`, and which node the PM2/services use via `readlink /proc/<pid>/exe`) before removing; PM2 stacks often run the system node, leaving all nvm versions idle.

## Space-recovery playbook (run in this order; `df -h` before and after as evidence)

1. **Old kernels** — the biggest silent eater on a plain-ext4 root. List with `dpkg -l "linux-image*" | grep ^ii`; each kernel costs ~150-170 MB in `/usr/lib/modules` and HWE boxes accumulate 10+ within a year. Purge by glob per series (`apt-get -y purge "linux-image-6.14.0-*" "linux-headers-6.14.0-*" "linux-modules-6.14.0-*"`), finish with `apt-get -y autoremove --purge`, then confirm `dpkg -l "linux-image*" | grep ^ii` shows only current + previous + metapackage.
   - NEVER purge the running kernel (`uname -r`) or the `linux-image-generic*` metapackage. Keep exactly one previous kernel as boot fallback.
   - HWE systems accumulate `linux-hwe-<series>-headers-*` and `linux-hwe-<series>-tools-*` packages that the `linux-image*` glob never matches — ~135-140MB each, piled in `/usr/src`. Survey with `ls /usr/src` and `dpkg -l "linux-hwe*" | grep ^ii`, then purge every series except current + previous (`apt-get -y purge "linux-hwe-6.14-*" "linux-hwe-6.17-*" "linux-hwe-7.0-headers-7.0.0-28*" ...`). A HWE Mint box shed ~2.5GB this way after the image glob had already run.
2. **apt cache**: `apt-get clean` (often ~1 GB in `/var/cache/apt`).
3. **Flatpak**: `flatpak uninstall --unused -y`, then `rm -rf /var/lib/flatpak/.removed` (purged-app trash that `flatpak list` never shows). Survey with `du -h -d1 /var/lib/flatpak` — NEVER `du -h /var/lib/flatpak/*`, which recurses per file and floods the capture window.
   - `--unused` skips PINNED runtimes (Mint pins freedesktop codecs/themes) and never flags an orphaned Sdk. Cross-check: `flatpak list --runtime` against each app's `flatpak info <app> | grep -E 'Sdk:|Runtime:'` — a >1G `org.freedesktop.Sdk` with no app referencing it is pure waste; uninstall it explicitly by ID.
   - Apps in the SYSTEM installation need root: user-run `flatpak uninstall` fails with 'Flatpak system operation Uninstall not allowed for user'. User-installation apps uninstall without sudo.
   - After removing a flatpak app, also `rm -rf ~/.var/app/<app-id>` — its sandboxed data can dwarf the app itself.
4. **Snap**: `snap set system refresh.retain=2`; remove disabled revisions explicitly (`snap list --all | grep disabled`, then `snap remove <name> --revision=<n>`); survey `/var/lib/snapd`.
5. **Journal**: `journalctl --vacuum-size=100M`.

Measure with `du -sxh /var /usr /opt /snap /root /etc` — the `-x` is essential when `/home` is a separate partition, otherwise du cross-counts the other filesystem.

## Online resize decision table (plain ext4, GPT)

Read the layout first: `sudo parted <disk> unit s print free` — sector numbers settle every boundary question.

| Want | Online? | Why |
|---|---|---|
| Grow a partition into free space starting at its END sector | Yes | `resizepart` to the gap's end sector, then `resize2fs`; kernel + ext4 both support online grow |
| Shrink ANY mounted ext4 | No | resize2fs: "On-line shrinking not supported" |
| Shrink a LATER partition and give the space to an EARLIER one | No | freed space lands at the END of the disk; moving it left means shifting every partition in between — offline GParted media only |
| `resizepart <n> 100%` when another partition follows | Fails | "Can't have overlapping partitions" — pass an explicit end sector from `unit s print free`, e.g. the gap's end sector |

When the user asks to 'shrink /home to grow /' on an `EFI | / | swap | /home` layout: impossible without bootable media, full stop. Do not attempt online workarounds — each burns time and ends in the same refusal. Explain with the layout diagram, offer the cleanup playbook (often recovers several GB), and offer to create the boot USB remotely over SSH (`dd` the ISO to a stick plugged into the target) so the only manual step is booting it.

## Non-interactive parted over SSH

parted asks one Yes/No warning per risky operation ("being used", "shrinking can cause data loss") and will not answer prompts from a bare pipe. Working recipe inside a script (sudo credential caching per SKILL.md step 4):

```bash
printf '%s\n' "$(cat /tmp/.pw)" | sudo -S -v          # validate + cache sudo
printf 'Yes\nYes\n' | sudo -n parted ---pretend-input-tty /dev/sda resizepart 2 <end-sector> 2>&1
sudo -n resize2fs /dev/sda2                            # only needed if the fs must fill new space
```

Feed one `Yes` per expected warning. Verify by re-reading `lsblk` / `parted print` — a zero RC with output ending at the prompt means a warning went unanswered. After growing a partition, `resize2fs` reports "Nothing to do!" when the fs already fills it (e.g. the gap was a rounded-out remnant of ~50 MB): that is success, not failure.

## Moving Docker's data-root (relocate /var/lib/docker to a bigger fs)

When root is out of space but Docker's data lives there, moving the data-root beats resizing partitions:

1. **Size the move BEFORE starting.** `du -sh /var/lib/docker` AND compare against `df -h <destination>` free space — not against the source fs's free space. On a dual-partition box the destination can be smaller than the source even when the box as a whole 'has room'; an rsync that runs out of destination space mid-copy is the failure mode this step exists to prevent.
2. **The move script must hard-abort if the copy fails.** `set -e` around `rsync -a /var/lib/docker/ <dest>/docker`, and check the size after (`du -sh <dest>/docker` ≈ source size) before going anywhere near `systemctl start docker`. Starting the daemon against a partial copy leaves running services referencing missing layers — the daemon may even auto-pull replacements, hiding the damage until an unrelated container start fails.
3. Sequence: `systemctl stop docker docker.socket` → rsync → `{'data-root': '<dest>/docker'}` in `/etc/docker/daemon.json` → start → verify → delete `/var/lib/docker` last. `systemctl stop docker.socket` too, or the socket unit re-activates the daemon.
4. **Check where the IMAGES actually live before assuming anything is a leftover.** With the containerd snapshotter storage driver (`docker info` → `Storage Driver: io.containerd.snapshotter.v1`), image content lives in the SYSTEM containerd root `/var/lib/containerd`, NOT under the data-root — moving data-root does not move it, and a huge `/var/lib/containerd` on the old fs after a move is probably LIVE, not garbage. Cross-check: its `du` should roughly match the images SIZE in `docker system df`. Only a `/var/lib/containerd` with containerd inactive (or a du far below the live image total) is deletable.
5. **Verify the new root before deleting the old one:** every container Up/healthy (`docker ps -a` — note which were already Exited before the move so you don't mourn them), image count matches, `docker run --rm <image> --version` on a real image (reads full layers, not just config), and HTTP 200 from the user-facing apps. For volumes, list both sides with sudo (`sudo ls <old>/volumes; sudo ls <new>/volumes`) and require every old volume name to appear in the new list — a missing name means the move skipped data. Delete the old directory only with the user's explicit approval — it is the last rollback copy; keep the pty-sudo delete as a separate consented step, never bundled into the move script. Judge copy completeness by those functional checks, NOT by comparing `du` sizes: overlay2 hardlink/layer accounting can make source and destination differ by multiples while the copy is perfectly complete — if matching `du` were the gate, a correct move would look broken.

## Adding swap for a memory-hungry job (big builds on a shared box)

When a build (expo export, gradle, graph compiles) dies not at its own heap limit but at the OS level — `free -h` shows <1G available, 'Aborted (core dumped)' with libc frames in the trace — the fix is swap, not a bigger heap. Triage the two OOM signatures FIRST: a JS stacktrace reading `FATAL ERROR: Reached heap limit` is V8's hard heap cap — swap cannot help, raise `--max-old-space-size` instead (prefer the repo's own build script's value over any deployment brief's estimate; NODE_OPTIONS propagates to the bundler's worker children). `Aborted (core dumped)` with libc frames and <1G available is the OS-level case below.

1. `fallocate -l 4G /home/<user>/.swapfile && chmod 600 /home/<user>/.swapfile && mkswap /home/<user>/.swapfile && swapon /home/<user>/.swapfile`; add to /etc/fstab so it survives reboot. Place the file on the partition with free room.
2. Lower build parallelism too (`--max-workers 2` for expo/metro) — peak RAM scales with worker count, and a 15 GB box running Docker stacks plus desktop apps has only 3-6 GB free no matter what the heap flag says.
3. Pause idle staging containers for the build window (`docker stop ...`), restart immediately after.
4. Never trust a deployment brief's RAM estimate ("~3.5 GB is fine") — measure the real peak on the first attempt and add headroom before the retry.

## Verification after any partition/fs change

- `tune2fs -l <dev> | grep -E "state|Block count"` — state must be `clean`.
- `dmesg | grep -iE "ext4.*(error|warn)"` — expect nothing.
- `df -h` numbers match expectations; an unrelated e2fsck warning about a *mounted* fs ("still has errors" from a read-only check) is noise — tune2fs state is the authority.
