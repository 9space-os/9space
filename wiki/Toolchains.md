# Using gcc, Rust, Go, clang, OCaml and Nim

9space's toolchains run on 9space itself (native) and on Linux (cross). This
page shows how to use them and how to rebuild the system with gcc.
[[Building]] describes how they are built.

## Getting them onto 9space

The CD of the profile `full` (`dist/bin/mkcd full`, see [[Building]]) carries all six, as does any profile with `-dev all`:

| Toolchain | On 9space | Built in |
|---|---|---|
| gcc 16, binutils 2.47, GNU make 4.4.1 | `/amd64/gnu` | `toolchain/gcc/out/amd64` |
| Rust (rustc, cargo, rustdoc, rustfmt, clippy, rust-analyzer) | `/amd64/rust` | `toolchain/rust/out/amd64` |
| Go | `/amd64/go` | `toolchain/go/out/amd64` |
| clang 23, lld (C, C++ with libc++) | `/amd64/clang`; for `objtype=386` and `arm64`: `/386/clang`, `/arm64/clang` with their `lib.gcc` and `plan9.ld` | `toolchain/clang/out/amd64` (`out/386`, `out/arm64`: their runtimes) |
| OCaml 5.5 (ocamlopt, ocamlc, ocamlrun, dune, opam) | `/amd64/ocaml` | `toolchain/ocaml/out/amd64` |
| Nim 2.4 (nim, nimsuggest, nimgrep, nimpretty, testament) | `/amd64/nim` | `toolchain/nim/out/amd64` |

On a system installed some other way, copy them over as archives, with paths
from `/` (on 386 or arm64 replace amd64 and the Rust target):

```sh
# on Linux, in ~/Devel/9space
tar -C toolchain/gcc/out/amd64 -czf gnu-amd64.tgz amd64        # gcc has no archive of its own
ls toolchain/rust/out/amd64/*.tgz toolchain/go/out/amd64/*.tgz
tar -C toolchain/clang/out/amd64 --exclude=libc++.modules.json -czf clang-amd64.tgz amd64   # clang has none either
```

```rc
# on 9space, with the archives in the current directory
cd / && tar xzf $home/gnu-amd64.tgz
cd / && tar xzf $home/rust-x86_64-unknown-plan9.tgz && tar xzf $home/rust-tools-x86_64-unknown-plan9.tgz
cd / && tar xzf $home/rust-src-x86_64-unknown-plan9.tgz     # std's sources, for rust-analyzer (amd64)
cd / && tar xzf $home/go-plan9-amd64.tgz
cd / && tar xzf $home/clang-amd64.tgz
```

Rust needs gcc: rustc links with it. clang needs gcc's files too: APE's
libraries in `/$objtype/lib.gcc` (it links them with its own lld). `-dev rust` and
`-dev clang` take gcc along.

## gcc

```rc
bind -b /$objtype/gnu/bin /bin
```

| Kind of program | Command |
|---|---|
| POSIX (over APE) | `gcc -o hello hello.c` (implies `-D_POSIX_SOURCE`, links `-lbsd -lap`) |
| BSD functions, sockets | `gcc -D_BSD_EXTENSION -o prog prog.c` (as with pcc) |
| native Plan 9 C | `gcc -nostdinc -I/$objtype/include -I/sys/include -fplan9-extensions -fno-builtin -c prog.c`, then `gcc -nostdlib -o prog prog.o -L/$objtype/lib.gcc -lc -lgcc` |
| C++ | `g++ -o prog prog.cc` (libstdc++ over APE: exceptions, threads, `<format>`; only the "C" locale) |

Things to know:

- C defaults to gnu17. gcc ignores `#pragma lib`, so name the libraries
  (`-lthread -lbio …` for native code).
- gcc's APE adds C99 and POSIX.1-2008 to 9front's: `<math.h>` with float and
  long double, `<fenv.h>`, `<complex.h>`, C99 printf/scanf, `<wchar.h>` (32-bit
  `wchar_t`, UTF-8), `clock_gettime`, `nanosleep`, `<pthread.h>` (a thread is a
  proc), `poll`, `mmap`, signal masks with pending signals (`sigwait`, `pthread_sigmask`),
  sockets passed between processes (`SCM_RIGHTS`), `openpty`, `strptime`, `nl_langinfo`.
