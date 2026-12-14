# Building and testing after a 9front merge

The steps between "the merge is committed" and "push, pin". How the merge itself is
made: `upstream.md`. What each build step does: the wiki's Building-by-hand page.

A merge is not finished when git is clean. It is finished when every branch that
got it has been built and tested.

## In short

`dist/bin/build-all` and `dist/bin/check` work on **`tree` (branch `main`) only**.
They never build `tree-gcc`, `tree-nix` or `tree-riscv`: there, run the build tool
by hand, in that worktree.

| Order | Worktree | Build | Test |
|---|---|---|---|
| 1 | `tree-gcc` | amd64, 386, arm64 by hand | static, build, guest, boot |
| 2 | `tree` | `dist/bin/build-all amd64 386 arm64 riscv64` | `dist/bin/check -gpu` |
| 3 | `tree-nix` | amd64, 386, arm64 by hand | static, build, boot, nix |
| 4 | `tree-riscv` | riscv64 by hand | static, then boot and guest with `objtype=riscv64` |

`gcc` comes first: an error found there is fixed there and merged into the others
again. `upstream` is not built: its commits are patches for 9front.

## Rules

- One build at a time in a worktree: the architectures share the object files. So
  amd64, 386 and arm64 one after another, never in parallel.
- One QEMU guest at a time in all of 9space (they share `cache/cli`), and no build
  beside it. `build-boot.sh` and the tests `guest`, `boot`, `nix` and `gpu` start guests.
- Commit first, then build, so that the result belongs to a commit. After a fix: commit,
  merge it into the other branches, build again (only what changed is built).
- Never commit what the build makes (`*.o`, `cnam.c`, `build.exe`, kernels).
  `git status` lists them as untracked; that is normal. `git add FILE`, never `-A`.

## 1. A worktree by hand (gcc, nix, riscv)

Start in the worktree, here `tree-gcc`:

```sh
cd ~/Devel/9space/tree-gcc
```

**First the build tool.** Always build it anew after a merge: a new worktree has none,
and an old one may not understand the new manifests.

```sh
(cd sys/src/cmd/build && GO111MODULE=off go build -o build.exe .)
```

**Then each architecture**, one command after the other:

```sh
L=~/Devel/9space/dist/logs; mkdir -p $L; B=$(git branch --show-current)

PLAN9=$PWD CC=gcc ARCH=amd64 sys/src/cmd/build/build.exe -D > $L/merge-$B-amd64.log 2>&1; echo "exit $?"
PLAN9=$PWD CC=gcc ARCH=386   sys/src/cmd/build/build.exe -D > $L/merge-$B-386.log 2>&1; echo "exit $?"
PLAN9=$PWD CC=gcc ARCH=arm64 AR=gcc-ar NM=gcc-nm RANLIB=gcc-ranlib \
	sys/src/cmd/build/build.exe -D > $L/merge-$B-arm64.log 2>&1; echo "exit $?"
```

- `-D` builds only what is out of date. Changing the architecture rebuilds everything.
- arm64 needs the `gcc-ar`, `gcc-nm`, `gcc-ranlib` settings: without them its `ar` may hang.
- On `tree-riscv` it is `ARCH=riscv64` alone, as amd64's command.
- A whole architecture takes about two minutes on `gcc` and `nix`. A caller with a time
  limit per command (an agent) should allow ten.

**A good build** ends with exit 0 and the line `NNN files expected, ok`:

```sh
grep 'files expected' $L/merge-$B-*.log
tail -30 $L/merge-$B-amd64.log      # when one failed
```

Compiler warnings are normal, errors are not.

**Then arm64's boot image.** Its guest boots `arm64/9qemu.u`, which the build does not
make. `build-boot.sh` makes it in an amd64 guest, so amd64 and arm64 must be built:

```sh
sys/src/build/host/guest/build-boot.sh
```

- In a new worktree the arm64 build therefore ends with `missing tree /arm64/9qemu.u
  (kernel)` and exit 1. If that is the only `missing` line, the build is good: run
  `build-boot.sh`, then check without building:
  `objtype=arm64 python3 sys/src/build/step/check-install.py` says `ok`.
