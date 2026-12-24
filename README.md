# Metal Gear Solid Integral: native port for Symbian S60v3 and Nokia E6

Metal Gear Solid Integral (PlayStation, Japan 1999) running **natively on Symbian S60 3rd Edition phones**. This is not an emulator: the game's code, from the [mgs_reversing](https://github.com/FoxdieTeam/mgs_reversing) decompilation, is compiled for the phone's ARM11 processor, and the PlayStation's graphics, geometry, sound, film, disc and memory card parts are replaced by code written for the phone.

| Build | Phone | Screen |
|---|---|---|
| `MGSIntegral_S60v3.sisx` | Nokia E72 and other S60 3rd Edition phones | 320x240 |
| `MGSIntegral_E6_640x480.sisx` | Nokia E6 (Symbian^3) | 320x240 picture, enlarged to the full 640x480 screen by the graphics chip; touch launcher |

**No game data is included**, and no ready-made .sisx. You need your own discs: Disc 1 (SLPM-86247) and Disc 2 (SLPM-86248), as `.bin` files of 2352 byte sectors.

## Features
- Software renderer in whole-number and ARM assembler code: no graphics chip or float unit needed on the E72
- Films, codec, music and sound effects; the change to disc 2 happens by itself
- 3D resolution 320x240, 256x192, 192x144, 160x120 or AUTO: only the 3D part gets smaller, text, menus and radar stay sharp. AUTO follows the load
- Frame Skip: when the phone is late, pictures are left out and the game keeps its speed
- The game's own saves, in a memory card file as PS1 emulators use it (`card1.mcr`), and save states in 3 slots
- Cheats, in the launcher and while playing: health, ammo, oxygen, all weapons, all items, enemies do not see you, radar always on
- Launcher: 3D resolution, frame skip, dithering, volume, FPS display, cheats, key settings

## State
Version 1.0. **The last chapter cannot be played yet**: the fight on top of Metal Gear, the escape tunnel and the jeep chase (stages s18a, s19a, s19b and parts of d18a) are not decompiled, or only in part.

The last build with a log from a phone is 0.5, on a Nokia E72 at its normal clock: mostly 28 to 30 fps at the heliport with 3D at 256x192 and dithering off, with dips to 25. What came after it (codec picture at reduced sizes, music that slowed down under load, cheats while playing) has been tested on a PC build and in an ARM11 emulator. The E6 build has not been tried on a phone.

On the PC, 92 stages were run with random keys without a crash. The game has not been played through from start to end.

## Install
1. Make the folder `Data\mgs` on the memory card (`E:\Data\mgs`) and copy both `.bin` files into it. Any file names will do; the `.cue` files are not needed
2. Install the .sisx that fits the phone
3. Open "Metal Gear Solid" and choose PLAY GAME

A save state only fits the program version that made it; saves made by codec (140.96) stay valid. If something goes wrong, `log.txt` and `crash.txt` in `Data\mgs` tell where.

## Keys (all can be changed in the launcher)
| Key | Action |
|---|---|
| D-pad | walk, menus |
| S or OK | punch, accept (Circle) |
| A or 0 | crawl, cancel, skip scene (X) |
| D | weapon, choke (Square) |
| E | first person view (Triangle) |
| R (hold) | choose weapon (R2) |
| W (hold) | choose item (L2) |
| Q / T | item / weapon on and off (L1 / R1) |
| Right soft key or C | codec (Select) |
| Left soft key, P or Enter | pause (Start) |
| Space or # | save states and cheats |
| Call or H | FPS display |
| Volume keys | volume |
| Backspace | leave the game |

On the E6, C or space is the codec, and F or # opens save states and cheats. Integral uses Circle for yes and X for no.

## Build
The folders lie side by side, with the two disc images (names ending in `(Disc 1).bin` and `(Disc 2).bin`) in the same parent folder:

```
mgs/  decomp/  psyq_sdk/  port/ (this repository)  ... (Disc 1).bin  ... (Disc 2).bin
```

1. `git clone https://github.com/FoxdieTeam/mgs_reversing decomp` (made with commit 1b05943) and `git clone https://github.com/FoxdieTeam/psyq_sdk` (commit 1c71824). Both stay untouched: `tools/patches.py` holds every change, the changed copy goes to `build/gsrc`
2. In `port`: `bash pc/mk2.sh` builds the PC test program `build/mgspc`
3. `mkdir -p build/art && bash pc/go.sh pc/codec.txt build/art` takes a picture of the codec screen, and `python3 tools/icon.py build/art/s02620.ppm` cuts the icon from it (it is the game's art: do not publish it). `python3 tools/art.py` draws the launcher pictures
4. Put `SIGNKEY=<path of your .cer/.key without extension>` in `local.env`
5. `./build_symbian.sh` makes `dist/MGSIntegral_S60v3.sisx`, `./build_symbian.sh e6` makes `dist/MGSIntegral_E6_640x480.sisx`

Tools: Linux, GnuPoc with GCCE and the S60 3.2 SDK (`~/symbian/env.sh` sets the paths), clang of the Android NDK 28.2 in `~/Android/Sdk/ndk`, Python 3 with Pillow and NumPy, and the Unicorn library for the emulator in `pc/run.c` (its path is in `pc/arm.sh`).

## How it fits together
| Path | Contents |
|---|---|
| `tools/build.py`, `tools/patches.py` | compiles the game's source files, and every change to them |
| `tools/asmc.py`, `tools/objc.py` | turn MIPS assembler in the source and the calculating parts of the libraries into C |
| `tools/link.py` | puts all stages into one program |
| `src/hle.c` | tasks, interrupts, clock, pads, disc, memory card, frame skip, cheats |
| `src/gpu.c` | graphics: display lists, triangles, low-resolution 3D |
| `src/gte.c` | geometry unit |
| `src/spu.c` | sound |
| `src/mdec.c` | films |
| `src/state.c`, `src/popup.c` | save states, their window and the cheats tab |
| `src/show.c` | picture to the screen |
| `symbian/src/main.cpp` | launcher, screen, sound output, keys, log |
| `symbian/src/e6gl.h` | Nokia E6: the graphics chip enlarges the picture |
| `pc/` | test program for Linux and an ARM11 emulator with a time estimate |

Tests: `pc/go.sh SCRIPT OUTDIR [disc]` plays a key script and takes pictures, `pc/sweep.sh OUT DISC BLANKS STAGE...` plays stages with random keys, `pc/arun.sh` runs the phone's code in the emulator. A file `prof.on` in `Data\mgs` switches on a profiler that writes `prof.bin`; `tools/prof.py prof.bin <map file>` shows where the time went.

## License
GPL-3.0 for the code written for this port, see `LICENSE`; other people's parts are listed in `THIRD_PARTY_NOTICES.md`. Metal Gear Solid belongs to Konami. This is an unofficial fan project without any game files, not connected with them.