- A program starts as on other POSIX systems: floating point exceptions masked,
  x87 at 64-bit precision.
- APE's stdio is not thread-safe: threads that share a `FILE` must lock it themselves.

- Unix sockets of programs linked before 2026-12-26 and after do not work with each
  other (another protocol between them): link both sides again.

More detail: `toolchain/gcc/README.md`.

### Plan 9 mkfiles with gcc or clang: ccmk

```rc
cd /sys/src/cmd/hoc && gccmk install      # gcc and binutils of /$objtype/gnu
cd /sys/src/libbio && clangmk install     # clang, lld and LLVM's binutils of /$objtype/clang
```

`ccmk` (`ccmk(1)`) runs mk with gcc or clang instead of 6c/6a/6l (8c, 7c);
`CC` chooses (default gcc), `gccmk` and `clangmk` set it. The compiler, its
tools and flags are the build tool's: `ccmk` asks it (`build -flags`) for
those of the installed tree's manifests (`PLAN9`, default `/`), so the
objects come out the same as the tree's own build with that compiler.
Libraries install into `/$objtype/lib.gcc`. It works for programs, libraries
and the kernels (`cd /sys/src/9/pc64 && clangmk 9pc64`, the kernel's flags and
`klib*.a` from its `build.json`), but not for libc as a whole: libc's `9syscall`
writes 6a assembly. The wrappers are in `/sys/lib/ccmk`.

## Rust

```rc
bind -b /$objtype/gnu/bin /bin
bind -b /$objtype/rust/bin /bin
rustc hello.rs && ./hello
cargo new hello && cd hello && cargo run
```

- cargo and go reach crates.io and Go's module proxy over https with the CA roots in
  `/sys/lib/tls/ca.pem`. Every CD has them (webfs(4) checks servers by them too): Mozilla's list as curl
  extracts it (`cacert-DATE.pem` in `distfiles.list`; MPL-2.0, so kept out of the
  tree like firmware). 9front itself ships none.
- Crates with C code build through gcc (APE). Crates that Plan 9 needs
  changes for come from 9space's patches (`toolchain/rust/crates`); in your own
  project, use them through `[patch.crates-io]` like `toolchain/rust/cargo-plan9.toml`.
- The other tools: `rustdoc`, `rustfmt`, `cargo fmt`, `cargo clippy`, and on amd64
  `rust-analyzer` with its proc-macro server and std's sources (in acme: [[Developing]]).

From Linux (cross), with the stage-1 compiler and gcc's cross compiler:

```sh
cd ~/Devel/9space/toolchain/rust
TOP=$PWD; . scripts/9space-paths.sh
PATH=$GCC_DIR/build/amd64/cross/bin:$PATH
rust/build/host/stage1/bin/rustc --edition 2024 --target x86_64-unknown-plan9 -O hello.rs
```

Targets: `x86_64-unknown-plan9`, `i686-unknown-plan9`, `aarch64-unknown-plan9`.
The tree builds its Rust programs this way (`tree/sys/src/build/step/cargo.sh`).

## Go

```rc
bind -b /$objtype/go/bin /bin
go run hello.go
go build -o hello hello.go
```

- `go` finds its tree at `/$objtype/go`; you don't need `$GOROOT`.
- On the live CD `$home` is read-only: set `GOCACHE=/tmp/go-build`.
- The first build compiles std (about two minutes on amd64 under KVM).
- Standard Go only: there is no cgo (`CGO_ENABLED=0`). Programs are pure Go, static
  a.out files, and reach the system through its files and 9P instead of C libraries.

From Linux (cross):

```sh
cd ~/Devel/9space/toolchain/go
export GOCACHE=$PWD/build/gocache
GOOS=plan9 GOARCH=amd64 go/bin/go build -o hello hello.go     # 386, arm64, riscv64 likewise
```

