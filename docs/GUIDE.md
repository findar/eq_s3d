# Testing an export on a local EQEmu server

This guide walks you through setting up an EQEmu server on a Windows machine, pointing a RoF2
client at it, and loading a generated zone into it. It serves
[P-3 Usable in RoF2 and EQEmu](pillars/P-3-rof2-eqemu/PLAN.md). All of it was first done by hand
on 2026-11-28. eq_s3d doesn't do any of it for you
([ZG-Req-31](umbrella/requirements.md#requirement-31-file-system-confinement)).

The paths below are the ones used then. Change them to suit, but keep the server and the test
client outside the EQ install that `EQ_PATH` points at.

| What | Where |
|---|---|
| Server | `F:\emu\server` |
| Test client (a copy of RoF2) | `F:\emu\rof2_client` |
| Stock files moved aside | `F:\emu\backups\<short>-stock` |
| EQ install (`EQ_PATH`): eq_s3d never writes into it; its stock-zone tools read it | `F:\everquest_rof2` |

## 1. Install the server

The native Windows installer doesn't need WSL, Docker or BIOS virtualization. Akk-Stack (Docker)
also works, but it needs all three.

1. Download `eqemu-server-installer-windows-amd64.exe` from the
   [`EQEmu/spire` releases](https://github.com/EQEmu/spire/releases/latest). The older
   `eqemu-install.bat` and every `github.com/Akkadius/...` link are dead: those repos moved to
   the `EQEmu` and `EQEmuTools` organisations.
2. Put it in an empty folder and run it as administrator. At "Server Installation Path", type
   the server folder (`F:\emu\server`). Accept the other defaults, and leave "Compile binaries"
   at N. MariaDB and Strawberry Perl install to C: whatever you choose.
3. When it finishes, sign out of Windows and back in (or reboot) before you start the server.
   The installer adds Perl to the system PATH, and programs that are already running don't see
   the change. If Spire starts with the old PATH, every zone server dies at once with
   `0xC0000135` (`perl524.dll` not found). World and the login server still run, and Spire keeps
   relaunching the zones, so it looks like the server is restarting over and over.

## 2. Start it

- Manage the server from the Spire web app (`http://localhost:3007`; the admin password is in
  `install_config.yaml`). Under **Power**, tick the **login server**, then click Start. The
  setting behind that box is `web-admin.launcher.runLoginserver` in `eqemu_config.json`.
- Start the server from Spire's Power menu or from `server_start.bat`, never both. Two launchers
  start two world servers, and they fight over port 9001.
- You can ignore "Worldserver Account / Password INVALID" from `login.eqemulator.net` in the
  world log. The config also lists the public login servers, and a local server isn't
  registered with them.
- Ports once it's up: login 5998 and 5999 (UDP), world 9000 and 9001, zones 7000 and up, Spire
  3007, MariaDB 3306.

## 3. Point a client at it

1. Copy a RoF2 install to `F:\emu\rof2_client`. An export replaces stock zone files, so never
   test in your only install.
2. In the copy, set `eqhost.txt` to:

   ```
   [LoginServer]
   Host=127.0.0.1:5999
   ```

3. Log in with any name and password. `login.json` has `auto_create_accounts` on, so the account
   is made for you.
4. Make the account a GM: in the `peq` database, set `status = 255` in the `account` table for
   your account. It takes effect the next time you log in.

## 4. Load a generated zone

The client's list of zones is fixed, so a build goes in under the short name of a zone that
already exists (a Takeover, [P-3-Req-1](pillars/P-3-rof2-eqemu/PLAN.md#p-3-req-1)). The default
is `arena`.

1. Generate a build, in the web UI or with `python main.py generate ...`. The web UI saves it
   under `output/web/<build>/v<n>/`, the command line under `output/<build>/v1/`. The command
   line takes `--dungeon-race` too, like the page's Race control.
2. Export it:

   ```
   python main.py export output/web/<build>/v1 --shortname arena
   ```

3. Follow the `INSTALL.txt` in the build's `export/arena/` folder. It names every stock file to
   move aside, in the client and in the server's `maps` folder, and says how to apply
   `arena.sql`. Keep the stock files and a dump of the `zone` and `doors` rows: putting them back
   is how you undo it.
4. Restart the server, or type `#reload zone arena` and `#reload doors` in game. Doors load only
   when a zone starts or on `#reload doors`. `arena` is a static zone, so a running one keeps the
   old map until it restarts.
5. In game, type `#zone arena`. The client log `Logs\dbg.txt` should say `Loaded arena.EQG.`

To swap in a newer export, repeat steps 2 to 4. You only need to move the stock files aside once.

## 5. Useful GM commands

| Command | Does |
|---|---|
| `#zone <short>` | Go to a zone's safe point. It's the only way in or out of a Takeover: it has no zone lines, and the stock zone's `zone_points` rows don't fit the new ground |
| `#loc` | Your position, printed y first. The server's x is the build's y and its y the build's x (step 420); z is the build's own |
| `#goto <x> <y> <z>` | Jump to a point, in the server's x and y (the build's y, then its x). Aim about 5 u above the ground |
| `#reload zone <short>` | Re-read the zone row after SQL changes (not its doors) |
| `#reload doors` | Re-read the `doors` rows; a running zone loads doors only at start or on this |
| `#gmspeed on` (or `#set gm_speed on`) | Run fast |
| `#flymode 1` | Fly, to look over the terrain |
| `#help <text>` | Find a command; names vary between EQEmu versions |

Turn GM speed off when you check walkability: at speed you skip over the seams you're looking for.

## 6. When it goes wrong

| Symptom | Cause | Fix |
|---|---|---|
| "Could not be reached" at login | The login server is off, or `eqhost.txt` points elsewhere | Tick the login server in Spire; check `eqhost.txt` |
| Server keeps restarting; no zones | Spire started before Perl was on the PATH | Sign out and back in, then start Spire again |
| You fall through the world on arrival | The safe point is on the ground | Exports since 2026-11-28 lift an outdoor safe point 5 u. For an older export, raise `safe_z` |
| Terrain draws, but no trees, huts or props | A `.zon` written as version 2 | Fixed 2026-11-28: eq_s3d writes version 1. Export again |
| Client crashes on the way in, then on every login | Something in the zone, and the character is saved in it | While the character is logged out, set its `character_data` `zone_id`, `x`, `y`, `z` to another zone's safe point (Plane of Knowledge: 202, -285, -148, -155) |

## Known gaps

- eq_s3d writes no server maps (`maps/base`, `nav`, `water`;
  [P-3-6](pillars/P-3-rof2-eqemu/OPEN.md#p-3-6)). With the stock ones moved aside, NPCs have no
  line of sight or pathing in the zone.
- Doors aren't proven in the client yet. [Step 420](pillars/P-3-rof2-eqemu/slices/S-420-server-axes/tasks.md)'s try showed no door
  ([P-3-33](pillars/P-3-rof2-eqemu/OPEN.md#p-3-33), since fixed by
  [step 423](pillars/P-3-rof2-eqemu/slices/S-423-own-door-model/tasks.md)). Step 462 closed on the
  earlier client loads, so the generator's own doors still haven't been seen in the client; its
  exports wait under `output/client_proof/` for a later load
  ([step 462 archive](pillars/P-9-engineering/slices/S-462-client-proof/archive.md)).
- The generator's compass may not match EQ's. Nobody has checked a dungeon whose entrance the
  generator puts on the south side against the in-game compass yet.
