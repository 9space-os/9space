# What 9space changes in other projects' sources (as of 2026-11-12)

Every change to a template is kept as a patch series beside it, so that an
update is a rebase of that series.

| Part | Template | Patches | Where |
|---|---|---|---|
| 9front | git://git.9front.org/plan9front/9front `front` | 47 fixes for 9front itself | tree `sys/src/build/host/patch-upstream/` (its README: the status of each patch) |
| 9front, the port | `front` | branch `gcc` (minimal changes, each marked `/* GCC port */`), branch `main` | tree |
| Mesa | 26.2.8 | 49 | tree `sys/src/mesa/patches`, `sys/src/build/mesa/patches.sh` |
| Linux DRM | 7.3.11 (MIT files only, `vendor/`) | none; own versions in `replace/`, the LinuxKPI in `kpi/` (templates OpenBSD a561ccae7f9, FreeBSD a0acda9d27e2, drm-kmod drm_v6.14) | tree `sys/src/linux` (NOTICE, REJECTED, PROVENANCE) |
| gcc, binutils | gcc 16.2.0, binutils 2.47 | `gcc.patch`, `binutils.patch` | `toolchain/gcc/patches` |
| Rust | the nightly source archive (rust with cargo, backtrace, llvm-project; branch `plan9`), libc's crate, crates | rust 25, libc 7, llvm-project 1, cargo 3, backtrace 1, crates 43 | `toolchain/rust/patches` |
| Go | go1.27.5 (branch `plan9`) | 19 | `toolchain/go/patches` |
| Libraries for APE | expat, freetype, fontconfig, pixman, fcft, tllist, foot, xkbcommon, wayland, SDL3, GLFW, libffi | overlays/`plan9/` files per library | tree `sys/src/<lib>` (VERSION or VENDOR.json, archives in DISTFILES) |
| plan9port | 9fans/plan9port | none (used unchanged, `tools/plan9port`) | — |

Open: a rebase cycle per part (phase 2 of the roadmap), upstream
submissions where possible.

Candidates to send upstream:

- OpenBSD, `sys/dev/pci/drm/drm_linux.c` (our `sys/src/linux/kpi/linux/drm_linux.c`,
  2026-11-18): `idr_get_next`, `xa_get_next` and `xa_find` walk the splay tree from
  its start for each call, so `idr_for_each_entry` and `xa_for_each` are quadratic.
  9space splays the tree at the index and takes the root or its successor
  (amortized O(log n)). Found as aux/i915 spinning for minutes after a GPU client
  closed (shmem_release freeing a GEM object's pages one by one).