`GOCACHE` names the build cache that `scripts/build.sh` empties. Go tells a release's
compiler by its version only, so after a rebuild of `toolchain/go` your usual cache
(`~/.cache/go-build`) can still hold objects of the old compiler. The linker then stops
with `relocation target ... not defined`; `go clean -cache` empties that cache.

## clang

```rc
bind -b /$cputype/clang/bin /bin
clang -O2 -o hello hello.c                    # APE: POSIX headers and libraries
clang++ -O2 -o hello hello.cc                 # C++ with libc++, libc++abi, libunwind
objtype=arm64 clang++ -O2 -o hello hello.cc   # a program for another machine
```

- clang and gcc share the ABI and the layout (APE's headers and libraries,
  `/$objtype/plan9.ld`, static ELF): objects of both link together.
- Each clang has the backends of all machines and builds for `$objtype`, as mk
  and 6c do; `--target=` (`x86_64-unknown-plan9`, `i686-unknown-plan9`,
  `aarch64-unknown-plan9`) overrides it. The CD carries what `objtype=386` and
  `objtype=arm64` need: `/386/clang` and `/arm64/clang` (their runtimes),
  `/386/lib.gcc` and `/arm64/lib.gcc` (without the GPU stack's archives) and
  their `plan9.ld`.
- It must be at `/$cputype/clang`: its resource directory
  (`lib/clang/23`, compiler-rt and its own headers) is compiled in.
- Native Plan 9 C, as gcc does it (Plan 9 C's unnamed members with
  `-fplan9-extensions`):

```rc
clang -O2 -nostdinc -I/$objtype/include -I/sys/include -fplan9-extensions \
	-ffreestanding -fno-builtin -c prog.c
clang -nostdlib -o prog prog.o -L/$objtype/lib.gcc -lc `{clang --print-libgcc-file-name}
```

- `#pragma varargck` checks print formats as kencc does: `print("%d", l)`
  with a long `l` warns `format mismatch '%d' 'long', arg 2`
  (`-Wplan9-format`, on by default; `-Wno-plan9-format` turns it off). gcc
  ignores the pragma.
- `#pragma lib` is ignored, as with gcc: name the libraries.

From Linux (cross), with the tree as the sysroot `toolchain/clang` makes:

```sh
cd ~/Devel/9space/toolchain/clang
build/host/bin/clang --target=x86_64-unknown-plan9 --sysroot=build/amd64/sysroot -O2 -o hello hello.c
```

`toolchain/clang/README.md` has the details: the port, the build stages and
its tests.

## OCaml (cross, native, and on the CD)

OCaml 5.5 (`toolchain/ocaml`) is a cross compiler on Linux for 9space, and
ocamlopt and ocamlc run on 9space itself (`scripts/build.sh native`). It
is there for amd64, arm64 and riscv64; there is no 386 port (OCaml 5 has no native
code for 32-bit processors). `scripts/install.sh` makes
the tree that goes to `/$objtype/ocaml` (`out/$objtype/$objtype/ocaml`:
bin/ocamlopt, ocamlc, ocamlrun, dune, the tools dune requires next to ocamlc
(ocaml, ocamldep, ocamlmklib, ocamlobjinfo, ocamllex, ocamlyacc), lib/ocaml),
`build-toolchains -only ocaml` builds it, and `mkcd -dev ocaml` or `-dev all`
puts it on the CD, `mkupdate -dev ocaml` into an update archive. Its programs are static ELF
over APE, linked by toolchain/gcc's cross gcc:

```sh
cd ~/Devel/9space/toolchain/ocaml
./fetch.sh && scripts/build.sh host && objtype=amd64 scripts/build.sh cross   # once
PATH=$PWD/../gcc/build/amd64/cross/bin:$PATH
build/amd64/cross/bin/ocamlopt -o hello hello.ml                              # native code
build/amd64/cross/bin/ocamlopt -I +unix unix.cmxa -o prog prog.ml
build/amd64/cross/bin/ocamlc -output-complete-exe -I +unix unix.cma -o prog.byte prog.ml
```

ocamlopt and ocamlc on 9space (native): `objtype=amd64 scripts/build.sh native`
builds `build/amd64/native/bin/ocamlopt` and `ocamlc`, 9space programs; with
toolchain/gcc's native gcc on the PATH (`bind -b /amd64/gnu/bin /bin`) they
compile, link and run on 9front — the standard-library path is baked in
(`standard_library_default=/$objtype/ocaml/lib/ocaml`), so no `-I` is needed.
Bind before `/bin` (`-b`): OCaml makes its libraries with `ar`, and 9front's own writes
archives GNU ld cannot use.
`objtype=amd64 tests/bake.sh` runs that in a guest against the install tree;
`tests/native.sh` runs the build tree with `-nostdlib -I`.

dune 3.25.0 runs on 9space too (`objtype=amd64 scripts/build.sh dune`): its
bootstrap (`boot/bootstrap.ml`) runs under the host toplevel and compiles all
of dune with the cross compiler; dune drives the tools as external programs
from PATH, so a wrapper dir supplies them — the host's generators and toplevel,
the cross compilers for the target's programs, gcc's cross gcc for dune's C
stubs and asm. The result is `build/amd64/dune/bin/dune`, and
`scripts/install.sh` puts it in the install tree next to the tools dune
requires next to ocamlc (ocaml, the bytecode REPL, ocamldep, ocamlmklib,
ocamlobjinfo, all built by `build.sh native`). Verified in a guest:
`dune build` on a hello project, then its executable runs. dune's plan9 port
lives on the branch `plan9` of its source repository, exported as the
patches in `toolchain/ocaml/patches/dune/` (platform detection, process
completion without `sigwait`, which APE did not have when it was ported). Its `(system ...)`
actions run in APE's POSIX shell, `/bin/ape/sh`.

The REPL (`ocaml`) has the C stubs of unix and str: `ocaml -I +unix unix.cma
script.ml` and `#load "str.cma"` work. 9space has no dynamic loading, so a
library with other stubs (threads) is refused: "The external function
caml_thread_self is not available".

ocamllex and ocamlyacc run on 9space too: ocamllex is built by
`build.sh native` (lex's modules, linked against the standard library),
ocamlyacc is the cross stage's C program, a 9space ELF. dune finds them on
PATH, so it builds `.mll` and `.mly` files. `objtype=amd64 tests/gens.sh`
verifies both in a guest: ocamllex turns a `.mll` into a lexer, ocamlyacc a
`.mly` into a parser, and the chain compiles, links and runs.

opam 2.6.1 is cross-compiled with dune (`objtype=amd64 scripts/build.sh opam`);
`scripts/install.sh` puts it next to dune. It
fetches with hget(1), so webfs(4) must run:

```sh
bind -b /$objtype/gnu/bin /bin
bind -b /$objtype/ocaml/bin /bin
PATH=/bin HOME=$home opam init --bare
```

Repositories over HTTP and local directories work; git ones need git's own commands,
which 9space does not have as opam wants them. Two opams at once are fine: the second
waits for the first one's lock.
`objtype=amd64 tests/opam.sh` tests it from init to an installed package.

Packages whose release needs 9space's patches (dune and its libraries, lwt, ppx_deriving)
come from a repository of ours, the overlay. It is installed with opam as
`/$objtype/ocaml/opam-repo`, and `opam init` puts it before opam.ocaml.org's, so nothing
has to be set up. With the installed compiler as the switch's:

```sh
PATH=/bin
HOME=$home
opam switch create main ocaml-system
opam install ocamlfind lwt
```

An `~/.opam` from before (`opam repo list` shows no `9space`) gets it by

```sh
opam repo add 9space /$objtype/ocaml/opam-repo --all-switches --set-default --rank 1
```

After an update of the system `opam update` reads the new overlay. On the build machine
`toolchain/ocaml/scripts/opam-overlay.sh DIR` makes it (`scripts/install.sh` calls it), with
an index for serving DIR over HTTP too; a package gets into it by a directory
`patches/packages/NAME.VERSION/` with its opam file and the patches.

opam runs the packages' commands in APE's name space (`ape.rc` in `~/.opam/opam-init/hooks`,
as ape/psh makes it), so that they find `/bin/sh` and POSIX's sed. `make` is GNU make
from `/$objtype/gnu/bin`, bound above with gcc; many packages need it (cmdliner). A package
does not build when it needs native dynamic loading or a shared library. dune is the first dependency of most and
takes a quarter of an hour. `objtype=amd64 tests/opam-real.sh` repeats all this in a guest.

Bytecode without C libraries runs with the target's `ocamlrun`
(`build/amd64/cross/bin/ocamlrun`, a 9space program); with them (unix, str,
threads) `-output-complete-exe` puts the runtime and their stubs into one program,
since 9space has no shared libraries. Domains, effects, threads and signals
(`Unix.sigwait` too) work. `objtype=amd64
tests/run.sh` runs the test programs in a guest.

## Nim

Nim 2.4.4 (`toolchain/nim`) compiles to C or C++ and has gcc make the program: an APE
program, static, for amd64, 386, arm64 and riscv64. On 9space:

```rc
bind -b /$objtype/gnu/bin /bin
bind -b /$objtype/nim/bin /bin
echo 'echo "hello"' > hello.nim
nim c -r hello.nim                  # -d:release for an optimized program; nim cpp: through C++
```

The C files and objects lie in `$home/.cache/nim`: the first compilation takes
longest, later ones only make what has changed. nim finds its library beside its
`bin/`, or as `/$objtype/nim`. The target is the OS `plan9` (`when defined(plan9)`), a
POSIX one as Nim sees it: `defined(posix)` holds too.

From Linux, with the host's nim that `build-toolchains` makes and gcc's cross compiler:

```sh
cd ~/Devel/9space/toolchain/nim
export PATH=$PWD/../gcc/build/amd64/cross/bin:$PATH
build/host/inst/bin/nim c --os:plan9 --cpu:amd64 -o:hello hello.nim    # --cpu: amd64, i386, arm64, riscv64
```

Threads, processes, files, sockets, `selectors` and `asyncdispatch` work
(`tests/run.sh`). What does not:

- modules that load a shared library, which 9space does not have: `-d:ssl` (OpenSSL), the
  `db_*` packages. They compile, and the program stops at its start ("could not load").
  For https read webfs(4)'s files (`/mnt/web`). `re` and `nre` work: PCRE is linked in.

`nimble` gets packages. It needs a running webfs, and gcc bound as above for packages with
programs:

```rc
nimble refresh
nimble install c2nim
bind -a $home/.nimble/bin /bin      # the packages' programs
```

In a directory with a `.nimble` file `nimble build`, `nimble run` and `nimble test` work as
elsewhere. Its git is 9front's, by `git/compat` (git(1)): a clone always has the whole
history, and there are no submodules.

`objtype=amd64 tests/run.sh` runs the test programs in a guest, cross-compiled;
`tests/native.sh` the installed nim, compiling there; `tests/nimble.sh` nimble with real packages,
over the network.

## Rebuilding the system with gcc

### The whole tree, in a guest, from Linux

```sh
cd ~/Devel/9space/tree
sys/src/build/host/guest/build-self.sh               # amd64; objtype=386 for 386
```

The script:

1. boots the built system in QEMU with the native gcc (`/$objtype/gnu`);
2. gives the guest a copy of the tree's sources (`git ls-files`) on an ext4
   disk;
3. runs the tree's own build tool there (`build.exe`, built for Plan 9) with
   gcc, exactly as `CC=gcc ARCH=$objtype build.exe` on Linux does;
4. copies the result back to `~/Devel/9space/cache/cli/self.$objtype` and compares
   every object with the Linux build.

It needs the tree built for that architecture and `toolchain/gcc/out/$objtype`
(see [[Building]]), plus the "Guests" part of [[Host-requirements]]. It takes
hours. `KEEP=1` continues in the last copy after a fix; arguments name single
manifests, e.g. `sys/src/ape/cmd/cmds.json`.

Last run: 2026-10-22, on the state of the branch `gcc`. amd64 and 386 built
completely in the guest, every object byte-identical to the Linux build, and
the kernel built there boots. The steps `main` has added since (Mesa through
the cross compiler, the Rust programs, the LinuxKPI) have not been run in the
guest yet.

### The whole tree, by hand on 9space

This is what `build-self.sh` types in the guest (`tree/sys/src/build/host/guest/boot/mkself.rc`).
You need:

- the tree's sources at some path, here `/n/src9`;
- `build.exe` for Plan 9 in it. Build it on Linux:

  ```sh
  cd tree/sys/src/cmd/build && GOOS=plan9 GOARCH=amd64 GO111MODULE=off go build -o build.exe .
  ```

  On 9space, Go can build it too:

  ```rc
  cd sys/src/cmd/build; GO111MODULE=off go build -o build.exe .
  ```

  This was tried on an installed 9space (2026-11-25). The result works, but it
  is not byte-identical to the Linux build.

Then:

```rc
cd /n/src9
bind /n/src9/sys/include /sys/include
bind /n/src9/$objtype/include /$objtype/include
bind /n/src9/sys/src /sys/src	# APE's zlib.h, bzlib.h include from there
@{
	rfork E
	path=(/$objtype/gnu/bin /bin .)
	PLAN9=/n/src9
	ARCH=$objtype
	objtype=$objtype
	cputype=$cputype
	CC=gcc
	NPROC=`{wc -l </dev/sysstat}
	CPUS=$NPROC
	user=$user
	home=/tmp
	sys/src/cmd/build/build.exe
}
```

`rfork E` gives the build an empty environment. The build tool hands its
environment on to its commands as Go sees it, and rc can't read its own
functions back from that, so the block sets every variable the build needs
again.

The binaries and the kernel land in `/n/src9/$objtype`, as on Linux. To build
only some manifests, name them: `sys/src/cmd/build/build.exe sys/src/cmd/cmds.json`.

### The same with clang

`build-self.sh` takes the toolset from `CC`, as the build tool does (the
build tool and its manifests; for 9front's mkfiles with clang see `clangmk`
above):

```sh
cd ~/Devel/9space/tree-clang          # a tree built with CC=x86_64-unknown-plan9-clang
objtype=amd64 CC=clang sys/src/build/host/guest/build-self.sh
```

The guest then gets toolchain/clang's native clang, lld and LLVM's
binutils (`toolchain/clang/out/$objtype`, `/$objtype/clang`: `objtype=amd64
./build.sh native` there), and the build tool runs with `CC=clang`. The
build steps for 9space (`sys/src/build/step/rc/*.rc`) take their compiler
and tools from the toolset the build tool names (`TOOLSET`, `lib.rc`): gcc's
of `/$objtype/gnu` or clang's of `/$objtype/clang`. By hand, as above, with
`path=(/$objtype/clang/bin /bin .)` and `CC=clang`.

Rust programs link with gcc's g++ by default (the Rust target's linker); with
clang the build's `cargo.rc` names clang++. For your own crates, see
`/$objtype/rust/README` (`cargo run --config 'target.<triple>.linker="clang++"'`).
The tree's crates build from `/sys/src` on an installed system, ui with its
GPU feature too (against `/$objtype/lib.gcc/ape/libvulkan.a`):

```rc
cd /; PLAN9=/ CARGO_BUILD_JOBS=2 rc /sys/src/build/step/rc/cargo.rc sys/src/cmd/ui ui
```

It needs memory: the release profile (opt-level 3, LTO, full debug
information) takes a single rustc past 2.3 GB on the large crates (ash), so a
machine with 4 GB kills it (`Insufficient physical memory`); with 12 GB and two
jobs ui took 6.4 minutes in QEMU (2026-12-17).

Last run: 2026-11-27, amd64, on `main`: the whole tree (857 files) built in the
guest by the native clang; 9769 objects byte-identical to the Linux build, 100
different by yacc's and lex's output, absolute build paths, a date in cwfs and
the bootfs's length in the kernel.
