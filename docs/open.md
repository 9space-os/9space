# Open tasks

All parts' open tasks in one list, collected on 2026-11-19 from
`tree/sys/src/build/host/MEMORY.md`, the toolchains' `NOTES.md`, these docs, the plans in the
attic and the BUGS sections of 9space's own man pages, each checked against
git history. "Maybe done" marks an item a later commit may have closed.
Update this list when an item is closed or found; the sources keep the
details (`MEMORY.md` line numbers as of this date, "L").

## Waiting for the user

- The stage 1 review fixes on real hardware (tree main 71c938b23 and the
  waserror fixes, gcc d9f1d850f/4c47fd8c9): green in QEMU (gpu 204/204
  with gcc and clang), but i915 and amdgpu run there only on virtio. The
  X1 (i915: context reuse, cancel_work_sync, hrtimer_cancel, late
  wakeups) after an update; the RX 7600 by VFIO (amdgpu: the growing
  request pool, sudo vfio-gpu.sh bind by the user; the host loses its
  screen meanwhile). Postponed by the user on 2026-11-27 ("geht heute
  nicht"); pushed since (GitHub main 0e470dffe has them). The X1 part done 2026-11-27 evening
  (main 8b2c2b55e, after two reboots): 300 i915 contexts opened and
  closed in a row (none failed, numbers stay at the first free one,
  the count as before), vkcube under wsys 5+10 times started, drawing,
  killed (no hang, none left, no i915 error state, aux/i915 +800 KB per
  10 runs, not growing). killdrv done too, the user there: aux/i915
  killed while vkcube drew under wsys and two walkers were in its tree:
  no proc of it left, its 78 #g segments gone, the memory back, no
  "did not stop"/fault/panic in kmesg; restarted (gpustart i915): the
  device served, vkcube drew again, no error state; the desktop there,
  mouse and keyboard working. Found on the way: the killed vkcube hung
  in its atexit functions (APE ran them for a kill note, Mesa's waited
  for the dead driver): fixed (gcc 51491d2a9, signal.c: none for
  SIGKILL's notes); to upstream, not yet in patch-upstream. Left: the RX
  7600 by VFIO (the request pool); natively the RX 7600 ran 71c938b23 on
  the B550 (CD of main 8b2c2b55e, 2026-11-27: wsys -g and vkcube,
  hardware.md). The stage 1 medium fixes (tree 932289ae7, 49e4edbc2: the
  concurrent ctxfree) are tested only on virtio: the X1 ran 8b2c2b55e,
  before them (L2077).
- The 0.1-preview tag: whether, where, its name (`roadmap.md`, wiki Releasing).
- The update server: its place and key; where files over 100 MB go (the
  `full` profile's rustc, rustdoc, clippy-driver are 147-161 MB; GitHub
  refuses them).
- The X1 under wsys -g with the user there: wsys falls back to the
  processor while aux/i915 is gone and composes on the GPU again once it
  is back (tree cf74a918b; the drivers in shr(3) since 0b322aebc; tested
  in QEMU with venus, tests/gpu wsysback.rc). The kill itself (killdrv,
  fb4a91e54) passed on the X1 on 2026-11-27 (above).
- The X1's install: done by the user on a second SSD (2026-11-27); its
  first SSD stays untouched. Now open on it: `pull` on real hardware (once
  the update server exists) and the soak run on the installed system;
  suspend stays shelved.
- Sending fixes upstream:
  - 9front: the patches in tree `patch-upstream/` (base `cb9e5e7e9`, up
    to 0075) are published (the user, 2026-11-27); left: what 9front
    takes, into `archive/`. Not made into a patch: APE's dup/`F_DUPFD` taking the
    number from `_fdinfo` (L1272): it goes wrong only in a program that
    mixes native descriptors with APE's (Rust's std with Mesa), which
    9front has none of.
  - OpenBSD: the drm_linux.c idr/xarray fix (`patches.md`) and older
    findings (fence-wait overflow, `min_array`, `dma_fence_chain_walk`;
    L1107, L1124). **Ready to send** (2026-11-30, checked against OpenBSD
    HEAD 610cfc2f8d1d, drm_linux.c 1.150): cache/upstream/openbsd/SUBMIT.md,
    four mails to tech@ (Cc jsg@): the idr/xa walk (userland-tested
    against OpenBSD's tree.h: 40000 entries 14 s -> 0.5 ms), the fence-wait
    timeout's negative return, reserved NULL entries that end xa_for_each
    (i915's context_xa: contexts after a reserved slot never closed; found
    on the way), min_array (cleanup, optional). Not built on OpenBSD:
    build and test there before sending. dma_fence_chain_walk: no small
    fix (needs get-unless-zero and delayed freeing), noted only.
  - Mesa: the zink vertex-buffer fix, its merge request text written
    (`cache/mesa/upstream`, L1688). **Ready to send** (2026-11-30, both
    zink fixes, checked against Mesa main 5b06a721dd18, libzink builds):
    cache/upstream/mesa/*/SUBMIT.md, branches in cache/upstream/src/mesa.
    The vertex-buffer one only in part (main marks the vertex buffers dirty
    on rebind now; the descriptor-refs loop still follows a mask optimal
    keys do not update). Mesa's rules: commit messages, comments and MR
    texts in the contributor's own words (no AI-written text), an
    `Assisted-by: LLM` trailer: the user rewrites them before pushing.
  - wgpu: wgpu-core's Surface::present/discard return on an invalid
    (lost) device before they take the acquired texture, so the
    swapchain can never be destroyed (a panic in wgpu-hal); trunk has
    the same order (2026-11-20). toolchain/rust ad26ee2's patch.
    **Fixed upstream** (checked 2026-11-30, trunk 96984cb36): wgpu #10230
    ("Unreleased" in CHANGELOG; wgpu-hal skips a semaphore a live surface
    texture holds, wgpu-core's take_presentation destroys the acquired
    texture on unconfigure, reconfigure and drop). Nothing to send; our
    patch stays until 9space's wgpu-core/hal version has #10230.
  - Mesa: zink's read of deferred scissored clears (tree patch 0047:
    `zink_fb_clears_apply_region` applied them only when the read lay
    inside a scissor; main unchanged on 2026-11-19), its merge request
    text in `cache/mesa/upstream/zink-read-applies-clears.md`. Ready to
    send, see the vertex-buffer item above.
  - Linux: amdgpu does not bound the firmware's `number_of_points` (L1453).
    **Fixed upstream** (checked 2026-11-30): mainline 7ba7655701c5
    ("drm/amdgpu: Clamp the ATIF backlight curve to its 99 points",
    2026-11-04), stable 7.3.5 (e36430fda69a). Nothing to send; our vendor
    copy (7.3.1) gets it with the next Linux update to 7.3.5 or later.
- draw(3) on the GPU (glyphs and fills), deferred (L1369).
- The tree's tag `gcc-before-rebase-2026-10-31` looks like a backup ref,
  which the rules forbid: delete it only with the user's word.
- Later, by the user's choice: FreeType on upstream's Plan 9 build (L1712).

## The X1 as a daily driver

Plan: attic `dist-docs/plans/x1-daily.md`.

- The 8-hour soak run (`tests/hw/soak.rc`, 1.0 criterion 1), first run
  2026-11-19 with the final kernel: stopped after ~5 rounds when memory ran
  out (logs: `cache/cli/pxe/soak-2026-11-19/`). Its causes are fixed: the
  `ui -s` servers of killed clients (`ui -c`, tree 72de338ff), the sticky
  `#g` segments of a killed aux/i915 (ORCLOSE and gpu(3) onexit,
  fb4a91e54), the pager's choice of the driver (proc(3) nokill,
  8de91a2c3), the page pool giving chunks back (33d5e2fdd); soak.rc fails
  when procs, pages or the driver's files grow after round 2. Left: the
  rerun.
- Soaks, 2026-11-19: "busy while idle" for the whole 10 s window, once
  each: aux/acpi (X1, 18:44), aux/amdgpu (ThinkBook, 21:08), #l1wifi
  (ThinkBook, 21:11, the first test kernel of the reorder fix: all its CPU
  since boot in that window). Causes open; soak.rc now records the procs'
  state and kregs when it fires (tree, soak.rc). aux/acpi's (2026-11-21, the
  X1: ~3% of a processor at idle, all system time): ec.c's ecwait polled
  with delay(1); fixed in tree 9299f3880 (300 polls of microdelay(1) first,
  as OpenBSD's acpiec_wait): on the X1 its system time per 10 s 280-360 →
  0 ms, a battery read 60 → <10 ms, brightness and lid fine (L1968). Left:
  its export to patch-upstream (0066 is now another patch), with
  sdiahci's class-code match (656607f9b, L1971). Separate: ec.c holds the
  spinlock ec.Lock across waits of up to 1 s.
- Volume and mute keys: wsys has kbdtap and riostart starts
  reform/shortcuts under it (tree e2f6a78ef, tests/ui); untested on the X1's
  HDA keys.
- HDMI/DP audio: "no audio codecs found" (the i915 audio power domain);
  the cause of HDA's `waitup timeout` is open (L1756).
- UEFI: `bootx64.efi` resets the X1 at once; the test with 9front's own
  (`stick-9front-efi.img`) is pending (L1726). The B550 boots 9space's
  from a stick (2026-11-27, hardware.md).
- The second monitor black (pointer visible) after a replug or a login,
  seen once by the user, not reproduced; needs the user with the monitor.
  The same visit: tree 3f185ebb6 (windows moving to the remaining monitor
  and back, maximize and full screen per monitor, the scale per monitor,
  framebuffers that grow) is untested on the X1 with the current wsys.
- Small: sysname is the IPv6 link-local address; etheriwl's loud
  "file does not exist" at the first attach (L1726). Bluetooth (8087:0a2a).

## Graphics

- RX 7600 (B550, native, 2026-11-27): after `gpustart amdgpu` and before the first
  client the status says load 96-100 %, gfx up to 2944 MHz, hotspot 46 → 76 °C in
  3 min (the fan ran up audibly, then down); with wsys -g: 6 %, 902 MHz, 54 °C. Power
  management starts only with the first client; until fixed, do not leave the card
  alone with no client (hardware.md). Not seen over VFIO (2026-12-17, this
  host, tree main 295d65ecd, the host's firmware, aux/amdgpu started as
  gpustart does): 10 and 25 s without a client gfx 0 MHz, load 0 %, 15.6 W
  (read before a223c0d84: really ~4 W),
  hotspot 40 C, status's `pm` line GFXOFF on, profile idle, all ring fences
  signaled; a client raised the profile, its idle work dropped it again
  (log `dist/logs/vfio-rx7600-pm.log`). So not the idle work's fences. Left
  between the two: the native start from the CD (UEFI GOP had the screen,
  the CD's firmware from firmware.list, tree 8b2c2b55e of 2026-11-27):
  native try with the `pm` line, below.
  Natively again on 2026-12-17 (stick of main 295d65ecd, picture from aux/amdgpu
  on HDMI-A-1, read over MCP from the X1): gpustart's status at the start says
  187 W, gfx 2334 MHz, load 100 %, `pm gfxoff off req 0, profile active, mask 0xb;
  pending: init gfxoff idle`, no fence on any ring yet. With wsys and stats
  drawing (one gfx fence a second) the card alternates between GFXOFF (0 MHz,
  ~4 W) and 2500-2830 MHz at load 100 % (`profile active, mask 0x3`). With
  stats, wbar and shortcuts killed (wsys idle, 2-4 gfx fences a minute): `pm
  gfxoff on req 0, profile idle, mask 0x1, nothing pending`, i.e. everything the
  driver controls says idle, yet gfx 2930-2945 MHz, load 100 %, fan ~1200 rpm,
  hotspot 52 → 71 °C in 90 s; with stats started again it went back to 56 °C.
  GFXOFF never engages unless a submission comes in. Yet the engine is idle by
  its registers in that state (`info mmr`, GC base 0x1260): GRBM_STATUS 0x302c
  (GUI_ACTIVE 0), CP_STAT 0, `waves` 0 waves, the same values as with stats
  running. So it is not work on the GPU but power management (SMU/RLC): the
  SMU reports load 100 % and holds the top clock for an idle engine. Over VFIO
  (same tree) it does not happen. The power was status's mistake (milliwatts
  read as 8.8 fixed point, 3.9 times too much; tree a223c0d84): `info sensor 5`
  says 99 W at 2945 MHz. A timeline at 2 s (wsys alone, a commit and one gfx
  fence every few seconds): after each gfx job the engine either enters GFXOFF
  (0 MHz) or stays on at 2945 MHz, load 100 %, with `gfxoff on req 0` (the SMU
  was told to allow it), until the next job, after which it goes off; once
  18 s on with nothing submitted. Forcing a stable pstate (`pstate CTX 2`,
  MIN_SCLK) holds 305 MHz but still load 100 %; back to `pstate CTX 0` the
  engine stays on at the top clock. So the RLC/SMU do not see the idle engine
  as idle, now and then, after a job. Not the clock gating: with aux/amdgpu's
  new ctl `cg` (tree 7d18d5fd5) in the hot state CGCG and CGLS are on, as
  soc21 sets them for GC 11.0.2, the RLC is not in safe mode. With the
  driver restarted and only the console drawing (a gfx fence a second) the
  engine was off most of the time, with bursts of 6 s at 2830 MHz, 95 W.
  Turning the only output off (`mode off`) is refused, so the display could
  not be ruled out. Linux 7.3.8 on the same card, firmware and monitor
  (the host, sddm's login screen, 40 s at 2 s): pp_dpm_sclk 0 MHz throughout,
  2 W, hotspot 49-50 C, no burst. So the bursts and the long stretches are
  ours. With a job a second (headless EGL, radeonsi: a 1920x1080 clear and
  glFinish, 40 jobs, read every 0.5 s): a sawtooth per job, up to 1700-2460
  MHz and ~21 W for one sample, within 0.5-1 s down to 400-800 MHz / 6-7 W,
  after ~1 s 70-450 MHz / 2 W; mean 7.8 W, never seconds at a high clock
  (never 0 MHz either: at a job a second Linux does not reach GFXOFF). So
  the 6-18 s at 2900 MHz / ~100 W after a job are ours: Linux comes down
  within about a second.
  **Corrected 2026-12-18 (Linux with root, a quiet screen):** the stuck clock is
  the PMFW's, Linux has it too. Text VT 3 (fbcon static, no GPU jobs, monitor lit), 12 s
  quiet, then 12 jobs (clear + glFinish) every 5 s, read every 0.26 s with
  amdgpu_pm_info: already in the quiet 12 s 2850-2971 MHz at load 100 %; then
  strictly alternating, after every second job GFXOFF (0 MHz, 2-3 W) until the
  next job, after the others ~2960 MHz at load 100 % for the whole 5 s, ended by
  the next job (18-19 samples of 19 each way): the native pattern. The earlier
  comparisons were not equal (sddm's greeter submits about once a second, so
  the profile never dropped). What differs is the power in that state: Linux
  26 W (mean of 139 samples), we ~95-114 W. Linux 7.3.8 enables MGCG, FGCG and
  PERF_CLK for GC 11.0.2 (soc21.c, 6146cf4e496, upstream 491aa2b083e1); our
  vendor/ was 7.3.7, where the gating stays off (ctl `cg`: "cgcg cgls"). Linux
  7.3.9 imported 2026-12-18 (tree, see MEMORY.md); next: a native boot to see
  `cg` with MGCG/FGCG and the power in the stuck state. Data and the script:
  cache/drafts/rx7600 (linux-root-test.sh, linux-root-trace.txt).
  **By VFIO with 7.3.9 (tree 2f42a6a4f, 2026-12-18; logs vfio-rx7600-cg*.log):**
  `cg supported 0x3fd00000d`, now with MGCG, FGCG and PERF_CLK; the SMU's
  features as Linux's (high 0x0001a3bd low 0x71ffffff). The stuck state came
  once, 10 s after the start before any job: 2985 MHz, load 100 %, profile
  idle, mask 0x1, **25 W** (Linux 26 W; natively with 7.3.7 ~95-114 W). The
  12 jobs after (amdctxtest, every 5 s) each went to GFXOFF (0 MHz, 2 W)
  within ~0.5 s. `cg now` was not read (the clock was off by then). Left: a
  native boot to see the same 25 W there.
- RX 7600 on the B550 natively (2026-11-27, again 2026-12-17, hardware.md): the
  warnings "Failed to setup vendor infoframe on connector HDMI-A-1: -22" and an
  optc32_disable_crtc REG_WAIT timeout (at the init and at the takeover; 12-17
  also "*ERROR* KMS: Failed to initialize writeback connector"); the screen is
  black for a moment at the takeover. The infoframe warning is harmless (the
  monitor's HDMI VSDB lacks HDMI_Video_present, so the sink takes no vendor
  infoframe); Linux 7.3.8 no longer warns (1ff7f07d75, upstream 2b784f5e7869),
  in the tree since the 7.3.9 import (2026-12-18). The writeback connector's
  error comes by design, by VFIO too: Linux's drm_writeback.c is GPL, ours
  (replace/) offers no writeback connector (-ENODEV) and amdgpu_dm logs that
  and goes on without one (2026-12-18). The REG_WAIT timeout: not looked at.
- Linux DRM 7.3.11 (imported 2026-12-25): on the RX 7600 by VFIO all 19 suites
  passed (2026-12-25, tree 4f3cef770, logs `dist/logs/rx7600-7311`): the amd*.rc
  suites, 120 amdctxtest and 30 radvtest runs side by side (the VM's chained TLB
  fences), a forced performance level kept over a mode1 reset. Left: natively on
  the B550, and i915 on the X1 (its shmem pages are counted per folio).
- amdgpu, seen by those runs, the same with 7.3.9 (not from the import):
  - ctl `waves` (diagnosis) on an idle card: 2-3 "IH ring buffer overflow" in the
    log, up to 235 KB of the ring unread; none when it follows a job at once.
    Perhaps the registers read while GFXOFF has the engine off (`cg` checks for
    that, `waves` does not); not verified.
  - four processors, contexts and RADV in parallel: the longest run of the
    interrupt handler is ~101 ms (else 1-5 ms); no fence fallback, no
    overflow. Cause not looked at.
- The B550 stick (`9space-full-b550`) has no `/tests/amdctxtest`.

- Write-combining for system RAM pages (2026-11-26, the user: later, on the
  list). There is WC on BARs (PAT entry 7, PTEWC, SG_WC; devgpu's gpuNbarMw,
  the KPI's ioremap_wc/io_mapping_wc/vmap_pfn), but not on the KPI's own page
  pool: set_pages_wc only sets PG_PMAP_WC, which nothing reads, set_memory_wc
  is a no-op, vmap maps cached. Needed only for amdgpu's USWC (a performance
  gain; without CONFIG_X86_PAT amdgpu leaves it off and snoops, correctly; the
  #warning at amdgpu_object.c:600 is accurate) and for Intel GPUs without LLC
  (the X1's Broadwell has LLC). A page must not be mapped cached and WC at
  once on x86, so it takes per-page memory types in a segment in the kernel
  (with a TLB shootdown), an interface in devgpu, then the KPI (set_pages_wc,
  vmap), and only then CONFIG_X86_PAT. Setting CONFIG_X86_PAT alone would be
  incoherent.
- The LinuxKPI page pool (aux/i915, aux/amdgpu) gives memory back since
  tree 33d5e2fdd (i915-pool.md: (c) 231668ae3 the status line, (a)
  2aaa5c5e0 wholly free chunks, (b) 33d5e2fdd under memory pressure, with
  /dev/swap's free line). On the X1 (2026-11-20): under a hog the reserve
  chunk went back, nobody killed, the driver lived; the cost of the
  lookups' count is none measurable (vkcube within 0.1 %, drawspeed equal
  over 10 runs a side). "memory short" counts episodes and seconds since
  cd5115f52. The GPU drivers are noswap since c0a610b20 (gpu(4)), nokill
  since 8de91a2c3 (proc(3) nokill, FreeBSD's protect(1); aux/nokill.c): on
  the X1's hog soak (2026-11-20, attic hw/x1-hogsoak-20261120) aux/i915
  lived and the pool gave 8 chunks back, but the pager killed wsys, vkcube
  and wbar first (each bigger than a hog child): wsys protected since tree
  220dda698 (noswap, tests/gpu wsysnoswap), nokill since 518c3fa67.
  Open: the soak again with it and a slower hog (the pool giving back
  over seconds), and a client freeing hundreds of MB. An option for the
  user, not planned: a kill priority per process (Linux's oom_score_adj:
  clients before the compositor) instead of the on/off of noswap.
- The LinuxKPI's `DECLARE_DELAYED_WORK` (workqueue.h) is Linux's form and
  does not compile here (`struct work_struct` has no `entry`); unused so
  far, `INIT_DELAYED_WORK` at run time instead.
- The GPU restart path under host I/O load (tests/gpu wsysback, QEMU with
  venus, 2026-11-20): reproduced with an artificial load on the host's disk
  (attic hw/wsysback-20261120/iorepro: a 4 GB-file writer with fsync and a
  small-file storm): 2 FAIL and 1 hang in 16 runs, against 0 in 24 without
  load. (1) A vktri started fresh after the driver's restart gets
  VK_ERROR_DEVICE_LOST on its first submit: venus says "the renderer is
  lost (ring fatal error on submit)" (MESA_LOG_LEVEL=debug): its new ring
  already carries VK_RING_STATUS_FATAL_BIT_MESA, which only the host's
  renderer (virglrenderer) sets; its context never submitted ("fence 0/0"),
  the new driver fine, kmesg clean. The host's journal (not
  VIRGL_LOG_FILE) says why, 15 times on 2026-11-20: `vkr_ring_thread:
  cmd_size(N) > ring->buffer.size(131072)`, N 1.5 to 4.2 M: the new ring's
  control memory holds an old ring's tail counter, memory aliased between
  an old and a new ring across the driver's restart: the guest's shmem
  cache, or QEMU's deferred blob unmap at a hostmem offset the new driver
  hands out again. Cause found (code, 2026-11-20): venus's shmem, the
  ring's control memory too, is a host blob, and vn_renderer_plan9 maps
  it by attaching the kernel physseg of the whole hostmem BAR
  (gpu0bar4[cw], devgpu.c) for the process's life; no #g segment, so
  nothing revokes it when the driver dies: the across vktri writes its
  old ring's tail at the offset the new driver gives a new ring. The same
  is an isolation gap without any restart: every venus client sees every
  other client's host blobs, and its own freed ones. Fix (ui session):
  per mapped host blob a #g alias segment of the BAR in virtiogpu
  (ORCLOSE, lost), attached per bo; unmap removes it. Not the context ids
  (destroyold, reverted), not "owner going" (0c6a48036) nor segment.c's
  idle image order (attic hw/wsysback-20261120/destroyold/,
  journal-ringfatal.txt). Fixed (tree 9883f4414, 2026-11-21): each mapped
  blob in a #g segment of its own (`map r seg va size info`; Mesa's venus
  renderer, wsys' import and gpuctxtest with the faults past the blob and
  after unmap); iorepro 16 under the host load: all ok, 0 `cmd_size` lines
  (15 before). (2) A hang of 300 s:
  the killed virtiogpu in "Queueing", the new one in "Stat", vktri in
  "Open", the closeprocs in "Queueing"; its kernel stacks are not read yet
  (rc's dd cannot seek to a kernel address; acid -k, else a pread helper).
  Maybe killdrv's devshr deadlock (fixed 2026-11-21, patch-upstream 0064):
  read its stacks if it comes again.
- aux/amdgpu killed on the ThinkBook (amdlost, 2026-11-20, attic
  hw/thinkbook-amdlost-20261120): (A) fixed (tree 969846bfc, 2026-11-20):
  the LinuxKPI made its views ORCLOSE only after p9_onexit, which aux/amdgpu
  never calls, and a dead pager queue revoked nothing; now the views are
  always ORCLOSE (aux/gpu/gpuseg.c, the one place for the drivers' #g
  segments) and a dead queue revokes its pager segments. tests/gpu
  segrevoke "pager dead" failed before (the client killed at an unmapped
  page, its write in the bar), passes after; on AMD hardware still to be
  run (the RX 7600 by VFIO). (B) the restarted driver
  fails its probe: "psp reg (0x16080) wait timed out ... PSP create ring
  failed ... hw_init of IP block <psp> failed -22", then a MODE2 reset: the
  killed driver leaves the PSP where no firmware loads; Linux resets the
  ASIC before probing one already initialised (to look at in OpenBSD's
  amdgpu first). Testable only on the RX 7600 by VFIO now (the ThinkBook
  is no longer a test machine, 2026-11-20). B is also why aux/amdgpu arms
  no reset at exit (no p9_onexit): it needs an onexit sequence, so that its
  page-owning segments go with it too.
  On the RX 7600 by VFIO (2026-11-20, attic hw/rx7600-vfio-20261120):
  A holds (Broken 0, wsys back on the GPU), B does not occur on Navi33 (the
  re-probe goes through), amdgpu9's lost handling works (RADV "context is
  lost", vktri a new device). ui's panic at its GPU retry was wgpu-core's
  (toolchain/rust 774f997, tree fdcebe36c). Open: (C) a new driver's views
  get the old one's addresses (p9dev.c's segnext from the same base), a
  client still holding the old lost views fails segattach ("segments
  overlap") and RADV then faults on a shader whose upload failed (the X1
  session's fix is designed: a view's va 0 through devsegment's range
  allocator, segnext gone; RADV's missing check is the ui session's Mesa
  patch). (D) the
  new aux/amdgpu's probe takes 23 s after a restart, and wsys' backoff
  (2+4+8+16 s) adds about 10 s before it composes on the GPU again.
  On hold (the user, 2026-11-21): the RX 7600 is released from VFIO and
  stays the host's (venus); A on AMD, B, C, D and the RADV check wait for
  an AMD machine. The B550 runs the RX 7600 natively since 2026-11-27
  (hardware.md): none of them tried there yet. C still open (p9dev.c's
  segnext as before).
- A known limit (2026-11-20): the LinuxKPI drivers (i915; amdgpu since
  its views are always ORCLOSE, tree 969846bfc) hold one open ORCLOSE file
  per client view, so all clients together have at most MAXNFD (5000,
  portdat.h) views of one driver, its own fds included. Measured for ui
  (2026-12-18, venus, tests/gpu uidamage.rc): 20 mapped host blobs, 32
  fds, so ~250 ui windows per driver; servoshell (2026-12-19, venus,
  wsys -g, one page, 60 s): 26 mapped host blobs, 31 fds, steady, so
  ~190 browsers per driver. Later,
  a design without a file per view (the kernel removing a dead driver's
  views by their maker).
- The drivers' #g segments: one place since tree 969846bfc
  (aux/gpu/gpuseg.c, included by virtiogpu.c and the LinuxKPI's p9dev.c).
  Left: aux/intelgpu (aux/gpu/intel/plan9/sys.c) still has its own
  stickyseg and rmseg, without ORCLOSE.
- Isolation between clients of one driver: the per-object views give "a
  client maps only its own objects, views end at unmap and at the
  driver's death", not isolation between users' processes, which reach
  each other anyway as one user (#g by name, /proc/N/mem). Drivers per
  user (or views per user) are a design question.
- venus: a lost ring notify (Mesa 0037): cause found 2026-12-19, the
  kernel's clock stood still when timesync set its frequency (port/tod.c
  todsetfreq, fixed: tree main, gcc, upstream 0127; tests/guest todtest);
  0037 stays as the net, its text still says the cause is unknown.
- RX 7600 by VFIO (on hold, see above) or on the B550 natively (since 2026-11-27):
  a second monitor never looked at (L1213). Overlay planes work (2026-12-18,
  by VFIO, tests/gpu amdoverlay with and without -v: 4 planes, a 640x480
  object at 100,100 at the vblank, 17.5 ms a frame, the refusals and off).
- i915 on the X1: syncobjs only within a process (L1312), `live_rps_power`
  fails (L1139), a confirming run of the drmirqw fix (L1140). A driver
  restart passed on 2026-11-27 (killdrv: aux/i915 killed under vkcube,
  restarted by gpustart i915, vkcube drew again).
- No GPU limits per user (VRAM, contexts; L1115); no shared venus
  semaphores (L1201); "MESA-LOADER: failed to retrieve device information"
  with `DRIVER_OVERRIDE` (L1117); no ROM BAR in `#G` (L1073).
- gpu(4) and gpu(3) BUGS: 1 MB command buffers, the host-visible BAR
  uncached, each frame copied twice, a dma-buf token for one other
  process. Stale entries to remove: gpu(3) "no MSI" (devgpu has MSI since
  tree 52785b234) and "the framebuffer is never freed" (fbreap,
  3f185ebb6); gpu(4) "one output, one framebuffer; no cursor plane, no
  hotplug" (kmsscreen.c: outputs, cursor planes, hotplugproc; 3f185ebb6)
  and amdgpu "no display yet" (scanout since 2026-11-02, L1086; HDMI on
  the B550 natively 2026-11-27).
- Mesa 26.3 as a step of its own (L1692).
- A fence wait with a time limit is several calls: gpu(4)'s fence file
  waits without one, so Mesa's plan9 drm (`drm9.c` `gemwait`, `syncwait`)
  polls with usleep(200-500) for a limited wait; a `wait k timeout` in
  gpufs.c and the drivers' `fencewait` (i915, amdgpu, virtio) would make it
  one blocking read.

## Desktop: wsys, ui, Wayland

"The ui first, perfect" (the user, 2026-11-19), in this order:

1. servoshell on the X1 (Zink/kopper, wsys -g on i915): old screen
   content flickers back while scrolling. Done as far as 9space goes:
   the 4-row band under the toolbar is servoshell's (no clear of the
   whole frame, egui's panels and the blit leave a gap; a Servo patch
   candidate, not now); heise.de's flicker while loading is the page.
   Found on the way: EGL never announced buffer age (tree d191d12f4, Mesa
   0046), zink read stale scissored clears (996f2e697, 0047); tests/gpu
   glage, wsysorder. Servo by eye again with the next root.
2. RADV on the ThinkBook's APU (1002:1681): done; with the drivers in
   shr(3) (tree 0b322aebc) RADV finds /shr/gpu/0 (RADV REMBRANDT, attic
   hw/thinkbook-radv-20261119, run 2), and ran there for amdgpu9's
   lost-driver test (tree d24ae5c73).
3. From the X1's ui profile (60 s, 0.45 ms of ui's first proc a frame, no
   encode hotspot): Mesa was built with its asserts; a release build since
   tree 2520c6386 (b_ndebug=true, MESA_ASSERTS=1 the developer's). Open: ms
   per frame on the X1 before/after (the X1 with the user). uiprof covers
   all of ui's procs (tree, sys/src/build/host/debug/uiprof, 2026-12-18:
   the profile counts in the shared text, the times now summed).
   The printf a frame is gpu(4)'s text and the WSI's present (cheap, stays).
4. Tearing on the processor path: done (tree 31be0d5ed two screen
   objects, a1058f9b5 swap only when on the display; X1 and ThinkBook
   by eye clean, flips = events; amdflip.rc on the RX 7600 by VFIO
   2026-11-20 all ok, attic hw/rx7600-vfio-20261120).
5. Partial updates on the GPU path: done. A+B tree 6653c0d14 (the WSI's
   regions to wsys, comp.rs composing only the damage per image; glage
   ~20000 instead of ~166000 window pixels a frame); C1 holds (ui presents
   only on a change); C2 toolchain/rust c3cbf3b (wgpu 28's
   present_with_damage, upstream gfx-rs/wgpu PR #10152 backported:
   VkPresentRegionsKHR, EGL swap with damage) and tree d9949adf5 (ui
   presents what it drew: 10516 instead of 192864 pixels a frame for a
   progress bar).
6. The measurement: done for QEMU (tree ae171b460, tests/uiserver/uilat.c,
   measure.sh): first pixels ~265 ms (VESA) / ~281 ms (venus) after
   uinew; click → composed pixels 5.7 / 6.6 ms (ui's frame ~3.5-4 ms of
   it; the scanout not in it). The X1 with the user. Where the start's
   ~265 ms go (Vulkan instance, fonts, Rust std) belongs to 9. Open: a heap profile of ui's
   frame path: the X1's profile has ~25 % of ui in the pool (treesplay,
   pooldel, poolfreel, blockcheck: 9front's pool checks every block, by
   design) behind mainmem's one lock, Rust's System allocator going
   through malloc. Fewer allocations a frame first; a size-class cache
   per thread in Rust's std for plan9 (toolchain/rust) only if that
   shows nothing. 2026-12-17: counted (UITIME, allocs.rs): Masonry ~20 a
   click's frame; vello_cpu made its render context anew at each part
   size (~750): now ~40 a frame on the processor (grow(), a renderer for
   the parts; tree 5ddc02177). On the GPU vello's render_to_texture makes 700-900 a frame
   itself: with the Masonry/vello update. The X1's profile again after
   this.
7. wsys' menus in the scale and font of the monitor they open on: done
   (tree 3924c581b); by eye on the X1 with a second monitor at another
   scale. The overlay plane with damage (bac452371): glage on the RX
   7600's plane done (2026-11-20: 600 overlay commits, 0 frames wrong,
   attic hw/rx7600-vfio-20261120).
8. term and ptyfs: SIGWINCH (to the processes that catch it only) and
   VMIN/VTIME done (tree 4ee185d0f). Open: Alt/Meta, the user's word.
   kbdfs starts a compose at Alt's press, so Alt+key never reaches term
   as a chord. Options: (1) compose only on Alt pressed and released
   alone, Alt+key a chord, which term sends as ESC+key (changes 9front's
   input for everyone: kbdfs(8), MEMORY); (2) Meta on another key
   (AltGr, right Alt); (3) Esc as the prefix only (works today).
   Recommended: (1). APE's `_getpty` started ptyfs in the caller's window
   namespace: fixed 2026-12-18 as for term (tests/ui term.rc, ptywin).
9. ui's start: done (tree 029c15f2e fonts late, f32415f7f pipeline cache;
   venus: first frame painted 392 → 96 ms warm, uilat 281 → 140 ms;
   UITIME=file for the phases). The Vulkan instance and device made in a
   thread while the widgets and fonts are, and no Vulkan try without a GPU
   in /shr/gpu* (2026-12-17: VESA first frame 277 -> 227 ms, a dialog
   16.6 -> 13.6 ms; venus warm 149 ms to the pixels; tree 28fe0753d).
   libui's uinew looked for ui's /srv entry every 100 ms: from 2 ms on
   now (tree 58657ae20), VESA warm 115 -> 39 ms to the first pixels; a
   cold start (the first after booting) is ui's pages read in. A system
   font index: not worth it for 16 files (ui reads the names in ~1 ms, the
   families come from them); nodes choose fonts by family now (font,
   fontsize, weight, italic: tree b9969ffa2). The native build with the
   `gpu` feature: done on the instance (2026-12-17, 12 GB; with 4 GB the
   pager kills rustc; the CDs lacked the Rust sources: distproto, tree
   f8a7a143b). Dialogs and window
   nodes (2026-12-16): one Vulkan device, vello renderer and font set for
   all of ui's windows (venus: a dialog's pixels 89 → 35 ms median, the
   first ones 300-850 → 41 ms; VESA 25 → 14 ms; uilat -d); a window node's
   x, y, role, modal now count after it is made; ^V paste, ^C/^X copy in
   text boxes; disabled and focus for any node. Left in a dialog's ~30 ms:
   ~13 ms the swapchain (Mesa's WSI), the first frame. 2026-12-17 (tree
   a880cc8be): a moved node keeps its widgets' state (focus, cursor,
   scroll place, split, fold, list anchor); a deleted ui window tells the
   clients close (hangup caught). Then: a window node's rect is where its
   window is on the screen, layers lists window nodes' too (ui(4) BUGS on
   coordinates gone), keys: a node's key presses come as key events
   (shortcuts for clients), mouse 1: a node's presses as mouse events with
   place and double clicks (tree 6dd36625c, efe47bd77, 9905671a1, fc922cb04),
   text styles per node (b9969ffa2), button 3 plumbs the word under the
   pointer or the selection (d4b104117), menus (2026-12-18: menu and item
   nodes, context menus on button 3, a button's menu, submenus, keys),
   tooltips (a node's tooltip property), reveal (a node scrolled into view),
   mouse 2 (drag and release events), a node's cursor shape, secret text
   boxes (passwords), selectable lists (a picked row, arrow keys),
   read-only text boxes and areas, focus and blur events, an image's fit
   and alt text.
10. GPU windows and draw(3) readers: documented (wsys(4) BUGS): under -g
    draw(3)'s screen image lacks the GPU windows, /dev/screen in a window
    has them. Low priority, until it shows on real hardware: the soft
    cursor (vga hwgc soft) under GPU windows, only when
    kmsout_cursor_image fails; fix: comp.rs draws the soft cursor as the
    top layer (its damage the old and new cursor rects).

Later, by the user's choice: Wayland (no linux-dmabuf v4, no
linux-drm-syncobj, L1363; clients beyond weston and foot not ported,
L1293; subsurfaces clipped at the root, L1346; wlsys(4) BUGS: one output,
32 buffers, clipboard text only, no client scaling) and a draw(3)-ops back
end for ui under drawterm/rcpu (ui on the GPU sends 4.8 MB in 20 s at
33 ms RTT, ui -p 280 KB; wsys' text windows are done). For one visit at
the X1 with the user: the HiDPI cursor on a real monitor (L1392) (the
tearing check and wsys -g's return to the GPU are done: item 4; X1
drvswap 2026-11-20, attic hw/x1-wsys-drvswap-20261120).

A moved window showed its content wrong until resized (the browser on the
X1): fixed 2026-12-10 in Mesa's plan9win.c (a window wsys moved keeps its
image's name; the image is looked up again by its ctl), tests/gpu
wsysmove.rc; by eye on the X1 still to do. Found on the way: under
`wsys -S 2` without -g, screenpeek (tests/gpu) read white from a window
whose frames come as GPU buffers, while /dev/screen showed them right.
Cause (2026-12-18): the window is on the overlay plane, which devdraw's
images never get (documented in wsys(4) BUGS); screenpeek also took rio's
border for wsys' scaled one (fixed: the content from wsys' ctl).

Smaller: ui's scene not clipped to the damage before vello encodes it
(measured: no encode hotspot in QEMU or on the X1, no block for it);
a rio
inside a window goes Broken when the window closes (real rio too, an
upstream candidate, L1175); AltGr in the Windows drawterm fork (L1575);
wsys' build was not reproducible (2026-11-20, three md5s): checked
2026-12-18, five builds (two from an empty target dir) give one md5; most
likely the stale host part of the old stage-1 rustc then, which cargostd
drops since that day (MEMORY).

- The browser: text fields made with contenteditable cannot be typed into
  (2026-12-20, llama.cpp's web UI, a CodeMirror 6 editor; found in a guest
  with an event-logging userscript). Servo edits contenteditable only
  through execCommand, behind the experimental pref
  `dom_exec_command_enabled` (off; on with
  `--enable-experimental-web-platform-features`); with it on, beforeinput
  and input fire but CodeMirror shows nothing (Servo's editing hosts have
  no selection support yet, its own TODO). The pref is
  still off in our nightly of 2026-12-23. Not 9space's; waits for
  Servo, or for work on Servo's editing ourselves.
- The browser: one load of github.com in 180 waited 114 s for its first
  answer (2026-12-24, the A/B of the nightly of 2026-12-23; browser/NOTES.md).
  The network or webfs-rs, not known; webfs-rs sets no limit on the wait for
  an answer. Watch for it in the next realweb runs.

## Kernel, APE, the gcc port

- Done 2026-12-26 for gcc's and clang's programs: signal masks, pending signals, `sigwait`
  (`ap/gnu/sigmask.c`; kencc's have 9front's stubs); OCaml's `Unix.sigwait` works.
- ext4srv resolves each path from the root: a hundred directories deep it is very
  slow (Python's test_tarfile, 2026-12-26). A cache of names would help.
- A server ended by SIGKILL leaves clients of its Unix socket that it had not accepted
  waiting (2026-12-26).
- For 9front (patch-upstream): ramfs frees an ORCLOSE file twice, lib9p's rremove reads a
  freed name, poolrealloc keeps the old address when the pool was compacted.
- Out of memory with only the host owner's noswap processes left, the
  machine stays stuck (a noswap server holds the pages; the process
  killbig killed waits in a mount flush to it): no longer a spinning
  pager (tree c452a27cf), but nothing frees it either. A way out (kill a
  noswap process after all? fail the flush?) is open.
- Checked for the gcc port (2026-11-20, by tool; the scripts in the attic,
  `dist-docs/plans/padcheck/`): a struct's layout as 6c/8c give it
  (padded to 8/4 at the end, struct members aligned to 8/4) against gcc's
  DWARF for every object: 1469 structs differ, 13 of them in raw I/O by
  sizeof, none wrong with gcc (scat's records are 8c's sizes; Udphdr is
  52 as udp(3) wants, 6c's 56 is a 9front bug in tftpfs and socksd);
  `ulong - ulong` into a 64-bit `long` (clang-query, 108 places): real in
  pc/i8253.c `i8253timerset` and port/segment.c's idle image order;
  pointers to (u)vlong on 386, sign-extended by gcc: dtracy's arguments.
  Fixes made (gcc a1778c553, 75dcc306c, d806af79b; main ceba80e85;
  upstream 0061/0062). The clang checks again over a copy where every
  embedded member is `union { Lock; Lock Lock; }` (both access paths, the
  same layout), the kernel's register globals (`m`, `up`) plain externs
  and `-ferror-limit=0` (clang had stopped after 20 errors a file):
  errors 8065 in 1761 files before, 6152 in 1554 after (the rest old
  K&R files and local headers), and the same 105 and 58 places as without
  it: nothing missed (`padcheck/transform.py`). Open: 386 and arm64
  objects only where a directory's last build was theirs; sudoku's save
  files (12 bytes a cell against 6c's 16). Known and left: eqn `yylval=(int)s` (a pointer in an
  int, also in 9front amd64), scat `heavens()` (a projection over the
  wrong struct), gs' `sfnts_reader_rlong` (four calls in one expression,
  a gs bug; L1628, L1629, L1646).
- APE: stdio locks each FILE once a second thread runs, `_exit`/abort end
  the other threads in every program (tree 32bab4bc8, 2026-11-19); no
  locale but "C" (gcc `NOTES.md`); FD_SETSIZE is still 96 while OPEN_MAX
  is 5000 (select ignores higher fds, FD_SET writes past the fd_set; the
  change is an ABI one down to the libc crate; MEMORY 2026-11-27, review
  stage 2).
- acid cannot read the gcc port's ELF symbols (L938, L1574).
- waserror locals (2026-11-27): the kernel's set after waserror and read in
  its handler made volatile (tree 59e317819, aaf01b020, 4c47fd8c9; upstream
  0069-0074); left: drawmesg's fmt/a (only the diagnostic output; MEMORY
  2026-11-27 "waserror-Muster").
- 386: APE shared memory cannot grow (L1427); the 386 guest's notify
  frame alignment check fails, with gcc and clang alike (toolchain/clang
  NOTES part 7); 386 and arm64 come later by the user's choice (L1382).

## Toolchains

- Rust: the std tests never ran on arm64 (one processor in the guest; nor
  tests/exitrace, the 2026-11-21 fix of a program's end killing too few
  procs: toolchain/rust b92d626, amd64 and 386 ok), the
  doc tests never; rustdoc and clippy-driver each carry the whole compiler
  (~490 MB together); no TCP keepalive; a caught note interrupts blocked
  calls in all procs; APE's copy procs leak their buffer after a close
  during a read. Two "open" entries in Rust's `NOTES.md` are done (TCP half
  close: tree 7e5a710d1; loopback connect under load: patch-upstream 0025):
  to be updated there (the file has no uncommitted work now, 2026-11-27).
- Go: the exit-message patch (syscall) to carry to each release; the vendored
  `x/sys/plan9` has the old `Await` but no part of cmd calls it (only x/term
  imports the package): a matter for x/sys upstream. `syscall.Exec` fixed
  2026-12-02 (go 963e0602: m0 execs, the other procs exit first).
- OCaml (toolchain/ocaml, 2026-12-21; amd64, arm64 and riscv64
  2026-12-23, no 386): the cross compiler works (tests/run.sh); ocamlopt and ocamlc are native on 9space and baked to
  /$objtype/ocaml/lib/ocaml (tests/bake.sh in a guest, against the install
  tree), staged to /$objtype/ocaml (boot/ocamlproto), built by build-toolchains
  -only ocaml, on the CDs and in the update archives (mkcd -dev ocaml,
  build-all -iso, mkupdate -dev ocaml). dune 3.25.0 is native too
  (2026-12-22): bootstrapped under the host toplevel with the cross compiler,
  eight plan9 patches (platform detection, completion without sigwait),
  `dune build` and its hello.exe verified in a guest. ocamllex and ocamlyacc
  are native too (2026-12-22): ocamllex built by build.sh native (lex's modules
  against the standard library), ocamlyacc the cross stage's; dune finds them
  on PATH and builds .mll/.mly files (tests/gens.sh in a guest). opam 2.6.1
  is there too (2026-12-23, cross-compiled by build.sh opam; tests/opam.sh: init from an
  HTTP repository to an installed package). Real packages from opam.ocaml.org work on
  amd64, arm64 and riscv64 with 9space's overlay (scripts/opam-overlay.sh; 2026-12-24, tests/opam-real.sh:
  ocamlfind, dune, lwt, yojson, ppx_deriving, menhir, cmdliner, ocamlbuild, a program
  with them; GNU make from toolchain/gcc). The overlay is installed with
  opam and used by opam init (2026-12-29). Upstream candidate:
  riscv64's jump tables with compressed instructions (asmcomp/riscv/emit.mlp).
  Upstream candidate: APE's `_getpty` started ptyfs without
  RFNOWAIT (tree af8ef8064).
- Nim (toolchain/nim, 2026-12-29; amd64, 386, arm64, riscv64): cross and native, on
  the CDs and in the update archives with -dev nim or all. nimble works (2026-12-30, git/compat;
  tests/nimble.sh). Open: submodules in git/compat, OpenSSL linked for `-d:ssl`, Nim's own test suite.
- riscv64: no ISO yet. Done 2026-11-30: the tree builds itself (QEMU
  virt, build-self.sh: all programs and the four kernels, 838 files; 6229
  objects as on Linux, 103 differ in the known classes); long double math
  for binary128 (arm64, riscv64: FreeBSD msun's ld128, ldbltest against
  MPFR) in main and riscv; the VisionFive 2 passes /tests/run with riscv's
  c97cab437 kernel (42 s). Open: the arm64 cases of the rc kernel steps
  are untested (no arm64 self-build run). YMODEM with bootargs cleared
  (b402d0810) works, console input included (2026-12-01). The VisionFive
  2 boots from its card to rio (riscv 5496378aa, 326bb9e9e: console,
  devdraw, the mode from EDID, hot-plug messages, blanking; checked by
  devdraw captures, the monitor not yet seen), the USB keyboard works;
  open: the monitor check, the mouse, HDMI mode, blanking and hot-plug
  exercised; ethernet: port 0 works (the cable moved, 2026-12-01), port 1's
  link trouble is outside the board's software; open: the tx clock per
  link speed (a first try was wrong, MEMORY 734ff4da1). Done 2026-12-01:
  a cableless port in ndb no longer stops termrc (arpread's LP64 offset,
  gcc 86a842bcc; riscv 882bd045b, the card's kernel).
- `build.exe` built with Go on 9space: done on the X1 (build-tool.rc,
  2026-11-25, MEMORY "build installiert"); its md5 differs from the Linux
  build (Go version and buildid still to compare; wiki Toolchains says so).
- clang (toolchain/clang; NOTES.md parts 1-8): cross and native on amd64,
  386, arm64 and riscv64, the whole tree built with `CC=clang` on each, every
  machine boots, and the system builds itself with clang (2026-11-27).
  `#pragma varargck` checks formats as kencc does (llvm-project 0013,
  2026-11-28; NOTES part 9). The amd64 sweep of gcc's and clang's warnings
  (2026-11-28, cache/clang/analysis) is worked through: the fixes are on
  `gcc` and `upstream` (patch-upstream 0076-0114; 0081 withdrawn), and three
  checks now catch the same mistakes (tests/static ulongmax and ulongshift,
  tests/build find-common-mismatch.py). Not merged, not pushed. The full
  gcc build with `check` (build, guest, boot) on them is running. Open:
  - the varargck places of the gcc-only kind (`%d` for a 64-bit sizeof,
    ptrdiff_t or ulong), on `gcc`, and `-Wno-plan9-format` for APE's
    libbio and libsec, which are built without kencc's `-F`;
  - a waserror check with control flow (a clang AST/CFG pass): a local
    changed inside a waserror()...poperror() scope, an error() after the
    change, and a read after the jump. A text scan has too many false
    alarms to be a gate (draft in cache/clang/waserror). Negatives the pass
    must get right: devfs.c mconfig's i (the handler writes it before it
    reads), devmnt.c mntwalk's wq (`wq = nil; goto Return` leaves the scope
    without a later call), gefs check.c:355 ok (the handler writes the same
    value), gefs fs.c fsattach's mnt (only `f.mnt`, a member of the same
    name, is assigned). 9space-3e read the
    36 likeliest of gcc's 269 -Wclobbered: none is live. devdraw's
    drawmesg `a`/`fmt` (three copies) hold by the rule but only feed a
    debug print that is off;
  - 386, arm64 and riscv64 are not swept yet (riscv64's own code was:
    nothing found).
  - mkiso (2026-11-28): the guest builds the whole CD in a ramfs, so its
    memory grows with the CD (the X1's full CD with every toolchain and the
    browser needed about 9 GB; mkiso.sh now sizes it from the staged tree,
    gcc 76ae87194). mk9660 could write the image to the host through the
    9P mount, or to the guest's disk, and leave ramfs out. **Done**
    (2026-11-30, main): mkiso.rc writes it into hjfs on the scratch disk's
    partition iso and copies it into the disk's first RAW MB; the guest
    gets 2 GB whatever the CD (the X1, 8 GB, had stopped: "the guest needs
    7912 MB"). A full CD (3.5 GB tree, every toolchain, MCP) made with 2 GB,
    a minimal one with 1 GB.
  - Before the next CD or update (2026-11-28): toolchain/gcc `build.sh
    native` and toolchain/clang `build.sh sysroot runtimes native` for each
    arch shipped; their out dirs are older than today's APE fixes, and
    stage-dist's apefresh refuses them. rust/out's rustc and cargo (linked
    2026-11-27) and browser/out (2026-11-26) carry APE's old NaN/Inf
    helpers and both old aborts; std's own abort path (end_program) is not
    affected. The tree's Rust programs (wsys, ui, term, wbar) were
    relinked with the fixes. Rust's LLVM and the native rustc from the
  series with `Triple::Plan9`: rebuilt and confirmed without effect
  (2026-11-27; tests/run.sh 15/15, rustc.sh 3/3 on amd64, 386, arm64:
  toolchain/rust NOTES.md, "clang's patches in the llvm-project series").
- rust-analyzer (the user, 2026-11-20; shelved 2026-11-21: the current tasks
  first): (1) on the Linux host, a
  `rust-analyzer.toml` per workspace (the tree's, toolchain/rust's, browser's)
  so that it analyses for `x86_64-unknown-plan9` with the stage-1 rustc's
  sysroot and the right cargo config (paths from paths.env), so that
  plan9-only code is not shown inactive; (2) ported to 9space: built by
  toolchain/rust for plan9 next to rustc, clippy and rustfmt (stage2 tools),
  run on 9space as an LSP server for editors there; needs the plan9 std's
  process, pipe and file-watching parts it uses (polling, since there is no
  inotify); (3) later both cargo and rust-analyzer for the host from
  toolchain/rust too, so the builds need no rustup.
- The script review's findings (2026-11-20), the toolchains' part ((a),
  (b), (c) and most of (d) fixed: toolchain/rust 3fd03be, 163a9da;
  toolchain/go 372106c; gcc build.sh's usage, fabf42e). Left of (d): gcc
  tests/mk.sh ignores BUILD (writes $TOP/build); gcc fetch.sh's key branch
  has no keys/ (dead), autoconf 2.69 listed in sources.txt but built by
  nobody; rust guest.sh's arm64 SMP=1 (the wfe hang is fixed; check *ncpu
  first).

## Network

- rtw89: MSI, VHT/HE, 6 GHz, the DMA mask above 64 GB; the "SER cannot
  recognize error" message at each start (harmless; L1531, L1543, L1568).
- etheriwl: 40/80 MHz and VHT; an aggregation queue of 64 (`Aggqmax` 16
  by default, ctl `aggq`) hung the 7265D before the tx-status fix
  (tree b9a54d270) and was not rechecked after it; the 9000 family's path
  untested, no card (L1763, L1765).
- Replica: the signed index has no expiry; no way back on hjfs (L1444).

## Tests and the build

- The CD's /lib/firmware was empty (no proto named its files): fixed in tree
  0e470dffe (boot/firmwareproto; tests/iso checks the CD against firmware.list);
  the B550 CD of 22:35 (mkcd -dev gcc,rust,go -mcp) holds all 674 files, check -iso ok;
  still to try on the B550: gpustart amdgpu straight from that CD.
- MCP: a system installed from a `-mcp` CD does not start its MCP server
  (2026-11-30, `~/9space` reinstalled with gefs from the X1 CD of
  2026-11-29): the token and the start line are put into
  `$home/lib/mcptoken` and `$home/lib/profile` by hand (on the instance:
  `9front-mcp -http 'tcp!*!8090' -tokenfile $home/lib/mcptoken -disks -dir
  $home` under `case terminal`, guarded by `ps | grep -s ' 9front-mcp$'`).
  The installer or the CD should set it up (asking for the token or making
  one), and `dist/bin/instance install` and `~/9space/run.sh` say what to do.
  The installed plan9.ini also needs hand work for the instance: no
  `nobootprompt` and no `user` (bootrc asks for both, so `instance up`
  waits 5 minutes for MCP and fails), and `monitor=virtiogpu` while
  `instance` gives QEMU `-vga std` (set to `vesa`). `instance install`
  should finish the disk itself (plan9.ini, token, the start line).
- An update run over MCP (2026-12-19, the X1, gefs): apply.rc, started detached
  by 9front-mcp, ran to its end (kernel in 9fat, the new fingerprint), but the
  MCP server was gone during it (port 8090 refused; the user started it again).
  Not looked into: does the copy over a running /amd64/bin/9front-mcp end it?
  The second update that night (same way) kept the server; dist/bin/instance's
  update over MCP lives through it too. (The job's empty log was the caller's
  `rfork F`: no files, the redirection gone; not apply.rc.)
- Updates on gefs (2026-11-30, dist 8503c8a): apply.rc's files come out
  `sys glenda` (gefs lets glenda set the mode but not the group sys: the
  owner is no group leader of it); hjfs and cwfs get "allow", gefs has no
  such switch (its permissive mount `%main` is only for the adm group).
  Harmless so far; files owned by other users (adm, bootes) the update
  cannot write there.
- Done 2026-12-11 (mcp 369f9d4): MCP: `aux/pstate` started inside an rc call kept the call
  open until its timeout, or past it: rc's `&` gives a background program a note
  group of its own, and on Plan 9 closing the pipe does not end the read os/exec
  waits for. rcexec now writes the output to a file; the call returns at rc's exit.

- Mesa's work directory is one per machine, not per tree (2026-11-27):
  `cache/mesa/build-$objtype` holds gcc's sysroot view (a view of the tree
  that last sourced `sys/src/build/mesa/common.sh`), its cross wrappers and
  the meson build. Two builds of different trees at once (tree, tree-gcc,
  tree-clang) change it under each other: a clang build re-pointed it to
  tree-clang and gcc's wsys link on main took the clang `libvulkan.a`
  (tree 5c86a48d1: the view only for TOOLSET=gcc now). A directory per tree is
  out: the disk has no room for it (the user, 2026-11-27; amd64's alone
  is 22 GB, 11 of them cargo's). So the rule: no two Mesa or cargo builds
  of different trees at once.
- Updates (dist acbf579): apply.rc removes what the last update put on and
  the new one lacks (`/sys/lib/dist/update.files`). The X1 got its first list
  by hand (2026-11-25): 180 leftovers of the layout of 2026-11-24 removed.
  Instance and CD-installed machines get theirs with their next update.
- The instance (2026-11-25, `dist/bin/instance`, `check -instance`, wiki
  Testing): **done**. gcc, go, rust, mcp, rio, workflow pass on it, again and
  again on the running system (workflow since APE's timerfd honours
  TFD_NONBLOCK; mcp since its deny check no longer sends fshalt, which
  deny.example allows: tree b5de45cf5). The desktop categories (draw, sdl,
  glfw, winit, uiserver, wayland) pass on a throwaway boot of it (tree
  49c62065f, dist b4ef6e1: lib.sh deskguest, deskoff.rc, instance put,
  fresh's QEMU_EXTRA); winit's iced typing check had failed since tree
  fe201a126 (2026-11-19: a program sizes its first window, iced's 1024x768
  filled the screen), fixed in icedtest (toolchain/rust b868393). Fewer
  boots since tree 03b10e30c (draw's boot taken over by glfw, winit, uiserver;
  the archive staged once per run). 2026-11-26 with APE's wide ino_t/dev_t:
  12/12 (44 min), after toolchain/gcc's native binutils/gcc were rebuilt (the
  ld of 07:11 had bfd compiled with the old struct stat, linked with the wide
  libap: it crashed overwriting an existing output, so cgo and workflow failed).
- The X1: updated 2026-11-25 with the new apply.rc (toolchains replaced
  whole, one libstd), rebooted, Rust runs; `/tmp/up` removed,
  `/tmp/up.20261125` (3.2 GB) still there (the user's word).
- clang in the distribution (2026-11-26, tree aca5e6358): `-dev clang`, in
  `all` and so in `full`; `/$objtype/clang`, and for `objtype=386|arm64` the
  other machines' runtimes, `lib.gcc` (without the gpu group's) and `plan9.ld`;
  `build-toolchains` builds it (clang-host, clang-A); `tests/clang` 11/11 on the
  instance (again 11/11 after the relink against the `_dirfstat` fix, tree
  a7ebaf367: `apefresh -a`); wiki Toolchains, Building. `toolchain/clang` on
  GitHub (9space-os/clang), in `push` and `repos`. Pushed and pinned (dist
  3045b7c). Open: the branch nix's stage-dist without clang (`mkcd nix` leaves
  it out).
- Test framework after NetBSD's ATF: done 2026-12-27 (tree `sys/src/tests`,
  atf(2), atfrun(1); the user: 9front and 9space are tested, NetBSD's cases not
  taken over). Green on amd64 (guest and installed system), 386, arm64, riscv64;
  the tree builds with kencc. Open: `weston-simple-egl` (tests/wayland, venus)
  hung once at its start without a line of output, not again in a full run and
  165 more starts.
  gccmk and clangmk build all of `sys/src/tests` (2026-12-28, tree fe45d029c; built,
  not run). Since 2026-12-28 each library of
  `sys/src/lib*` has its test but libffi (only used by the wayland tests). 32
  patches for 9front (0132-0163, built with kencc) are on `upstream` and in
  `patch-upstream`, to be sent on the user's word; 0145 first (a TLS server could
  end every client). 0164-0167 (git: tags in serve and repack, pull, compat) are there
  since 2026-12-30, built with kencc and run. AES-GCM, the -0 of sin and awk and gefs's wstat
  mtime are gcc's alone, not 9front's.
- The kencc and gccmk builds (2026-11-22/23, `tree/sys/src/build/host/guest/build-kencc.sh`,
  `dist/bin/check -native`): kencc builds the whole tree again (run 7: 681
  programs, the kernel pc64; pstate.c fixed after it, compiled with 6c alone).
  gccmk: run 1 (4 CPUs) ran out of its 3 h at cmd's last programs; `pcc -TVwc`
  (ape/lib/auth) fixed in gccmk's pcc; libc/9syscall's generated `.s` stubs
  have no GAS port (`gcc-as` fails there; the build's own stubs are used).
  gccmk on hardware: the installed X1 (2026-11-25, `gccmk 9pc64` boots to
  the desktop; toolchain/gcc 6be417f); its "all of /sys/src without a
  failing directory" is not to be trusted: mkkencc's list of failing
  directories took them from mk -k's status, which 9front's mk leaves ''
  after failed recipes (main.c: exits(0)), so it was always empty; aux/gpu/
  intel's ambiguous recipes (since 11-11) failed there too. Fixed
  2026-11-29 (gcc 8561ddfc6, main 4bbc3a122): mkkencc reads mk's messages,
  build-kencc.sh no longer ends without a word under set -e when no status
  line exists (check-gccmk.log stayed empty), DIRS for short runs; tried
  with a missing directory, a clean run and a failing recipe. **kencc closed 2026-11-29**: the first green
  kencc stage since 11-24 (`dist/bin/check kencc` on main 3c53d4b34, 4 CPUs:
  685 programs, the kernel pc64, 68 min). Two causes: (1) boot-cli.sh's src9
  forward was `guestfwd=...-tcp:`, one chardev connection made at QEMU's
  start that every guest connection shared, never made again once lost (a
  second `srv` of src9 hung at its mount); now `-cmd:socat`, one per
  connection (gcc bf28cdc29, main 8e01394c7). (2) sys/src/cmd/build's
  install recipe failed without Go in the system (an `if` without `if not`
  ends with the test's false status): `status=''` after it (gcc ef0bbd2e0,
  main 3c53d4b34). Runs 1 and 2 of 11-29 went to the end without a stall
  and failed on (2) alone. **Still open, untried since:** run 2 of 11-23
  (`SMP=8 MEM=4096`) lost the root's connection (guestfwd 10.0.2.100:564,
  still `-tcp:`, one connection by bootrc) after ~25 min; not seen with 4
  CPUs. gccmk's run on main (2026-11-29 08:25-12:57, 619 programs): two
  failures, fixed in main ccf79e5e9 (audio/readtags and zuke's mkplist name
  libtags, which only tags.h's #pragma lib named; aux/gpu/intel's objects by
  their own names). The full rerun on main 0061cee47 (2026-11-29
  15:11-20:00, 4 CPUs) passed: 688 programs installed, no directory with
  errors (dist/logs/gccmk-rerun-guest.log).
- **Not run on main 464ec3229** (2026-11-29, the close for the week's
  budget): the long suite (guest, the boots, riscv64 guest, gpu) after the
  merges of gcc e585e25bd (xHCI 64 KB rule and MaxBurst, patch-upstream
  0119/0120; find-narrow-mmio.py over every kernel) and riscv aa24dd798
  (the VisionFive 2's HDMI, NVMe on PCIe port 1, syscallargs). **Run** on
  2026-11-30 on main 03cb9e6a1 (above, the front merge). Run on it then:
  static 21/21 (narrow-MMIO over 386/pc, amd64/pc64, arm64/qemu, riscv64
  virt/pf/um/vf), the amd64 and riscv64 builds. The suite of 0061cee47
  (before these merges) was green apart from killdrv's one flaky check.
  The xHCI change was tried in QEMU (qemu-xhci + usb-storage at
  SuperSpeed) and riscv's head by 9space-83 (QEMU virt, the board).
- **mkcd's guest stalls** (2026-11-29 evening, main 08e9e455b, `mkcd -dev
  gcc,rust,go,clang -mcp -browser full`): twice in a row the guest stood
  still right after mkiso's "warning: proto lists amd64/mkfile twice": no
  write to mkiso.raw, ~1 % CPU, the 9P connections to ufs (root -tcp:5640,
  src9 by socat) established and idle; the first run was stopped after 50
  min, the second after 6. The same command made the X1 CD on 11-28 (main
  901d784f9) in 17 min. State saved in cache/x1/stall-2026-11-29/.
  **Cause found** (an A/B the same evening): the only harness change since
  11-28, src9's forward by `guestfwd=...-cmd:socat` (gcc bf28cdc29). With
  the old `-tcp:` forward mkiso was done 4 min after the warning (the X1
  CD 9space-full-x1-20261129.amd64.iso, sha256 2cff4f3b...); with socat
  it stalls every time: socat holds 8203 bytes (one 8 KB Rread) unsent
  towards QEMU (`/proc/net/tcp` tx_queue 0x200B on socat's socket to
  libslirp, QEMU's end rx_queue 0) while the guest waits for that reply
  (run5-socatlog/; socat's own log, -lf, stays empty: no error of socat's).
  So libslirp's exec forward stops taking data from its command (libslirp
  4.9.7, QEMU 11.1.3); gccmk's small reads got through for 5 h. Neither
  forward is sound (-tcp: is one chardev connection, lost for good once
  dropped: the kencc stall of 11-28). The clean fix: no guestfwd for src9
  at all, the guest dials the host through slirp's NAT (10.0.2.2, a real
  connection per dial), the port given to the guest instead of the fixed
  5641 (mkiso.rc, mkkencc.rc, mkself.rc, mkstick.rc, mkboot.rc, mkdisk.rc,
  kencc-riscv64.sh; boot-cli.sh). **Done** the same evening: gcc
  a6246058c, main 32f1dc5e8 and 61247b17e (src9=tcp!10.0.2.2!PORT as a
  kernel parameter, `srv $src9 src9`); mkcd's X1 CD went through with it
  (mkiso done in 4 min), static 21/21. gccmk and kencc with it
  **passed** on 2026-11-30 (main 6a9654edc: gccmk 688 programs, kencc ok),
  after the fix of our ufs's header read (one Read of 7 bytes: the NAT
  split it; main 6a9654edc, gcc 9a9131048).
- **front 2f426db49 merged without any check** (2026-11-29, the user's word):
  gcc c76dd9f21, main 08e9e455b. It brings 9front's runebreak rewrite (libc
  runebreak.c, mkrunetype.c, `/lib/ucd/DerivedCoreProperties.txt`; the
  functions now return nil at the end of a string, runecomp(2)) and spin
  6.5.3. To do: build all arches (gcc and clang), the Unicode tables made
  anew with our mkrunetype fixes (upstream 0075) and compared, every caller
  of runebreak checked for the nil return (ui, wsys, Rust), spin's
  declarations for gcc/clang, static, check -native; riscv has not merged it.
  **Checked** (2026-11-29 night, main 61247b17e): gcc builds of amd64, 386,
  arm64, riscv64 and clang's of amd64 (tree-clang) ok; the four tables
  made anew (mkrunetype with 0075, plan9port) are byte for byte the
  checked-in ones; no caller of the break functions outside libc's test
  (ui, wsys, the Rust side have none); spin without warnings of its own
  (clang's three are in yacc's code); static 21/21 and check build ok;
  riscv fast-forwarded to main, riscv64 QEMU boot 12/12, guest 344/344.
  Upstream gap: libc/ucd/mkfile's UCD list lacks DerivedCoreProperties.txt.
  **Skipped** (no time, the user's word): clang 386/arm64/riscv64, check
  guest/boot on amd64, kencc and gccmk (the NAT src9 untried there),
  check -iso on the X1 CD, the long suite. Since run: kencc, gccmk and
  the long suite (2026-11-30, main 03cb9e6a1: static, build, boot ok,
  riscv64 364/364, gpu 203/204 with killdrv's flaky check, guest once a
  hang, below). clang's 386, arm64, riscv64 builds too (2026-11-30,
  tree-clang at main 03cb9e6a1: 845, 843, 838 files, no error; spin's three
  warnings in yacc's code, as on amd64; arm64's check-install misses only
  9qemu.u, which build-boot.sh makes in a guest, a fresh tree's gap with gcc
  too). check -iso on a CD of main too (2026-11-30, f746c1e5a: a full CD
  with every toolchain and MCP, made by the new mkiso: iso, rio, usb, gcc,
  go, rust, clang, mcp all passed). Nothing left of this item.
- **Kernel heap exhausted** (2026-11-23, installed 9space in `~/9space`, KVM,
  4 CPUs, 4 GB): during the 4th gccmk run over all of `/sys/src` in one boot
  (runs 3 and 4 piped `gcc -E` of every file through grep, megabytes each)
  the screen filled with "no memory for allocb" and "no memory for smalloc";
  no process could be started ("kernel allocate failed"), MCP stopped
  answering. **Found and fixed (tree ef7c1756c):** devmnt.c's mntwalk lost
  its clone chan on every failed walk (a local set after waserror, read in
  its handler, not volatile: gcc's register copy after the longjmp). The
  candidates of `tree/sys/src/build/host/check/find-clobbered.py` reviewed: six more
  made volatile (patch-upstream 0066); devvmx eventparse freed `q` after
  `q++` (a bug of its own, kencc too): fixed in tree 0b21990fc
  (patch-upstream 0068, 2026-11-27). gccmk again
  on the test host with the fix: all of 9front's mkfiles build (mp3enc
  fixed after it), the kernel heap 5.7 -> 7.1 MB through the run.
- Sporadic, 2026-11-30 (main 03cb9e6a1, amd64): tests/guest hung once in four
  runs in apegnutest's testmanyfds, after "fwide on a stream from the heap",
  i.e. in "8 threads fopen and fclose at once" (pthread_create/join, each
  thread fopen/fclose 100 times; APE's per-FILE locks of 32bab4bc8): no rc
  prompt for 60 s, the guest's state lost with TMPD. Three reruns passed
  (350/350). Not seen before in the logs kept. Not reproduced on
  2026-11-30: apegnutest alone 400 times in one guest (SMP 4, 256 MB), then
  /tests/run's whole list 100 times in another (reservetest's memory
  pressure just before apegnutest each round), each apegnutest under a
  watchdog (120 s, then ps, /proc/N/regs, tests/gpu/kstacks.rc): no hang, no
  FAIL of apegnutest (cache/hang/extra/tests/hangloop). Reading flockfile.c,
  _IO_newfile.c, pthread.c's create/join/threadend and the kernel's
  semacquire found no lost wakeup. No watchdog in run.rc (user,
  2026-11-30): a recurrence is reproduced by hand as above.
- segtest's dma32 and dma32c (8 MB, contiguous, below 4 GB) fail once a
  guest has run /tests/run's list ~35 times (2026-11-30, 256 MB guest):
  1319 of 42483 user pages in use, 40894 free, but no free run of 2048
  pages; fixedseg (devsegment.c) skips used pages and image-cached ones,
  as 9front's does. Fragmentation, not a leak (the counts stay). Only a
  long-running system with little memory meets it (with memory above
  4 GB, pageinit puts the low pages last on the free list, *dma32; freed
  pages go back to its head, so they mix in over time too); aux/rtw89 on
  such a system would not get its buffers. To do: decide whether dma32 needs pages kept from boot.
- Sporadic, cause not found: tests/boot with an empty console (L1583;
  boot-cli now keeps `$CLI_DIR/serial.log`, written by QEMU, to tell a
  silent guest from a lost pty), wayland "wlvk subsurface" (L1623), wlan
  "5 GHz preferred" (L1588; 0 of 10 on 2026-11-19),
  gldesk and vktri hangs on venus (L1195, L1211, L1362).
- tests/static parses every test's rc script since 2026-12-19 (tree, an
  open quote fails it). Left: redirection mistakes in `window ... 'cmd
  >file'` (window(1) takes the redirection as its own) are valid rc; a
  shared helper for a window running a command with redirections is
  planned (ui session).
- sys/src/build/mesa/patches.sh rewrites sys/src/mesa/patches from scratch (rm,
  then format-patch overlay..HEAD); the series has gaps (0017, 0040), so a
  rerun renumbers ~30 patches. Renumber once on purpose, or add only new
  commits (and -N as rust-patches.sh does since toolchain/rust 7693b8b).
  sys/src/build/mesa/vendor.py takes any intended change outside the arch dir
  for a conflict; VENDOR_FRESH=1 then overwrites every conflict unseen:
  accept changes from commits after the last vendoring, or list them.
- Sporadic, 2026-11-21: a whole guest froze once during browser realweb
  (run 73 of 90, tree be821f7e1: the console and rc's watchdog silent for
  79 min); 1 in 163 runs, not caught. Ready for the next one: browser
  tests/guest.sh QEMU_DEBUG (qmp and serial), the kernel kept in
  cache/browser/runs/freeze/; take `info registers -a` 2-3 times, `info
  cpus`, gdb's bt per vCPU before killing it.
- Sporadic, 2026-11-20 (maybe the devshr deadlock, fixed 2026-11-21):
  tests/gpu's wsysback hung for 300 s (tree
  e94dbb71d's run, again in 627ade406+'s joint run without host load):
  the killed aux/virtiogpu in Queueing, the new one in Stat, vktri in
  Open, closeprocs in Queueing, wsys in Semacquire. Its kernel stacks are
  read by itself next time (tree ac44f4f5b: tests/gpu/kstacks.rc, acid -k,
  resolved by sys/src/build/host/debug/kstack.py).
- Sporadic, 2026-11-20: tests/uiserver's uilost boot once printed no
  lines (the venus guest up, the MCP call in run.sh came back empty);
  the debug run and the next full run were green.
- Sporadic, 2026-11-27: tests/gpu 198/201 on tree 49e4edbc2 (the review's
  stage 1 medium fixes): i915's mock selftests (aux/i915 -M: sw_fence
  "Timeout fence unsignaled", -22), 3d (a run of 1 frame in 3.1 s, no
  triangle at 640,333), vktri; the repeat on the same build 204/204.
  Suspects: the concurrent ctxfree (Gpudrv.bg), flush_delayed_work's
  change, the irq ack. Logs: cache/stability/review/m8-gpu.log, m10-gpu.log.
- The VFIO guest's /tests lacks `drawcmp` and `workload`: amddraw.rc's
  drawcmp comparison and its workload part FAIL on the RX 7600
  (2026-11-19). drawcmp is built only by tests/draw/run.sh into its own
  root; vfio-test.sh copies tests/gpu's root and `amd*.rc` alone.
  Fix: build both into tests/gpu's root (build-vktest.sh), or let
  vfio-test.sh take tests/draw's root as well.
- Never run: eframetest on venus (L1266, L1354); firmware loaded from the
  CD (only its staging checked; L1762).
- A full gs rebuild under `build.exe -D`, seen twice, unexplained (L879).
- A `-D` run right after a clean build (tree 66e79df91, 2026-11-19)
  recompiled 145 files: the pc64 kernel's sources, libsec's generated
  `secp*.c`/`jacobian.c`, `gram.c`. The kernel's part fixed in tree
  c37206777 (kernelgen's Clean list was relative to the root, the tool
  reads it relative to the manifest; "a second -D now compiles nothing");
  libsec's and `gram.c` not named there: confirm with a clean build and two
  `-D` runs.
- The QEMU egl-headless SIGKILL workaround goes once the host's QEMU has
  baca2517 (L1416); the host still has 11.1.3 (2026-11-27).
- The script review's code findings (2026-11-20; the whole list: attic
  dist-docs/plans/scriptreview/FINDINGS.md; (a) and (b) fixed), the
  tree's part: (c) hardcodings: fixed in tree 030737e52 (2026-11-20) but
  for hw/pxe.sh's QMP helper taking an event for the reply.
  (d) small: rc scripts behind their .sh (gen-9syscall,
  gen-initcode-i, gen-bootfs, gen-rebootcode-i: no arm64; rc/ape.rc's
  lists by hand, no cxxwidgets; rc/check-install.rc ignores -r), paths.sh
  sourced twice (gen-bootfs.sh, gen-sd53c8xx-i.sh), dead code
  (find-added-casts.py), gencmds' warning names `6.` for every objtype,
  mkinstall.py's P9P twice, check-install.py's options by hand,
  find-clobbered/find-narrow-mmio check only a manifest's first
  configuration, stage-dist.sh's `gccproto` holds every extra proto,
  build-kencc.sh passes -smp twice, mcp-guest/vfio-test/pxe ignore
  PLAN9 for ROOT, boot-cli.sh builds ufs for disk and CD boots too,
  vfio-test.sh drops the arguments after `$1` without MCP, tests/wayland
  sources common.sh twice, tests/boot's ncpu in both branches,
  tests/static's numbering (va_arg under 5.), wlan/run.sh's misplaced
  WPA2 comment, tests/run.sh's default list without sdl, glfw, winit,
  uiserver, wayland (by name only, said so).

## Documentation

- The user, 2026-11-20: "9space muss so dokumentiert werden, dass
  Interessierte damit arbeiten können": as important as the next technical
  feature. Today the material is scattered (man pages ui(4), uiview, uigo,
  uitodo; the wiki's Building/Toolchains/Desktop; the tests' READMEs) and
  there is no entry point. The wiki becomes the reader's way in (dist/docs
  stays the internal planning; the man pages stay the reference):
  - Getting started: what 9space is; try it (the CD in QEMU, on hardware:
    the machines of hardware.md), first steps on the desktop. (X1 session)
  - Using: the desktop (wsys, windows, the bar, keys, theme, monitors), the
    network and WLAN, the GPU, files and the usual programs. (ui session for
    the desktop, X1 session for network/hardware)
  - Developing: a ui application from nothing to a test in a guest, with a
    worked example; how it talks to the system (files and 9P, /mnt/wsys,
    /dev/theme, the plumber, webfs); testing (tests/ui, uiserver, QEMU,
    tools/mcp); gcc, Rust and Go programs. (ui session; toolchains: X1)
  - Contributing: the parts and repositories, branches, which tests per
    area, the licence rules, how a change gets in. (X1 session)
  Written between the technical slots, without a guest; each page tried
  out by following it on a clean state. Source: attic dist-docs/documentation.md.

## Developing on 9space (keen, gopls, rust-analyzer)

Since 2026-12-11: keen (`tools/keen`, wiki Developing), gopls and rust-analyzer
with acme-lsp.

- gopls, acme-lsp and L are not on the CD (keen is: `mkcd -keen`, since
  2026-12-11): where they belong, and whether loopback (for acme-lsp's TCP
  proxy) is configured at boot or acme-lsp gets a `/srv` pipe instead.
- keenfs is 50 MB: every provider's SDK is linked in.
- keenfs: resuming a saved session, more than one client per session
  (each reads the whole log). Done 2026-12-11: MCP servers, ask_user.
- Keen: one session per window; no `Get` of an older session (`Keen -n N`
  attaches to a running one).
- Tried in QEMU against llama.cpp (Qwen, tool calls), and on the X1
  (2026-12-11, its own binaries in `$home/bin`); the `-keen` CD was built
  (minimal) and its files checked, not booted. No update archive with
  `-keen` made yet.
- Keen gives keenfs 5 s to mount `/mnt/keen`: on the X1 a cold start of the
  50 MB keenfs seemed to take longer (several keenfs left behind, one per try;
  not measured cold). Keen should wait for the mount or for keenfs to exit.
- Keen and acme's open files: keen writes the files on disk; a window with
  the file is not updated (Get by hand). Proposed: Keen reloads clean windows
  after a diff, warns for dirty ones.
- rust-analyzer (toolchain/rust NOTES "rust-analyzer"): amd64 only; 386 and
  arm64 untried (build-toolchains leaves them out). Not in acme itself yet
  (LSP over stdin and analysis-stats tried on the X1, tests/tools.sh 26/26).
- X1 memory: 5.6 GB for programs, gefs 2 GB (cache) and i915 1.9 GB; with
  gopls and ui, rust-analyzer with `cargo check` was killed ("Insufficient
  physical memory"). Why i915 holds 1.9 GB is open.
- Linking on 9space: ld warns "process exceeds 100 file descriptors"
  (cargo run of a crate with a proc macro on the X1); not looked at.
- 9fans.net/go from v0.0.5 on does not build for plan9 (draw/drawfcall:
  Cursor's Clr/Set, Mouse.Msec), and its acme dials plan9port's name space
  on Plan 9: keen uses github.com/fhs/9fans-go. A fix upstream is the
  user's call.
- keen links 45 Apache-2.0 modules (the providers' SDKs, genkit, grpc);
  their licences and NOTICE files are in /sys/lib/keen/LICENSES on the CD.
  Apache-2.0 is permissive but not among the licences CLAUDE.md names: the
  user's call.

## The roadmap's later phases

- 1.0 criterion 2, a byte-identical build on two machines with the Rust
  bootstrap: never tried.
- Phase 2: the public API frozen with versions (ui(4), uiview, libui,
  uigo, p9win), a rebase cycle per part, the security model of wsys/ui,
  signed ISOs, an SBOM, channel `release`.
- Phase 3: the GPU on arm64, riscv64 drivers, packages.

## Hardware: gaps across the machines

- VisionFive 2 (riscv64 `9vf`, riscv 3f1678b2e, hardware.md): boots with its root
  over the network. Next by `docs/visionfive2.md`: the SD card (sddwmmc) as root,
  clocks/resets/pins as a driver, PCIe, USB, HDMI. Test kernels:
  `sys/src/build/host/hw/vf2load.py` (TFTP, watchdog, one log `cache/hw/vf2.log`).
  SD card DMA: the read error of about 1 boot in 4 is fixed (riscv 9a6f053ba:
  a dma_reset before each dma request; upstream 0125, gcc 1850ba335: one block
  by CMD17), 10/10 boots and md5 tests with the card's 9vf.u. **Open:** one
  cold boot from power-off with that kernel (the user at the board); the
  merge of gcc 1850ba335 and riscv 9a6f053ba into main (the coordinator).
The inventory of 2026-11-19 (`hardware.md`: the X1, the ThinkBook, the
build host); what is missing on more than one machine or blocks one:

- The ThinkBook's APU: RADV finds no Vulkan device (`vkEnumeratePhysicalDevices`
  zero, no drm9 line with `DRM9DEBUG=3`; the loader or ICD stage first);
  its rtw89 stalls after two load rounds while associated (an A/B against
  the kernel before tree be974532b, counters for the block-ack window's
  old frames, then a window reset as net80211's reorder does); `wlan auto`
  at boot did not associate on the X1 (fixed: tree f97615f46, it waits
  up to $wlanwait for a known network; joined 21 s after start) and the
  ThinkBook (not retried).
- Bluetooth on all three (X1 8087:0a2a, ThinkBook, host 2357:0604 RTL8761B):
  9front has none. A project of its own: HCI over USB as an nusb driver
  with the firmware load, L2CAP/SDP, then HID, then audio; permissive
  templates only (FreeBSD's netgraph Bluetooth, NetBSD's stack; BlueZ is
  GPL).
- HDMI/DP audio: the X1 ("no audio codecs found") and the host's RX 7600
  (natively, 2026-11-27: its codec 1002:aa01 found on `#A1`, outpath pin
  11 "nothing", not tried; amdgpu's display audio not done).
- Internal disks: NVMe never read or written on real hardware (the
  machines' disks off limits by the user's rule); AHCI on the X1:
  sdiahci finds its Samsung PCIe AHCI SSD since tree 656607f9b (any
  vendor by class code), and the user installed 9space on its second SSD
  (2026-11-27). A QEMU NVMe test first (detect, partition, gefs and hjfs,
  load, the CD's install onto NVMe) before an install on an NVMe disk.
- The build host as a target (plan: attic `dist-docs/plans/host-b550.md`):
  booted natively from a stick with `*nonvme=1 *noahci=1` on 2026-11-27
  (the CD of main 8b2c2b55e, hardware.md): USB, Ethernet, pstate, the RX
  7600 (wsys -g, vkcube), the ALC897's rear out and the PCM2902 play. Left:
  the front headphone, the RX 7600's HDMI audio, Bluetooth (no driver).

## Shelved by the user

- claude9 (2026-11-21): talking to Claude, or a local LLM by llama.cpp's
  OpenAI-style server, from 9space, working through 9front-mcp; the plan in
  the attic (dist-docs/plans/claude9.md), not to be built until the user
  takes it up again.

- Suspend/resume: shelved again (user, 2026-11-20): stages B-D (the
  drivers around the sleep, the lid). Done before: the PXE root survives
  a long sleep (ufs without TCP keepalive, tree f90b2651b, not yet the
  laptops' running ufs: with the user); aux/power right (2328f9717).
- Power management in operation: `aux/pstate` on by default on both
  laptops (`pstate=auto` in their machine files, tree 9794dc663; X1
  intel-eist, ThinkBook amd-cppc). Waiting for the user at the machine:
  the C-states' load test (`*cstates=`) and which device keeps the
  package out of pc3 and deeper. HWP untested.
- nix on the X1 (the touchpad dead under nix, its UEFI "no boot devices";
  L1728).
- ThinkBook: the power button (GPIO, no event), fingerprint, internal mic,
  Bluetooth, the IR camera's emitter, tap-and-drag and horizontal
  scrolling.
- Mesa's shader cache (tree 785c8a0a1, 2026-11-27): its database in
  `$home/lib/mesa` is locked with flock, since 2026-12-24 a real one (the
  kernel's file locks, dup(3); Mesa's stub is gone). Measured on the X1 (2026-11-27, update
  0dbd9bc, hasvk on Broadwell): Mesa's cache stays empty (its database
  parts 2 KB, no shader written), cxxwidgets takes 16 s the first time and
  10.5 s after; ui alone (UITIME) ~3.9 s, of which the first frame 2.9-3.2 s
  each start (vello's pipelines), with ui's own wgpu pipeline cache read
  ($home/lib/ui/cache, 918 KB of 2026-11-23, accepted by the driver: not
  written again). Open: why hasvk compiles anyway (pipeline cache data not
  used for vello's compute pipelines? Mesa's disk cache not reached by
  hasvk?), and where cxxwidgets' other ~6.5 s go. The ui work is paused
  (the user, 2026-11-27).
