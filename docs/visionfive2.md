# VisionFive 2: the full port

Goal: 9space on the StarFive VisionFive 2 (v1.3b, JH7110, 8 GB) as a complete
system — booted from its SD card, root on the card or over the network, the
desktop (wsys, ui) on HDMI with a USB keyboard and mouse. Kernel `9vf`,
built from the tree (`main`); branch `riscv` (`tree-riscv`) for work not merged
yet, debug kernels in `tree-vf`.

Rules for the board: the SD card is ours to write (U-Boot `fatwrite mmc 1:3`,
or on the host); the NVMe SSD (a Debian) is off limits — no writes, no tests on
it. Sources for drivers: the BSDs first (NetBSD `sys/arch/riscv/starfive`,
OpenBSD `sys/arch/riscv64/dev/stf*`, FreeBSD `sys/riscv/starfive`); Linux and
U-Boot are GPL and only read for facts (register meanings), never copied.

## How a kernel is tested

`sys/src/build/host/hw/vf2load.py` (branch `riscv`) stops U-Boot at its countdown over the serial line
(CH340 on the B550 host, `/dev/serial/by-id/usb-1a86_USB2.0-Ser_-if00-port0`),
fetches the kernel by TFTP from the host (dnsmasq, root `cache/hw/tftp`), arms
the JH7110 watchdog (`WDT=seconds`: the board resets itself, so no power
cycle is needed), boots it and logs to `cache/hw/vf2.log`. Before `bootm` it
clears u-boot's Linux `bootargs` and sets the device tree's memory, as the
card's boot2 does: with the bootargs left the console prints but takes no
input, without `fdt memory` the kernel sees 4 GB of the 8. The board's
system starts the MCP server from `/cfg/vf2/mcprc`, which `cpurc` and
`termrc` run (port 8090, the token in `/cfg/vf2/mcptoken` =
`cache/hw/vf2-mcptoken`, put there by hand): `MCPURL=http://vf2:8090/mcp
MCPTOKEN=... sys/src/build/host/guest/mcp.py rc 'cmd'` runs commands on it,
`echo reboot >/dev/reboot` restarts it without the console.

## Installing 9space onto the card from the board

The board installs its own card, as 9front's installer does: no card reader,
and the whole card (here 256 GB) becomes the root. On the host:

1. Build riscv64 and its native toolchains from the tree (`TREE`, branch
   `main`, which carries the port): `dist/bin/build-toolchains riscv64` (the
   tree's base, gcc, Rust, Go and clang for riscv64), then
   the whole tree, `CC=gcc ARCH=riscv64 sys/src/cmd/build/build.exe -D` in
   `TREE`. After a change to APE (a newer `riscv64/lib.gcc/ape/libap.a`)
   the native toolchains are linked again: `objtype=riscv64 ./build.sh
   native` in toolchain/gcc (it relinks what is older than libap.a), and
   after a change to APE's headers clang as well: `objtype=riscv64
   ./build.sh sysroot runtimes native` in toolchain/clang. stage-dist
   refuses a toolchain older than libap.a or compiled over other APE headers
   (comments do not count; `sys/src/build/lib/apeheaders.py`). The board's kernels (`9vf`, its plan9.ini kernels) come from
   `TREE` as well; branch `riscv` (`tree-riscv`) holds only what is not
   merged yet, so a kernel with such a fix is built there the same way.
2. Stage the distribution: `objtype=riscv64 DEV=gcc,rust,go,clang MCP=1
   sys/src/build/host/guest/stage-dist.sh $CACHE/hw/vf2dist` in `TREE`, and
   serve it: `$CLI_DIR/ufs -root=$CACHE/hw/vf2dist -addr=:5661`.
3. The network root for the installer: `objtype=riscv64
   sys/src/build/host/guest/gen-ufs-root.sh $CACHE/hw/vf2root $CACHE/hw/vf2extra`
   (the extra dir holds `rc/bin/mkvfroot`), served on :5660.
4. `vf2load.py` with `INI=plan9-net.ini` (the network root) and
   `TYPE='rc /rc/bin/mkvfroot tcp!HOST!5661'`: it keeps partitions 1-3
   (StarFive's slots and the FAT boot partition), makes partition 4 a Plan 9
   partition over the rest, preps nvram and fs, reams gefs and fills it with
   disk/mkfs from the distribution's protos.
   After the copy it configures the machine as 9front's installer does:
   `sys=vf2` with the MACs of both ports in `/lib/ndb/local`,
   `/cfg/vf2/cpurc` and `termrc` binding `#l1` (the namespace binds only
   `#l0`) and running `/cfg/vf2/mcprc` (the MCP server, once
   `/cfg/vf2/mcptoken` is put in by hand), and the FAT partition's
   plan9.ini (`service=terminal`, `user=glenda`,
   `nobootprompt=local!/dev/sdM0/fs -A`, `nvram=#S/sdM0/nvram`,
   `sysname=vf2`, `*watchdog=60`, `*vout=dvi`, `*fbmem=8388608`): the
   board boots to rio on the HDMI screen, the serial line in riostart's
   console window. `mkvfroot -c` makes a cpu server without the screen
   instead. It takes about 22 minutes (the card writes 2-3 MB/s).