- `build-boot.sh` comes **after** the last arm64 build, every time. A 9qemu.u older than
  `arm64/9qemu` starts no guest, and the boot test hides the reason: it ends within
  seconds with `PASS boot to the console` and 9 failures without output. The reason shows with
  `objtype=arm64 sys/src/build/host/guest/boot-cli.sh 'echo hello'`
  (`9qemu.u is older than arm64/9qemu`).

**Then the tests**:

```sh
bash sys/src/build/host/tests/run.sh static build guest boot     # amd64
objtype=386 bash sys/src/build/host/tests/run.sh boot
objtype=arm64 bash sys/src/build/host/tests/run.sh boot
```

Each category ends with `-- N passed, M failed`, and the run with `all categories
passed` or `failed categories: ...`. On `nix` add the category `nix`. On `riscv`:

```sh
bash sys/src/build/host/tests/static/run.sh
objtype=riscv64 bash sys/src/build/host/tests/run.sh boot guest
```

## 2. main (`tree`)

```sh
cd ~/Devel/9space
dist/bin/build-all amd64 386 arm64 riscv64
dist/bin/check -gpu            # static build guest boot gpu
```

`build-all` renews the build tool itself and uses the toolchains that are there; it names
a missing one and skips what needs it. The gpu stage takes about an hour and needs a
host GPU. The logs: `dist/logs/check-STAGE.log`; `check` ends with one line per stage.
`check` tests amd64; for 386 and arm64 the commands of section 1, in `tree`
(arm64 again after `build-boot.sh`).

When front changed libc, the compilers or many mkfiles, also `dist/bin/check -native`
(9front's own compilers and mkfiles in a guest, hours). Whether a change to
`sys/include`, libc or APE needs new toolchains (`dist/bin/build-toolchains`, hours)
is the user's decision: ask.

## When something fails

| What you see | Why | Do |
|---|---|---|
| `build.exe: No such file or directory` | a new worktree | build the build tool (section 1) |
| `CCRT not set: build.exe is older than the manifests` | an old build tool | the same |
| static: `rebootcode.i`, `errstr.h`, `initcode.i: No such file` | a kernel not built yet; `gcc` and `nix` check all three | build amd64, 386 and arm64, then static again |
| static: `... differs from its generator's output` | front changed a mkfile | regenerate the manifests (below), commit, merge into the other branches |
| `missing tree /arm64/9qemu.u` | no `build-boot.sh` yet | `build-boot.sh` (section 1) |
| lines `nocross ...` or `norust ...` | no cross gcc or no stage-1 rustc | a toolchain is missing: ask the user |
| `another build-all runs`, `a guest ... runs` | something else is at work | wait for it; do not kill it |
| arm64's boot test: 9 failures within seconds | `9qemu.u` older than the kernel | `build-boot.sh`, then the test again; no build in between |
| the boot test fails with an empty console | seen now and then in the first guest after another | run it once more; if it fails again, it is an error |

The manifests, on the branch where static fails (`riscv64` only on `main` and `riscv`):

```sh
for a in amd64 386 arm64; do
	for g in genlibc genlibs gencmds genbuild genmusl; do
		objtype=$a python3 sys/src/build/gen/$g.py > /dev/null || echo "failed: $a $g"
	done
done
objtype=386 python3 sys/src/build/gen/genkernel.py pc > /dev/null
objtype=arm64 python3 sys/src/build/gen/genkernel.py arm64 > /dev/null
git diff --stat -- '*.json'      # only what front's change explains
```

## Done

1. All builds `ok`, all tests without a failure. A test that was not run is reported as
   not run, a failed one with its output.
2. The merge with its results as an entry in `tree/sys/src/build/host/MEMORY.md` (German),
   committed on `main`.
3. Tell the user. Only with the user's word: `dist/bin/push tree`, `dist/bin/pin`,
   `dist/bin/push dist`.
