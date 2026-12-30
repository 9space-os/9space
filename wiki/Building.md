# Building

Everything is built on a Linux host (x86-64) from the repositories of
[9space-os](https://github.com/9space-os) and the release archives they name.
The result is 9space for amd64, 386 and arm64 (the 9front tree built with gcc),
with gcc, Rust, Go, clang, OCaml and Nim for 9space, and an install CD.

From scratch it is a handful of commands (sections 2–5) and five to six hours,
mostly gcc, Rust and clang. Later builds are incremental and take minutes.

| Part | Where | What it is |
|---|---|---|
| plan9port | `tools/plan9port` | rc, yacc and the generators the tree's build runs on Linux |
| tree | `tree` | 9space's tree (9front's, with the GPU stack and the desktop); `sys/src/cmd/build` (build.exe) builds it |
| gcc | `toolchain/gcc` | gcc 16, binutils and GNU make for 9space: the cross compiler (Linux → 9space) and gcc on 9space |
| Rust | `toolchain/rust` | rustc, cargo and std for 9space (from Rust's nightly source archive) |
| Go | `toolchain/go` | Go for 9space (from Go's release archive) |
| clang | `toolchain/clang` | clang and lld for 9space, cross and native, with libc++ (from Rust's llvm-project: `toolchain/rust` has its sources) |
| OCaml | `toolchain/ocaml` | OCaml 5.5: the cross compiler for 9space, ocamlopt/ocamlc and dune on 9space (from OCaml's and dune's release archives); `build-toolchains -only ocaml`, on the CD with `all` or `-dev ocaml`: [[Toolchains]] |
| Nim | `toolchain/nim` | Nim 2.4: the compiler and its tools on 9space and the cross compiler (from Nim's release archive): [[Toolchains]] |

All paths come from `dist/paths.env`. Every command below starts in
`~/Devel/9space` unless it says otherwise.

## 1. Host

Install what [[Host-requirements]] lists under "Always", "Per architecture"
and "Toolchains"; for the CD and the tests also "Guests". Disk: about
170 GB (gcc 70, Rust 50, tree 20, Go 6, guest images 20).

## 2. The sources

```sh
mkdir -p ~/Devel/9space && cd ~/Devel/9space
git clone https://github.com/9space-os/9space dist
ln -s dist/CLAUDE.9space.md CLAUDE.md
dist/bin/repos --sources
(cd tools/plan9port && ./INSTALL)
```

`CLAUDE.md` in `~/Devel/9space` is a symbolic link to `dist/CLAUDE.9space.md`,
the guide for agents (Claude Code) working in the whole directory. It is not a copy:
the directory is not a repository, so the guide lives in `dist` and is changed
there only.

`dist/bin/repos` clones every part where `paths.env` puts it: the tree with its
branches (`main` checked out; `gcc`, `nix`, `riscv`, `upstream` as refs: a worktree
for one of them only with `--worktrees=riscv` etc.), gcc, Rust,
Go, clang, OCaml, Nim, Python, mcp, keen, the browser and plan9port, by HTTPS (no key needed). How you push is up to you; to push
by SSH, `NINESPACE_PUSH=git@github.com:9space-os dist/bin/repos` gives the remotes
of 9space-os (`dist`'s too) that push URL and leaves fetching as it is (a push URL
already set stays). `--sources` then runs each toolchain's `./fetch.sh`
and `dist/bin/fetch`:

- `toolchain/gcc/fetch.sh`: gcc, binutils, GNU make, gmp, mpfr, mpc (GNU's signatures,
  `sha256.txt`) into `src/`, our patches applied.
- `toolchain/rust/fetch.sh`: Rust's nightly source archive and libc's crate
  (signatures, `sha256.txt`) as the repositories `rust/` (its git data in
  `rust.git`) and `libc/`, our patches on their branch `plan9`; then
  `rust/bootstrap.toml`, `crates/` (the crates.io crates we change, the
  browser's too, fetched and checked against crates.io's index) and
  `cargo-plan9.toml`.
- `toolchain/go/fetch.sh`: Go's release archive as `go/`, our patches on its
  branch `plan9`.
- `toolchain/ocaml/fetch.sh`: OCaml's release archive as `ocaml/` and dune's as
  `dune/`, our patches on their branch `plan9`.
- `toolchain/nim/fetch.sh`: Nim's release archive as `nim/`, our patches on its branch
  `plan9`.
- `toolchain/python/fetch.sh`: CPython's and OpenSSL's release archives as `python/` and
  `openssl/`, our patches on their branch `plan9` (only for APE's tests: [[Testing]]).
- `dist/bin/fetch`: the archives of `distfiles.list` (Mesa, Wayland, SDL3, …)
  into `distfiles/`, checked by sha256.

`toolchain/clang` has no download of its own: its sources are the
llvm-project `toolchain/rust/fetch.sh` makes (`toolchain/clang/fetch.sh` only
checks them; `dist/bin/repos --sources` runs it after Rust's).

plan9port's `./INSTALL` builds it in place (a few minutes). It writes its own
directory into about 75 of its files; that is expected, and `dist/bin/repos`
knows it.

## 3. Toolchains

```sh
dist/bin/build-toolchains            # amd64 386 arm64 riscv64; or name the architectures
```

It builds gcc, Rust, Go and clang for 9space, and of the tree only what they are built
against. The tree of an installation profile comes after it (section 4). It runs
these steps in order, each one's output in `dist/logs/<step>.log`, and stops at
the first failure, showing the end of its log:

| Step | Runs | Time here |
|---|---|---|
| `tree-base` | of the tree, for each arch: `prep`, `libc`, `libs` and APE's libraries (`sys/src/ape/lib/*`): gcc's sysroot, what the toolchains link against | a few min |
| `gcc-A` | `toolchain/gcc`: `objtype=A ./build.sh cross hostlibs native` | 10 min per arch |
| `rust-stage1` | `toolchain/rust/rust`: `./x build --stage 1 library --target <Linux and the arches>` (downloads Rust's stage-0 compiler and its LLVM) | 10 min |
| `rust-src` | `./x dist rust-src`: std's sources, for rust-analyzer (`rust/build/dist`; target-independent) | 1 min |
| `llvm-A` | `objtype=A scripts/build-llvm.sh`: LLVM for 9space | 15 min per arch |
| `rustc-A` | `./x build --stage 2 --host T --target T compiler/rustc src/tools/rustdoc src/tools/rustfmt src/tools/clippy` (amd64 also `rust-analyzer-proc-macro-srv`) | 10–25 min per arch |
| `stage1-again-A` | `./x build --stage 1 library …` (stage 2 removed the other targets' std) | 1 min |
| `cargo-A` | `objtype=A scripts/build-cargo.sh`: cargo for 9space (its output starts anew when the stage-1 std changed: `tests/out/cargo-port.std`) | 5 min |
| `ra-amd64` | `objtype=amd64 scripts/build-rust-analyzer.sh`: rust-analyzer for 9space (amd64 only so far; `tests/out/ra-port`) | 4 min |
| `install-A` | `objtype=A scripts/install.sh`: `out/A`, which is `/A/rust` on 9space | 1 min |
| `go-A` | `toolchain/go`: `objtype=A scripts/build.sh && scripts/install.sh` (the host Go only for the first arch) | 1–3 min |
| `clang-host` | `toolchain/clang`: `./build.sh host`: clang and lld for Linux with every 9space target (from `toolchain/rust`'s llvm-project, which need not be built) | 30–45 min |
| `clang-A` | `objtype=A ./build.sh sysroot runtimes native`: the tree of A as the sysroot (tree-base's APE, libz for lld), libc++ and compiler-rt, then clang and lld for 9space in `out/A` (`/A/clang` there) | 45–65 min per arch (with a warm ccache 15–20) |
| `ocaml-host` | `toolchain/ocaml`: `./build.sh host`: the host OCaml (ocamlopt, ocamlc for Linux, to bootstrap the cross and native compilers) | 2–4 min |
| `ocaml-A` | `objtype=A scripts/build.sh cross native dune opam && scripts/install.sh`: the cross compiler for A, ocamlopt/ocamlc, dune (its bootstrap compiles all of dune with the cross compiler under the host toplevel) and opam (cross-compiled with a dune for Linux) on 9space, then `out/A` (`/A/ocaml` there); needs gcc's cross compiler for A | 3–7 min per arch |
| `nim-host` | `toolchain/nim`: `scripts/build.sh host`: Nim for Linux, from the release's C files, which knows the target `plan9` | 3 min |
| `nim-A` | `objtype=A scripts/build.sh native && scripts/install.sh`: nim, nimsuggest, nimgrep, nimpretty, testament and nimble for 9space, then `out/A` (`/A/nim` there); needs gcc's cross compiler for A | 1–2 min per arch |

The times are those of the development machine; a smaller one (a laptop) takes
several times as long. A is amd64, 386, arm64, riscv64; T is the Rust target (`x86_64-unknown-plan9`,
`i686-unknown-plan9`, `aarch64-unknown-plan9`, `riscv64gc-unknown-plan9`). riscv64's gcc needs
`riscv64-linux-gnu-gcc`, see [[Host-requirements]]. OCaml
has amd64, arm64 and riscv64 (no 386: bytecode only), built with gcc's cross
compilers. `dist/bin/build-toolchains -n` prints the steps with their full
commands. The steps one by one, by hand: [[Building by hand|Building-by-hand]].

When a step fails, read its log and fix the cause. Then continue from that
step; the steps before it are done:

```sh
dist/bin/build-toolchains -from rustc-386
```

(`-from tree-first`, the step's old name, still works: it means `tree-base`.)

Only some of the toolchains: `-only` with a comma-separated list of `gcc`,
`rust`, `go`, `clang`, `ocaml`, `nim`, or `all` (the others' steps are left out; `tree-base` runs
when gcc, Rust or clang is among them); without `-only` it is all but OCaml. Rust is built with gcc's cross
compilers: `-only rust` without `gcc` refuses to start unless gcc was built
before for each arch. OCaml and Nim likewise need gcc: `-only ocaml` or `nim` without `gcc`
refuses unless gcc was built before for each arch.

```sh
dist/bin/build-toolchains -only go              # Go for amd64 386 arm64 riscv64, nothing else
dist/bin/build-toolchains -only gcc,rust amd64  # gcc and Rust for amd64
dist/bin/build-toolchains -only gcc,ocaml amd64 # gcc and OCaml for amd64 (no 386 port)
```

## 4. The tree of a profile

```sh
dist/bin/build-profile full                   # amd64; or: build-profile ui amd64 386
```

`build-profile PROFILE [ARCH...]` builds of the tree only what the profile's CD
has (the profiles: section 5, "Installation profiles"), with what
`build-toolchains` made. These are the groups of the tree's top manifest
`sys/src/build/build.$ARCH.json` it builds:

| Profile | Groups | Needs |
|---|---|---|
| every one | `prep libc libs klibs cmds kernelgen kernel`, the kernel's a.out; amd64: of `linux` the LinuxKPI and `aux/rtw89` (WLAN, on every CD) | the host's gcc |
| `gpu` | + `linux` (aux/i915, aux/amdgpu), `ape` (Mesa) | gcc's cross compiler |
| `ui` | + `ape` (Wayland, foot, the fonts' libraries, Mesa for wsys), `rust` (wsys, ui, term, …) | gcc's cross compiler, Rust |
| `full` | all of them: the whole tree | both |

It ends with `sys/src/build/step/check-install.py -x`: everything the profile has is
there, and what it leaves out is not missing (`NNN files expected, ok`). What a
profile leaves out is listed in `cache/build/PROFILE.ARCH.omitted`. `-n` prints
the steps only. `-cd` makes the CD right after (amd64, 386); `mkcd`'s options
go before the profile:

```sh
dist/bin/build-profile -cd minimal            # then dist/bin/mkcd minimal
dist/bin/build-profile -cd -dev rust -mcp ui  # mkcd -dev rust -mcp ui
```

The builds are incremental (`build.exe -D`): a later `build-profile full` after
`build-profile minimal` builds only the missing groups. `dist/bin/build-all
[ARCH...]` builds the whole tree, as `build-profile full` does, without the check
against a profile.

## 5. Boot loaders and the CD

The boot loaders are built with the Plan 9 C compilers (from 9front) inside the
built system, in a QEMU guest (needs "Guests" of [[Host-requirements]]):

```sh
cd tree && sys/src/build/host/guest/build-boot.sh && cd ..
dist/bin/mkcd full                    # ~/Devel/9space/cache/cli/9space-full.amd64.iso
```

The CD of a profile needs the tree built for it (section 4): `mkcd minimal`
after `build-profile minimal`, `mkcd full` after `build-profile full`. A CD of a
profile the build does not cover stops at stage-dist's check
("distribution incomplete"). After `clean-build tree` the boot loaders are gone
too: without `build-boot.sh` first, mkiso stops at "no 386/mbr".

### Installation profiles

`dist/bin/mkcd PROFILE` makes the CD of one profile. Every profile comes from
the same build of the branch `main`; a profile only decides which files go on
the CD, and so onto the system installed from it.

| Profile | On the CD | Size (amd64) |
|---|---|---|
| `minimal` | the base system: rio, VESA | 330 MB |
| `gpu` | + the GPU stack: gpu(4)'s drivers (i915, amdgpu, virtiogpu), Mesa's Vulkan, the Vulkan programs | 1.3 GB |
| `ui` | + the desktop: wsys, the ui framework, term, foot, Wayland, the TrueType fonts and themes; wsys composes on the processor and is the desktop (`desktop=rio` in plan9.ini: rio) | 670 MB |
| `full` | `gpu` and `ui`, with gcc, Rust, Go, clang, OCaml and Nim | past 2 GB |
| `nix` | the branch `nix`: the base system with NIX's kernel; no GPU stack, no desktop | 340 MB |

`nix` is the one profile not made from `main`: its CD comes from the tree's
branch `nix` (the base system with NIX's kernel, its application and
kernel cores: `*nixac`, `*nixkc` in plan9.ini(8)), without the GPU stack, the
desktop and `pull(1)`, for amd64 only. It needs that branch's build in its
worktree first:

```sh
dist/bin/repos --worktrees=nix tree
cd tree-nix
(cd sys/src/cmd/build && GO111MODULE=off go build -o build.exe .)
CC=gcc ARCH=amd64 sys/src/cmd/build/build.exe
sys/src/build/host/guest/build-boot.sh
cd ..
dist/bin/mkcd nix                             # 9space-nix.amd64.iso
dist/bin/mkcd -dev all nix                    # with gcc, Rust and Go (1.5 GB; nix has no clang yet)
```

The languages are an option of every profile: `-dev` takes `gcc`, `rust`,
`go`, `clang`, `ocaml`, `nim` (comma-separated), `all` or `none`. The default is `all` for
`full` and `none` for the others. Rust, clang and OCaml link with gcc's files
(APE's libraries in `/$objtype/lib.gcc`) and Nim compiles with gcc, so they bring gcc along. `all` includes
OCaml, which `build-toolchains` builds only with `-only ocaml` (not in its
default): build it before `mkcd full`. With
clang the CD also carries what `objtype=386` and `objtype=arm64` builds need
(their clang runtimes, `lib.gcc` without the GPU stack's archives, `plan9.ld`:
about 50 MB each), for the machines whose runtimes `toolchain/clang` has built.
`nix`'s branch stages no clang yet: there `all` means gcc, Rust and Go. Every CD
has the CA roots (`/sys/lib/tls/ca.pem`), by which webfs(4), cargo and go check
https servers. A server without a CA (self-signed) goes into `/sys/lib/tls/webfs`:
`x509 sha256=...`, as webfs' error names it.

`-mcp` puts the MCP server on the CD, with any profile of `main`: `/$objtype/bin/9front-mcp`
(built with 9space's Go from `tools/mcp`) and its example deny list as
`/sys/lib/mcp/deny`. It lets an agent on another machine work on the installed
system; how to start it and what guards it: `tools/mcp/README.md`.

`-keen` puts keen, the coding agent, on the CD, with any profile of `main`: `keenfs`
and its acme client `Keen` in `/$objtype/bin`, and in `/sys/lib/keen` an example
configuration (`configs.example.json`, for a llama.cpp server), keen's licence
(MIT) and the licences of the Go modules it links (`LICENSES`); the CA roots too,
for the providers' APIs. `tools/keen`'s `scripts/cd-files.sh` builds it with
9space's Go (the modules come from Go's proxy, checked by `go.sum`). How to use
it: [[Developing]].

`-browser` puts the browser on the CD, with `full` (it runs in wsys, with the desktop's
fonts, and draws on a GPU driver of the `gpu` group), amd64 only: Servo for 9space's `servoshell` and `webfs-rs` in
`/$objtype/bin`, the script `browser` (`browser [url]`, browser(1)) in `/rc/bin`, the
CA roots, and in `/sys/lib/browser` its licences (Servo and SpiderMonkey are
MPL-2.0: `browser/LICENSES.md`) with the MPL's source offer (`SOURCES`: the archives
and the commits of the patch series the programs are built from). It takes the
programs as `browser/build.sh` left them: `servoshell` from `browser/out/amd64-production`
(Servo's `production` profile: LTO, a fifth smaller, as fast), `webfs-rs` from
`browser/out/amd64`. Build the browser first (after `build-toolchains`, on the tree's build):

```sh
browser/fetch.sh && browser/build.sh          # once fetched; ~50 min from scratch
PROFILE=production browser/build.sh servoshell   # the CD's servoshell, ~20 min more
objtype=arm64 browser/build.sh   # SpiderMonkey alone (jsrun, its tests), also riscv64
dist/bin/mkcd -browser full                   # 9space-full-browser.amd64.iso
```

mkcd refuses a production `servoshell` older than the release one (a stale build).

Before handing such a CD to others, the commits `SOURCES` names (the browser's and
the Rust toolchain's) must be public: the MPL's source offer points at them.

```sh
dist/bin/mkcd minimal                         # 9space-minimal.amd64.iso
dist/bin/mkcd -dev all minimal                # minimal with gcc, Rust, Go, clang, OCaml and Nim
dist/bin/mkcd -dev rust gpu                   # 9space-gpu-dev-rust.amd64.iso
dist/bin/mkcd -ini 'desktop=rio' ui           # rio instead of wsys, the ui CD's default
dist/bin/mkcd -mcp minimal                    # with the MCP server: 9space-minimal-mcp.amd64.iso
dist/bin/mkcd -keen minimal                   # with keen: 9space-minimal-keen.amd64.iso
dist/bin/mkcd -mcp -browser full              # 9space-full-mcp-browser.amd64.iso
dist/bin/mkcd -o /tmp/x.iso full 386          # 386 (no GPU stack there)
FIRMWARE=0 dist/bin/mkcd minimal              # without the WLAN and GPU firmware
```

Every CD carries the WLAN and GPU firmware from linux-firmware that 9space's
drivers load: `tree/sys/src/build/host/guest/firmware.spec` names it, of its globs
(amdgpu, i915, rtw89) only what the drivers declare (`firmware.used`, made by
`sys/src/build/host/guest/firmware-used.py` from the drivers' sources), each file checked
against `firmware.list`;
`FIRMWARE=0` leaves it out. After a package update of linux-firmware the check
stops `mkcd`: `dist/bin/mkfirmware -u` makes the list anew (commit it).
The CDs go to `~/Devel/9space/cache/cli` (`-o` for another place). `-ini` takes
lines `name=value` for the CD's `plan9.ini`. The groups and their files are
listed in `tree/sys/src/build/host/guest/profiles`. `mkcd` needs the tree's build for the
profile (`dist/bin/build-profile PROFILE`) and takes a QEMU guest (one at a time); it does not start while `build-all` or
`build-profile` runs.

The ISO is hybrid (BIOS, UEFI, CD or USB stick). At boot it asks for the
screen (`monitor`, default `vesa`):

| Answer | Screen |
|---|---|
| `vesa` | the firmware's VESA modes; works on every PC, no acceleration |
| `i915` | Intel graphics through the GPU stack (`aux/i915`, gpu(4)) |
| `amdgpu` | AMD graphics through the GPU stack (`aux/amdgpu`, gpu(4)) |
| `virtiogpu` | QEMU's virtio-gpu (`aux/virtiogpu`, gpu(4)) |

With `i915`, `amdgpu` or `virtiogpu` the driver sets up the screen itself; if
it has no picture after 60 seconds, the screen falls back to VESA. Its log
goes to the boot stick's ESP as `i915boot.log`, `amdgpuboot.log` or
`virtiogpuboot.log`. Details: gpu(4).

### In QEMU

| QEMU display | Answer |
|---|---|
| `-vga std` (QEMU's default) | `vesa` |
| `-vga none -device virtio-vga` | `virtiogpu` |
| `-vga none -device virtio-gpu-gl-pci,…` | `virtiogpu`: 3D, Vulkan (venus) and GL (virgl) on the host's GPU |

For 2D use `virtio-vga`, not `virtio-gpu-pci`: it also has a VGA screen, so the
boot loader and the boot questions are visible. `aux/virtiogpu` drives both.

For example, the CD with virtio-gpu:

```sh
qemu-system-x86_64 -enable-kvm -m 4096 -cdrom ~/Devel/9space/cache/cli/9space-full.amd64.iso \
	-vga none -device virtio-vga
```

3D needs a GPU on the host with Vulkan, KVM, and QEMU with virglrenderer.
These are the options `tree/sys/src/build/host/tests/gpu/run.sh` boots with:

```sh
-enable-kvm -cpu host -m 1024 -vga none \
-device virtio-gpu-gl-pci,blob=true,venus=true,hostmem=256M \
-object memory-backend-memfd,id=mem1,size=1024M,share=on -machine memory-backend=mem1 \
-display egl-headless
```

`-m` must be the memory backend's size. For a window instead of
`egl-headless`, QEMU's `-display gtk,gl=on` should work, but the tests don't use it.

To skip the question, make a CD with the answer in its `plan9.ini`:

```sh
dist/bin/mkcd -ini 'monitor=virtiogpu' full    # or vesa, i915, amdgpu
```

A CD without the GPU stack (`minimal`, `ui`) asks only for VESA's kinds of
screen. If `monitor` names a GPU driver anyway, it says so and takes VESA.

The guest that makes the CD writes the image into a file system (hjfs) on its
scratch disk, not into memory: it gets 2 GB of memory whatever the CD's
size, so an 8 GB machine makes the full CD too. mkiso sizes the disk from
the staged tree (about three times its size, sparse: only what is written
takes room on the host). It stops with a message when the host has less
memory available (`MEM=` to set it; `mkcd` runs
`tree/sys/src/build/host/guest/mkiso.sh`).

## 6. Tests

```sh
cd tree
bash sys/src/build/host/tests/static/run.sh       # seconds: manifests, licences, layouts (needs the Linux sources, see Host-requirements)
bash sys/src/build/host/tests/run.sh guest boot   # the system boots and works in QEMU
bash sys/src/build/host/tests/gpu/run.sh          # ~1 h: LinuxKPI selftests, virtio-gpu, Vulkan, GL, wsys (needs a host GPU)
```

The CD tests (`bash sys/src/build/host/tests/run.sh iso`) make a CD of their own; to test a
profile's CD instead: `ISO=~/Devel/9space/cache/cli/9space-ui.amd64.iso bash sys/src/build/host/tests/run.sh iso`.

Only one guest at a time: they share `~/Devel/9space/cache/cli` (`CLI_DIR`).

All of it in one go, and the build with 9front's own compilers and mkfiles (kencc, gccmk, clangmk) too: `dist/bin/check`, see [[Testing]].

## Later: updating

```sh
dist/bin/repos           # fast-forwards every part that is clean and on its branch
dist/bin/status          # each part against manifest.json
```

Then rebuild what changed:

| What changed | Then |
|---|---|
| only the tree | `dist/bin/build-profile PROFILE [ARCH...]`, or everything: `dist/bin/build-all amd64 386 arm64` (`build.exe -D`: only what is out of date; seconds when nothing is) |
| gcc's patches or `sources.txt` | `cd toolchain/gcc && rm -rf src && ./fetch.sh && cd ../..`, then `dist/bin/build-toolchains -from gcc-amd64` (Rust and the tree depend on gcc), then `dist/bin/build-profile PROFILE` |
| Rust's patches (`toolchain/rust/patches/*`, not `crates`) | `cd toolchain/rust && scripts/rust-patches.sh apply && cd ../..`, then `dist/bin/build-toolchains -from rust-stage1` |
| a crate patch (`toolchain/rust/patches/crates`) | `cd toolchain/rust && scripts/crates-patch.sh apply && scripts/cargo-config.sh && cd ../..`, then `dist/bin/build-toolchains -from cargo-amd64`; for a crate of the browser (dlib, imsz, inventory, ipc-channel, libsqlite3-sys 0.41.0, mozangle, rustls-platform-verifier 0.7.1, surfman, webdriver, wr_glyph_rasterizer) `browser/build.sh` instead |
| Rust's `sources.txt` (a new nightly) | `cd toolchain/rust && rm -rf rust rust.git libc && ./fetch.sh && cd ../..`, then `-from rust-stage1` |
| Go's patches or `sources.txt` | `cd toolchain/go && rm -rf go && ./fetch.sh && cd ../..`, then `-from go-amd64` |
| `distfiles.list` | `dist/bin/fetch`, then `dist/bin/build-profile PROFILE` (or `build-all amd64 386 arm64`) |
| plan9port | `cd tools/plan9port && git checkout . && git pull && ./INSTALL` (`dist/bin/repos` says so too) |

`rm -rf src`, `go` or `rust` throws away work in those directories; the
patches are the record (each toolchain's README says how to write them back).
`rust-patches.sh apply` stops by itself if `plan9` has commits of its own
that the patches lack.

## Updating installed machines

A machine installed from a CD is brought up to the tree's build with an
update archive of the same profile and options as its CD (`mkupdate`
takes mkcd's `-dev`, `-mcp`, `-keen`, `-browser`). The CDs and update archives
carry the WLAN and GPU firmware; `FIRMWARE=0` in front of `mkcd` or
`mkupdate` leaves it out. `mkfirmware` packs the firmware alone, for a
machine installed without it or after a new linux-firmware.

```sh
dist/bin/mkupdate full amd64        # cache/cli/9space-update-full.amd64.tgz (mkupdate -mcp -browser full ...: as the CD)
FIRMWARE=0 dist/bin/mkupdate full   # the same without /lib/firmware
dist/bin/mkfirmware [-u]            # cache/cli/9space-firmware.tgz: WLAN and GPU firmware (linux-firmware, checked by firmware.list)
```

On the machine (both archives the same way):

```rc
mkdir /tmp/up && cd /tmp/up && tar xzTf /path/to/9space-update-full.amd64.tgz && rc apply.rc
fshalt -r
```

Over the network, without copying the archive first: serve it from the
host (only that file, in a directory of its own, on the host's LAN
address; not while `dist/bin/instance up` or `update` runs, which serves on
the same port) and let the machine fetch and unpack it in one go:

```sh
mkdir -p cache/up && ln -sf "$PWD"/cache/cli/9space-update-full-mcp-browser.amd64.tgz cache/up/up.tgz
(cd cache/up && python3 -m http.server 18099 --bind HOSTADDR)
```

```rc
mkdir /tmp/up && cd /tmp/up && hget http://HOSTADDR:18099/up.tgz | gunzip | tar xT && rc apply.rc
```

Through 9front-mcp (an agent's way, `tree/sys/src/build/host/guest/mcp.py` with
`MCPURL` and `MCPTOKEN` of the machine) the same line runs detached, as the
copy takes longer than an MCP call may: `{rfork sF; ... >/tmp/up.log >[2=1]}
</dev/null >/dev/null >[2=1] &`, then read `/tmp/up.log` until it ends with
`apply: done`. The update replaces `/amd64/{rust,go,clang,ocaml,nim,gnu}` under the running
MCP server: gcc and rustc are back in its namespace after the reboot. Stop
the HTTP server afterwards.

`apply.rc` copies the archive's `root/` over the system (the file server's
permission checks off meanwhile: hjfs's and cwfs's `allow`; on gefs through its
permissive attach to `%main`, which the user must be in `adm` for) and puts the new kernel into 9fat, the old
one as `9pc64.orig`. A program
that runs is not written over, as it reads its text from its file while it runs: the old
one is put aside as `NAME.running` beside the new one, and the next update removes
it. The machine's own files are left alone (`/adm`,
`/cfg`, `/usr`, `/mail`, `/lib/ndb/local`, `plan9.ini`). What the last
update put on and this one no longer has (old sources, programs,
libraries) is removed: each update leaves the list of its paths in
`/sys/lib/dist/update.files`, and `apply.rc` compares the machine's list
with the new one; `rc apply.rc -n` names those paths and changes nothing.
A machine installed from a CD has no list yet, so its first update
removes nothing. The list and `/sys/lib/dist/update` (the update's
fingerprint) are written last, after the copy and the kernel: an update that
breaks off (a full disk) leaves the machine's old fingerprint, so it is not
taken for current, and the next update puts it on again. The toolchains (`/amd64/rust`, `go`, `gnu`) are replaced
whole. Free space: the unpacked archive (3.5 GB for `full`) and, on gefs,
what the update replaces as well: gefs takes snapshots each minute, hour
and day by default, and they keep the old files beside the new ones, so a
small disk fills (20 GB did for `dist/bin/instance`, which therefore turns
them off: `retain - none`, gefs(8)); delete old snapshots first
(`delsnap`) if the disk is tight. `mkfirmware`'s archive only adds. pull(1) (mkcd's replica) is the
update over HTTP. `mkfirmware` stops when the host's linux-firmware is not the one
`tree/sys/src/build/host/guest/firmware.list` was made from (e.g. after a package
update): `dist/bin/mkfirmware -u` makes the list anew from it and then the
archive; commit the list.

## From scratch again

```sh
dist/bin/clean-build -n          # what would go
dist/bin/clean-build             # asks, then removes it
dist/bin/build-toolchains && dist/bin/build-profile full
```

`clean-build` removes everything the build made: in the tree every file git
does not track (`git clean -fdx`, but `sys/src/build/host/tests/hw/results/`), the toolchains'
`build/` and `out/` directories, Go's `go/bin` and `go/pkg`, `cache/build`,
`cache/mesa` and `dist/logs`. `build.exe -clean` is not enough for that: it knows
only the manifests' objects, not what their steps and the installs make. The
sources and the downloaded archives stay. So does Rust's download cache
(`rust/build/cache`), unless `-downloads`. The guests' images and CDs
(`cache/cli`) go only with `-cli`. Single parts: `clean-build rust go`. Before it
asks, it lists the tree's untracked files that look like sources, since a new
file not yet in git would be lost too. It does not start while a build runs.

## Not in `build-toolchains`

- **Self-hosting**: the tree built inside 9space with the native gcc,
  `tree/sys/src/build/host/guest/build-self.sh`.
- **Real hardware** (VFIO GPU tests): `tree/sys/src/build/host/tests/README.md`.