5. The kernel onto the FAT partition: at u-boot, `tftpboot 0x60000000 9vf.u`
   and `fatwrite mmc 1:3 0x60000000 9vf.u ${filesize}` (vf2load.py's `BEFORE=`
   does it). Then `vf2load.py` without `INI=` boots from the card: it loads
   the card's plan9.ini.

Kernels later, from the running system: `hget` the image, then `dossrv`,
`mount -c /srv/dos /n/dos '#S/sdM0/dos'`, copy it there (a test kernel as
`9vftest.u`, booted once by `CARD=1 vf2load.py ... 9vftest.u`; the new
`9vf.u` once it passed, the old one kept under another name). The FAT
partition is small: keep at most four kernel images on it, check its free
space against the image's size before each copy, and `cmp` the copy before
any reboot. A copy into a full partition failed with an I/O error at its end
and left a truncated `9vf.u` (2026-12-01; caught by the `cmp`).

gefs runs with a 256 MB cache (`-m`) and is synced every minute during the
copy: with its default (a quarter of the RAM) most of the copy waits in
memory for the last sync. The first installs hung in a gefs deadlock that
the slow card exposed (a ctl write blocked on the full admin channel while
holding the mutator's lock; fixed on gcc, 31eb2506c).

## The card image from the host

`ROOTFS=1 sys/src/build/host/hw/mksd-vf.sh FILE` makes the whole card as a 3770 MB image file
(an amd64 guest: `guest/mkdisk.sh MACHINE=vf`; the riscv64 build and `guest/build-boot.sh`
first). Its partitions are StarFive's, to the sector (`hw/vf2-layout.sh`, shared with the boot
image): 1 and 2 empty, 3 the FAT with `vf2_uEnv.txt`, `boot.scr`, `plan9.ini` and `9vf.u`, 4 Plan 9
with nvram and a gefs root from `stage-dist.sh`'s riscv64 tree; on a larger card gefs grows to the
partition. Until 2026-12-02 the image's FAT was partition 2 (9front's `disk/fdisk` counts in
cylinders), so it never booted.

Both installers, this image and the board's `mkvfroot`, write the same plan9.ini,
`/sys/src/boot/vf/plan9.ini` (a terminal with rio on HDMI, the watchdog, the card by dma), plus
`nobootprompt=local!/dev/sdM0/fs -A`; `mkvfroot -c` drops the terminal's lines for `service=cpu`.

Checked 2026-12-02 (cache/riscv/9space-vf2-full.img, md5 beside it): the table, the FAT's
files, `9vf.u` equal to the build's; in a riscv64 virt guest its gefs mounts, all 729 riscv64
binaries equal the staging, rc from it runs, the gefs check is ok. Written to a card it replaces
the board's root: only on the user's word.

