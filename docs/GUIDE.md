# Testing an export on a local EQEmu server

How to stand up an EQEmu server on this Windows machine, point a RoF2 client at it, and load a
generated zone into it. It serves [P-3 Usable in RoF2 and EQEmu](pillars/P-3-rof2-eqemu/PLAN.md).
Everything here was done by hand on 2026-11-28; nothing in eq_s3d does it for you
([ZG-Req-31](umbrella/requirements.md#requirement-31-file-system-confinement)).

Paths are the ones used then. Change them to suit, but keep the server and the test client out
of the EQ install that `EQ_PATH` points at.

| What | Where |
|---|---|
| Server | `F:\emu\server` |
| Test client (a copy of RoF2) | `F:\emu\rof2_client` |
| Stock files moved aside | `F:\emu\backups\<short>-stock` |
| EQ install eq_s3d reads | `F:\everquest_rof2` (`EQ_PATH`) |

## 1. Install the server

The native Windows installer needs no WSL, Docker or BIOS virtualization. Akk-Stack (Docker)
also works, but needs all three.

1. The installer is `eqemu-server-installer-windows-amd64.exe` in the
   [`EQEmu/spire` releases](https://github.com/EQEmu/spire/releases/latest). The older
   `eqemu-install.bat` and every `github.com/Akkadius/...` link are dead: those repos moved to
   the `EQEmu` and `EQEmuTools` organisations.
2. Put it in an empty folder and run it as administrator. At "Server Installation Path", type
   the server folder (`F:\emu\server`). Accept the other defaults. Leave "Compile binaries" at
   N. MariaDB and Strawberry Perl install to C: whatever you choose.
3. When it finishes, **sign out of Windows and back in** (or reboot) before starting the
   server. The installer adds Perl to the system PATH, and programs already running don't
   see the change. If Spire starts with the old PATH, every zone server dies at once with
   `0xC0000135` (`perl524.dll` not found). World and the login server still run, and Spire
   keeps relaunching the zones, which looks like the server restarting over and over.

## 2. Start it

- Manage the server from the Spire web app (`http://localhost:3007`; the admin password is in
  `install_config.yaml`). Under **Power**, tick the **login server**, then click Start. The
  setting is `web-admin.launcher.runLoginserver` in `eqemu_config.json`.
- Use either Spire's Power menu or `server_start.bat`, never both. Two launchers start two
  world servers, which fight over port 9001.
- "Worldserver Account / Password INVALID" from `login.eqemulator.net` in the world log is
  harmless: the config also lists the public login servers, and a local server isn't
  registered with them.
- Ports when it's up: login 5998/5999 (UDP), world 9000/9001, zones 7000 and up, Spire 3007,
  MariaDB 3306.

## 3. Point a client at it

1. Copy a RoF2 install to `F:\emu\rof2_client`. Exports replace stock zone files, so never
   test in your only install.
2. In the copy, `eqhost.txt`:

   ```
   [LoginServer]
   Host=127.0.0.1:5999
   ```

3. Log in with any name and password: `login.json` has `auto_create_accounts` on.
4. Make the account a GM. In the `peq` database, set `status = 255` in the `account` table for
   your account. It takes effect at the next login.

## 4. Load a generated zone

The client's zone list is fixed, so a build goes in under an existing short name (a Takeover,
[P-3-Req-1](pillars/P-3-rof2-eqemu/PLAN.md#p-3-req-1)). `arena` is the default target.

1. Generate a build (the web UI, or `python main.py generate ...`). The command line has no
   dungeon-race option; use the web UI for that.
2. Export it:

   ```
   python main.py export output/web/<build>/v1 --shortname arena
   ```

3. Follow the `INSTALL.txt` in `export/arena/`. It names every stock file to move aside in the
   client and in the server's `maps` folder, and how to apply `arena.sql`. Keep the stock
   files and a dump of the `zone` and `doors` rows. Putting them back is the undo.
4. Restart the server, or type `#reload zone arena` and `#reload doors` in game (doors load
   only when a zone starts or on `#reload doors`). `arena` is a static zone, so a
   running one keeps the old map until it restarts.
5. In game, `#zone arena`. The client log `Logs\dbg.txt` should say `Loaded arena.EQG.`

To swap in a newer export, repeat steps 2 to 4. The stock files only need moving aside once.

## 5. Useful GM commands

| Command | Does |
|---|---|
| `#zone <short>` | Go to a zone's safe point. The only way in or out of a Takeover: it has no zone lines, and the stock zone's `zone_points` rows don't fit the new ground |
| `#loc` | Your position, printed y first. The server's x is the build's y and its y the build's x (step 420); z is the build's own |
| `#goto <x> <y> <z>` | Jump to a point, in the server's x and y (the build's y, then its x). Aim about 5 above the ground |
| `#reload zone <short>` | Re-read the zone row after SQL changes (not its doors) |
| `#reload doors` | Re-read the `doors` rows; a running zone loads doors only at start or on this |
| `#gmspeed on` (or `#set gm_speed on`) | Run fast |
| `#flymode 1` | Fly, to look over the terrain |
| `#help <text>` | Find a command; names vary between EQEmu versions |

Turn GM speed off when checking walkability: at speed you skip the seams you're looking for.

## 6. When it goes wrong

| Symptom | Cause | Fix |
|---|---|---|
| "Could not be reached" at login | Login server off, or `eqhost.txt` points elsewhere | Tick the login server in Spire; check `eqhost.txt` |
| Server keeps restarting; no zones | Spire started before Perl was on the PATH | Sign out and back in, then start Spire again |
| You fall through the world on arrival | The safe point is on the ground | Exports since 2026-11-28 lift an outdoor safe point 5 units. For an older one, raise `safe_z` |
| Terrain draws, no trees, huts or props | A `.zon` written as version 2 | Fixed 2026-11-28: eq_s3d writes version 1. Export again |
| Client crashes on the way in, then on every login | Something in the zone. The character is saved in it | While it's logged out, set its `character_data` `zone_id`, `x`, `y`, `z` to another zone's safe point (Plane of Knowledge: 202, -285, -148, -155) |

## Known gaps

- eq_s3d writes no server maps (`maps/base`, `nav`, `water`;
  [P-3-6](pillars/P-3-rof2-eqemu/OPEN.md#p-3-6)). With the stock ones moved aside, NPCs have no
  line of sight or pathing in the zone.
- Doors haven't been checked in the client yet: the builds tested had no locks.
- The generator's compass may not match EQ's. A dungeon whose entrance it puts on the south
  side hasn't been checked against the in-game compass.
