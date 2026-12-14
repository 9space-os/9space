# 9space

Working name of a distribution built on 9front: the gcc-built tree with
the GPU stack (gpu(4), the LinuxKPI with Linux's DRM drivers, Mesa), the
window system wsys and the ui framework, and the toolchains gcc, Rust and
Go for it.  This repository holds what ties the parts together:

- `paths.env`: where each part is (the only place with paths; the
  scripts of the tree and the toolchains read it)
- `manifest.json`: the parts, their branches and the commits that belong
  together
- `bin/`: `repos [-n] [--sources]` (clones the parts from GitHub or
  fast-forwards them), `status` (each part against the manifest), `pin` (the
  manifest from the parts' heads), `fetch` (the archives of
  `distfiles.list` into DISTFILES, checked by sha256), `build-toolchains [-n] [-from STEP] [ARCH...]`
  (gcc, Rust and Go from scratch, with the part of the tree they need, step by
  step, logs in `logs/`), `build-profile [-n] [-cd] PROFILE [ARCH...]` (the tree
  for one installation profile, only its parts, optionally its CD),
  `build-all [-iso] [ARCH...]`
  (checks the toolchains, builds the whole tree, optionally the amd64 CD),
  `clean-build [-n] [PART...]` (removes what the build made, for a fresh build)
- `CLAUDE.9space.md`: the guide for agents working in ~/Devel/9space
  (its `CLAUDE.md` is a symlink to it)
- `wiki/`: the English documentation (GitHub wiki format: Home, Repositories,
  Branches, Building, Releasing, Features)
- `docs/`: `roadmap.md`, `upstream.md` (bringing in 9front), `merge-build.md` (building and testing after it), `patches.md`

The parts (in ~/Devel/9space, beside this repository, `dist/`):

| part | what |
|---|---|
| `tree` | the 9front tree (branch `main`); worktrees `tree-gcc` (gcc), `tree-nix`, `tree-riscv`, `tree-upstream` |
| `toolchain/gcc` | gcc 16 and binutils for 9front (cross and native) |
| `toolchain/rust` | Rust for 9front |
| `toolchain/go` | Go for 9front |
| `tools/mcp` | MCP server: an agent on Linux works on 9front |
| `browser` | Servo for 9space: servoshell, servoshot, webfs-rs (MPL-2.0: Servo's licence) |
| `tools/plan9port` | Plan 9 from User Space: rc, yacc, the host build's generators (9fans', unchanged) |
| `distfiles` | the releases' archives other projects' sources come from (DISTFILES) |