Writing it to the card, from the board booted over the network root (the card's root not
mounted; the steps run in an rc there):
(a network root booted with `service=cpu` has no host owner when factotum's authid was left empty:
`echo -n glenda >/dev/hostowner` before mounting the card's gefs, which runs with `-A`)

1. On the host, the card's MBR with partition 4 to the card's end (the image's ends at 3.7 GB):
   `sys/src/build/host/hw/vf2-mbr.sh SECTORS mbr.bin`, SECTORS the card's (`geometry` in
   `#S/sdM0/ctl`; this card's 499744768). Serve the image and `mbr.bin` (e.g. `python3 -m
   http.server`).
2. `hget http://HOST:PORT/9space-vf2-full.img | dd -of '#S/sdM0/data' -bs 65536 -trunc 0`, then
   `hget http://HOST:PORT/mbr.bin | dd -of '#S/sdM0/data' -bs 512 -count 1 -trunc 0`.
3. `d='#S/sdM0'; disk/fdisk -p $d/data >$d/ctl; disk/prep -p $d/plan9 >$d/ctl`, then grow fs:
   `echo delpart fs >$d/ctl; {echo d fs; echo 'a fs 3 $'; echo w; echo q} | disk/prep $d/plan9;
   disk/prep -p $d/plan9 >$d/ctl` (nvram, sectors 2-3, stays).
4. Zero the fs partition's last 1 MB, then `gefs -g -f $d/fs` (the file system unmounted, gefs(4)): it
   adds arenas up to the partition's end. gefs reads a second superblock from the partition's last
   block before it writes one there; on a card the grown area holds the old installation's data, and
   gefs -g stopped with `load fs: invalid block type 134` (2026-12-02; a gefs bug for the upstream
   series). So first: `n=` the fs partition's length in 16 KB blocks (its sectors / 32), then
   `dd -if /dev/zero -of $d/fs -bs 16384 -oseek $n-64 -count 64 -trunc 0` (here n = 15608831).
5. Boot from the card; put back `/cfg/vf2` and the token from the backup below, and `ndb` the
   board's ethernet addresses as mkvfroot writes them (`sys=vf2 ether=…`).

Done 2026-12-02 on the board's card: the image's md5 before and after the write equal, gefs at
238 GiB, its check ok; first boot at 1500 MHz with dma, rio, the network, MCP. Three things the
image lacked were added by hand and are to come from the image itself: `sysname=vf2` in plan9.ini
(for `/cfg/vf2`'s termrc: port 1, MCP), `9front-mcp` with `/sys/lib/mcp/deny`, and Go
(`/riscv64/go`, from the earlier staging, compared file by file); gcc was in the image. C (APE
and native) and Go hello programs build and run on the board.

Tried 2026-12-02 on an 8 GB copy of the image in a riscv64 virt guest: nvram, the FAT and the
first sectors unchanged, gefs grew from 3.56 to 7.87 GiB, its check and sampled files right,
after a remount too.

Before replacing the card's root, a backup (2026-12-02, `cache/riscv/card-backup-20261202`, not
in git, readable by the user only): the FAT partition (all kernels and ini files), the plan9
partition's first sectors (its table and nvram), and a tar of `/cfg/vf2` and `/usr/glenda`
(which holds the board's mcptoken); their md5s in `MD5`. The way back: `mkvfroot` from the
network root (above, about 22 minutes) or this image, then the tar's `/cfg/vf2` and home
directory, and the FAT's kernels; the gefs data beyond those is not in the backup.

## State (2026-12-01)

| Part | State |
|---|---|
| boot (SBI, Sv39, 4 harts; the S7 left out), 8 GB (`fdt memory` in boot2) | works |
| uart0 console, in and out (DesignWare busy detect; U-Boot's Linux `bootargs` cleared) | works |
| PLIC, timer | works |
| reboot, reset after a panic (the JH7110 watchdog: OpenSBI's reset does nothing) | works |
| `*watchdog=N`: the board resets itself when a kernel hangs (plan9.ini(8)) | works; used for every test kernel |
| Ethernet ×2 (`etherdwmac.c`, YT8531): clocks and resets on, MACs from the device tree | works: 1000 Mbps, DHCP, on ETH0 (2026-12-01: hget 6 MB in 0.33 s); ETH1's link flapped on 2026-11-30, u-boot's as well; with the cable moved there on 2026-12-01 it works. The tx clock comes from rmii_rtx at every speed, as the board's device tree says (riscv 2e9ef4a10): both ports send at 100 and 1000 Mbps (2026-12-01). Both ports are in ndb, with a cable or not (a cableless port once stopped termrc: `/net/arp` never ended, gcc 86a842bcc) |
| root over the network (host: `gen-ufs-root.sh` for riscv64 and ufs; `vf2load.py INI=`) | works: init, termrc, rc |
| SD card, eMMC (`sddwmmc.c`; 25 MHz with programmed i/o; `*dwmmcdma=rw`: the internal dma and 50 MHz, plan9.ini(8)) | works: the local root (gefs on partition 4); reads 18 MB/s with dma (10 without); the installer (mkvfroot) and the card's plan9.ini set `*dwmmcdma=rw` since 2026-12-02, deleting the line turns it off (the card keeps `plan9pio.ini` without it). Before the dma went onto the root (2026-12-02) a gefs snapshot `predma-20261202` was taken: it mounts by its label (`mount /srv/gefs /n/predma predma-20261202`, gefs(4)) to copy back what a fault damaged, or becomes a new branch by `echo 'fork predma-20261202 main2' >/adm/ctl` (gefs(8)). It may go (`delsnap predma-20261202`) after a week of use with dma without a fault, from 2026-12-09 |
| userland at `-O2` with -fno-strict-aliasing, -fwrapv, -fno-delete-null-pointer-checks | works: QEMU boot 12/12, guest 344/344; on the board under load |
| PCI Express, both ports (`pcivf.c`, PLDA root ports) | works: port 0 the VL805, port 1 the M.2 slot |
| NVMe on port 1 (`sdnvme`; the drive is read only for us, never written) | works: read ~163 MB/s |
| USB by the VL805 (`usbxhcipci`; the 64 KB TRB rule, SuperSpeed MaxBurst) | works: hubs, sticks |
| HDMI (`vout.c`: DC8200 output 0, the HDMI TX and PHY; `*fbmem=`, `*vout=`, `*voutmode=`, plan9.ini(8)) | 1920x1080 on an HDMI monitor, 1280x1024 in DVI mode on a DVI monitor; the mode from the monitor's EDID; the kernel's console and devdraw (`screen.c`), rio at boot (2026-12-01, seen on the monitor); the mode follows the monitor: a monitor that comes is read by its EDID and the screen changes size, rio follows (riscv 3f996dc81, bef474780; a monitor that keeps hot-plug low, as an ASUS VY279HGR does, is found by an EDID read every 3 s); the transmitter goes off when the screen blanks (`blanktime` in mouse(3), off by default as in 9front) |
| hardware random numbers (the JH7110's TRNG, for random.c's hwrandbuf) | works |
| temperature (the JH7110's sensor as `#P/cputemp`, arch(3)) | works: 57 °C at idle |
| Audio jack (audio(3), `#A`): the PWM-DAC by the AXI DMA controller (`audiovf.c`, `dwaxidma.c`, from a clean-room specification), 8–48 kHz, volume in software; the rate from the boot loader's audio clock, never changed (594 MHz on the board: 44100 → 43779, 48000 → 48339; more than 1 % refused) | works (2026-12-03, riscv 939463459, 16d494f44): left and right on their sides, 44.1 and 48 kHz, a sweep without gaps; 5 s in 5.00 s |
| I²C (i2c(3), DesignWare: `i2cdw.c`): `i2c5` the PMIC's (the kernel's), `i2c2` the DSI connector's; not enumerated | both attach (2026-12-03, riscv 4380e9264); nothing wired to i2c2 |
| power off (`#P/pmctl`, arch(3): `fshalt` → `scram` sets the AXP15060's power-disable bit) | works (2026-12-03): fshalt turned the board off (LEDs out), and it came up again from cold with the power switch |
| GPIO, the 40-pin header among them (`#γ`, gpio(3): `gpiovf.c`, `jh7110pin.c`; pins of the device tree's groups and the peripherals' are refused) | the header's 60 and 61 are taken (2026-12-03); levels read 0 even on a driven pin, open; interrupts by edge or level (the controller's interrupt from the device tree) |
| USB keyboard and mouse (behind the VL805's hub) | works. kbmap: set it with `kbmap=` in plan9.ini or in a rio window other than the serial console's (that window runs its own kbdfs, as in 9front) |
| no battery-backed clock on the board (the time comes from NTP: termrc runs timesync -n without `#r/rtc`); the SoC's own USB 2.0; HDMI mode (`*vout=hdmi`); modes beyond the table's three (1920x1080, 1280x720, 1280x1024); cpu frequency: 1000 MHz as u-boot sets it (measured, `#P/cputype`); with `*vfopp=1` (off by default, riscv 88d8b26de, 9f7fea370) the device tree's operating points by load (pll0 1500, vdd_cpu by the AXP15060 on i2c5): 1500 MHz at 1.04V when busy, 375 MHz at 0.8V when idle (riscv 48b33b214), and 1500 MHz at once on mouse input until 3 s after it (a window drag lagged at 375 MHz), 375 MHz at 85 °C: tried, 67–69 °C under mixed load, 77 °C after ten minutes of full load at 1500; the installers' plan9.ini sets it | open |

## Order

Each step ends with a test on the board and a commit on `riscv`.

1. **Network** (done 2026-11-28). MAC addresses from the device tree (`local-mac-address`, which
   U-Boot fills from its `ethaddr`/`eth1addr` at `bootm`); packets in and out;
   DHCP (ip/ipconfig); root over the network from the host (ufs/9P, as
   `dist/bin/pxe` serves the PCs). Gives a full 9space userland on the board
   early, before any local disk.
2. **Reset** (done 2026-11-28). `reboot` and a panic reset the board: SBI's system reset if it
   works, else the JH7110 watchdog (NetBSD `jh7110_wdt.c`).
3. **SD card** (done 2026-11-28: the root on partition 4). `sddwmmc.c` on the card (read, write on partition 4 only),
   then a 9front file system there (gefs or hjfs) as the local root; the
   card's layout made by `mksd-vf.sh` (p1/p2 StarFive's, p3 FAT boot, p4 the
   root).
4. **Clocks, resets, pins** (done 2026-12-03: `jh7110crg.c`, `jh7110pin.c`'s `jhpinmux`; riscv 234a459d3, tried on the board: all blocks, the HDMI picture seen, a USB stick read and written, the mouse unplugged and plugged in again) (syscrg, aoncrg, stgcrg; sys/aon iomux): a small
   driver for what the next steps need, instead of relying on U-Boot's state
   (NetBSD `jh7110_clkc.c`, `jh7110_pinctrl.c`).
5. **PCIe** (done 2026-11-29: both ports, NVMe read only) (PLDA XpressRICH, two ports; NetBSD `jh7110_pcie.c`,
   `jh7110_pciephy.c`, OpenBSD `stfpcie.c`): port 0 carries the VL805 USB 3
   controller, port 1 the M.2 slot (the SSD: only enumerated, never written).
6. **USB** (xHCI on the VL805 done 2026-11-28; the 64 KB TRB rule and
   SuperSpeed MaxBurst 2026-11-29). xHCI on the VL805 (9front's `usbxhci`) for keyboard, mouse,
   sticks; then the SoC's own USB 2.0 (Cadence, NetBSD `jh71x0_usb.c`).
7. **Display** (a test pattern 2026-11-29: `vout.c`, 1920x1080 HDMI and
   1280x1024 DVI; next the console and devdraw on the frame buffer, then
   rio, wsys and ui). Written in a clean room: one agent read the sources
   and wrote a specification, another wrote the driver from it alone; an
   agent that has read Linux's display code does not touch `vout.c` or the
   screen driver. HDMI: the DC8200 display controller and the Innosilicon HDMI
   transmitter, a frame buffer for devdraw (software rendering; the IMG BXE
   GPU is out of reach). Then wsys and ui as on the other machines.
   Found 2026-11-29 (read only, nothing flashed):
   - **u-boot gives no picture to take over.** The board's u-boot (2021.10,
     StarFive) has an HDMI video driver (dc8200, `inno_hdmi_starfive`), but
     neither monitor tried showed anything, not even u-boot's own text with
     `setenv stdout serial,vidconsole`: a 1280x1024 DVI monitor (u-boot's
     `bdinfo`: 1920x1080x32) and a 1920x1080 HDMI monitor (`bdinfo`: "FB size
     = 0x0x32", no mode set) both stayed at "no signal". u-boot also hands
     over no framebuffer: no `simple-framebuffer` node in the device tree it
     passes (`/chosen` has only `stdout-path`), no video or splash setting,
     and it removes its devices at `bootm`. Leaving stdout on the vidconsole
     across `bootm` makes u-boot loop on "Unhandled exception: Load access
     fault" (power cycle).
   - **So 9space needs its own driver**, and the facts for it are the open
     question. The device tree gives the blocks, clocks and resets:
     `dc8200@29400000` (`starfive,sf-dc8200`; reg 0x100 at 0x29400000 and
     0x2000 at 0x29400800; 12 clocks, 5 resets) and `hdmi@29590000`
     (`starfive,inno-hdmi`, 0x4000; clocks sysclk, mclk, bclk; reset hdmi_tx).
     StarFive's public documentation (copyright StarFive, "All rights
     reserved", no licence grant) has register maps only for the glue around
     them:
     - [DOM VOUT CRG](https://doc-en.rvspace.org/JH7110/TRM/JH7110_TRM/dom_vout_crg.html):
       the clock gates (dc8200 axi/core/ahb/pix0/pix1, hdmi_tx mclk/bclk/sys,
       ...) and resets (offsets 0x0-0x4c; the page has inconsistencies, e.g.
       0x38 named twice);
     - [DOM VOUT SYSCON](https://doc-en.rvspace.org/JH7110/TRM/JH7110_TRM/dom_vout_syscon.html):
       the dc8200 panel and DP/DPI select, HDMI data mapping.
     There is no register map for the DC8200 or for the HDMI TX and its
     PHY/PLL, and no 1080p initialisation sequence. Their documents
     ("DC8200 ... Exposed Accessible Registers (STF Edition)", "INNO HDMI2.0
     TRANSMITTER ... Datasheet") are available from StarFive on request only
     ([Display: more information](https://doc-en.rvspace.org/JH7110/TRM/JH7110_TRM/detail_info_display.html);
     the [TRM](https://doc-en.rvspace.org/JH7110/PDF/JH7110_TRM_StarFive_Preliminary_V2.pdf)'s
     Display Subsystem lists only VOUT CRG, VOUT SYSCON and MIPITX APBIF
     under Control Registers). No BSD has a driver for either block. What
     else exists is GPL (Linux's and StarFive's drivers, u-boot's) or, for
     the [jh71xx-pac](https://codeberg.org/weathered-steel/jh71xx-pac) crate,
     GPLv3 by its commit history (unverified) and made from the TRM. The user
     decided (2026-11-29) on the clean room above: the specification
     (`cache/drafts/hdmi-spec/spec.md`, outside git) holds the facts, the
     driver is written from it only.
8. **The rest.** I2C and the AXP15060 PMIC (power off, CPU voltage), GPIO,
   temperature sensor (`jh71x0_temp.c`), random number generator
   (`jh7110_trng.c`) for /dev/random, CPU frequency. No RTC on the board: time
   from the network (timesync).
9. **Distribution.** A riscv64 9space image for the card (`mksd-vf.sh` makes
   the whole card), the wiki page for the board, `check` stages for it.
