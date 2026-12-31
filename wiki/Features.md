# Features

State of `main`, November 2026. "QEMU" means tested in `sys/src/build/host/tests/` under QEMU,
"hardware" on a real machine.

## System

| Feature | Status |
|---|---|
| 9front built with gcc: amd64, 386, arm64 | QEMU, hardware (amd64) |
| riscv64 (on `main` since 2026-11-28; port work on branch `riscv`) | QEMU (virt), hardware: the VisionFive 2 (`docs/visionfive2.md`: root on its SD card, Ethernet, USB, NVMe read; on branch `riscv`, not yet on `main`: HDMI with the kernel's console and rio at boot, the mode from the monitor's EDID (seen by devdraw captures; the monitor not yet)) |
| NIX application cores (branch `nix`) | QEMU |
| Self-hosting: the tree builds itself on 9space with the native gcc or clang | QEMU (`sys/src/build/host/guest/build-self.sh`) |
| APE with C99/C11, POSIX.1-2008, pthreads, ptys, eventfd, memfd | QEMU |
| Install/live CD, hybrid BIOS/UEFI/USB | QEMU, hardware |
| Installation profiles: `minimal`, `gpu`, `ui`, `full`, gcc/Rust/Go and the MCP server as options of each (`dist/bin/mkcd`) | QEMU: all four boot; `full` CD and USB, BIOS and UEFI, rio, USB, gcc, Go, Rust tests |
| Updates over HTTP: `pull(1)` (replica/pull through `replica/httpfs`: a signed index, each file checked by SHA-256; a gefs snapshot first, the way back), published by every `mkcd` | QEMU (`sys/src/build/host/tests/replica`); no server yet, the CDs ask a placeholder URL (GitHub) |
| gefs, the installer's default file system, built with gcc | QEMU (`sys/src/build/host/tests/replica`: ream, snapshots) |

## Toolchains on 9space

| Toolchain | Targets | Notes |
|---|---|---|
| gcc 16.2, binutils 2.47 | amd64, 386, arm64, riscv64 | C, C++ (libstdc++); `gccmk` (`ccmk(1)`) runs Plan 9 mkfiles with gcc |
| Rust | x86_64, i686, aarch64, riscv64gc (`*-unknown-plan9`) | std, cargo, rustdoc, rustfmt, clippy, rust-analyzer (amd64); cargo fetches from crates.io (the CD's CA roots) |
| clang, lld (LLVM 23), libc++ | amd64, 386, arm64, riscv64 | the whole tree builds with `CC=clang`, also on 9space itself; `clangmk` (`ccmk(1)`) runs Plan 9 mkfiles with clang; `#pragma varargck` |
| Go 1.27.5 | plan9/amd64, 386, arm64, riscv64 (riscv64 native on the VisionFive 2) | standard Go, no cgo; modules from the proxy over https |

## Graphics

| Feature | Status |
|---|---|
| gpu(4): drivers as user-space file servers (`/shr/gpu/N`) | QEMU, hardware |
| virtio-gpu with venus (Vulkan of the host) | QEMU |
| AMD amdgpu (Linux 7.3 DRM on the LinuxKPI), Mesa RADV | hardware: RX 7600 (VFIO) |
| Intel i915 (Linux 7.3 DRM on the LinuxKPI), Mesa hasvk | hardware: HD 5500 (X1 Carbon 3rd, the desktop on the GPU) |
| Vulkan 1.4 (`VK_PLAN9_surface`), OpenGL 4.6 / GLES 3.2 via zink, EGL | QEMU, hardware |
| Direct scanout, overlay planes | QEMU, hardware |

## Desktop

| Feature | Status |
|---|---|
| **wsys**: window system in Rust; composes on the GPU (or the processor); the desktop of the profiles `ui` and `full` (`desktop=rio` chooses rio) | QEMU, hardware |
| draw(3) programs and rio in wsys (rio(4) files) | QEMU |
| HiDPI (scale from `/dev/dpi`), themes (9space's, light and dark: [[Desktop]]), `wbar` | QEMU |
| **ui**: widgets described through files, and canvases a program draws itself (`ui(4)`), drawn by vello on wgpu or vello_cpu | QEMU |
| Wayland clients via `wlsys` (foot terminal, weston examples) | QEMU |
| SDL3, GLFW, winit, egui/eframe, iced | QEMU |
| **Browser**: Servo (nightly 2026-12-28, SpiderMonkey 153.9) with SpiderMonkey's JIT, WebRender on zink; `webfs-rs` for its requests; `browser [url]` (browser(1)); on the CD with `dist/bin/mkcd -browser` (ui, full) | QEMU: six real sites (Wikipedia, tagesschau, heise, GitHub, MDN) load, input (this nightly loads them about 4x slower than the one of 2026-11-29: open, browser/NOTES.md); hardware: X1 (an earlier build) |

## Tools

| Feature | Example |
|---|---|
| MCP server: an agent on Linux works on 9space | on the CD: `dist/bin/mkcd -mcp PROFILE`; by hand: `GOOS=plan9 GOARCH=amd64 go build -o 9front-mcp .` in `tools/mcp` |
| keen, a coding agent on 9space: in acme (`Keen`) or from rc (`/mnt/keen`), with a local model (llama.cpp) or a provider's API; gopls in acme through acme-lsp | `Keen` in acme's tag, `cat /mnt/keen/1/log` ([[Developing]]) |
| Guest control for debugging | `sys/src/build/host/debug/qemu-ctl.py DIR shot` |
| ui's clock profile on a 9space machine (all of its procs), by function and crate on the host | `secs=60 rc uiprof.rc` in wsys, then `xd2bin.py` and `binprof.py` (`sys/src/build/host/debug/uiprof`) |
| Test suites | `sys/src/build/host/tests/static`, `sys/src/build/host/tests/gpu`, `sys/src/build/host/tests/guest`, … (`sys/src/build/host/tests/README.md`) |
