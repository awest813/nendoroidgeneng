# Nendoroid Generation (PSP / ULJS-00441) — English Translation Patch

Complete English translation toolchain, script database, and localized UI asset generators for **Nendoroid Generation** (`ULJS-00441`, PlayStation Portable).

> **Note:** This repository contains **only** original translation text, Python tooling, and asset generation scripts. No copyrighted game files, ISOs, or retail assets are included. You must supply your own legally dumped `Nendoroid Generation (Japan).iso` (`ULJS-00441`).

## Features
- **100% Script & Table Translation (`8,113` unique strings)**:
  - All `144` `.mwm` (`MWMS` UTF-16LE) message tables (`4,974` entries: menus, items, weapons, outfits, skills, enemies, missions, battle barks, BGM, staffroll)
  - All `1,681` `.lbn` (Lua 5.1 UTF-8 bytecode) story, sub-mission, battle, and Nendoroid Channel scripts (`3,139` unique strings / `15,170` occurrences)
  - `147` hardcoded UTF-8 strings in decrypted `EBOOT.BIN` (PSP system/save/DLC dialogs, save file metadata, episode titles, character names, dance songs/stages)
- **52 Localized Visual Assets** (generated from your ISO during build):
  - All `15` full-screen battle tutorial cards (`battle/tex/tutorial/tu_*.gim`) + embedded `battle/ana/tu_battle.ana` (GIM 0 & GIM 1 `Next`/`Done`)
  - English **NENDOROID GENERATION** Title Screen Logo & Title Menu (`ti_logo01.ana`)
  - All `5` Story Chapter Title Cards (`mapdata/ana/anita_0000.ana`: *School Rumors*, *Game Tournament*, *Treasure Hunt*, *Cake Making*, *Nendoro World* + *Arc*)
  - Localized Boot-Up Notice Screen (`ti_logo00.ana`) and Data Install UI (`install/mis.ana`)
  - World Map / Intermission area labels (`im/im_command.ana`)
  - Menu/Shop/DLC role, status tab (`Stats`/`Equip`/`Skill`), and mission stamp (`ACTIVE`/`FAILED`) sprites (`menu.ana`, `shop.ana`, `dlc.ana`)
  - Battle HUD, Results, Buff/Debuff, Status Ailment & Game Over popups (`bt_moji.ana`, `result.ana` GIM 0 & 2, `bt_main.ana` GIM 0 & 5, `bt_st_text.ana` GIM 9 & 11, `bt_game_over.ana` with `@ANT` UV patching, `mi_clear.ana`, `fd_menu.ana`)
  - Nendoroid Channel minigame UI, Mood popup, RPS/Look That Way callouts & all 3 Basic Rules cards (`ndch.kpd`: `mg.ana`, `amh.ana` GIM 0/1/2/3, `hja.ana`, `htag.ana`, `nendotti.ana` GIM 3)
  - PSP XMB `ICON0.PNG`, `PIC1.PNG`, all `4` PSP Save/Load icons (`SAVE_ICON.PNG`, `AUTOSAVE_ICON.PNG`, `DANCE_REPLAY_ICON.PNG`, `DANCE_SCREENSHOT_ICON.PNG`), and English `PARAM.SFO` title
- **Native Proportional Font & Tag-Safe Auto-Wrapping**: Uses `pkdata/font_00.kpd::fontlayout_00.flo` metrics with live-calibrated `330 px` dialogue wrapping (`0` broken tags, `0` missing glyphs, `0` >4-line Lua pages, single-line equipment marquee preservation).

## Quick Start
1. Place your unmodified `Nendoroid Generation (Japan).iso` (`ULJS-00441`) in the repository root.
2. *(Optional, for `EBOOT.BIN` boot/save dialogs)* Place your PPSSPP-dumped decrypted `EBOOT.BIN` at `en_patch/base/EBOOT_decrypted.BIN`.
3. Install Python dependencies (`Python 3.10+`):
   ```powershell
   pip install -r requirements.txt
   ```
4. **Windows (One-Click):** Double-click `build_en_iso.bat` — OR run manually:
   ```powershell
   python en_patch/tools/validate_text.py
   python en_patch/build_patch.py
   python en_patch/tools/verify_iso.py
   ```
   *(All 52 localized English UI/tutorial/chapter-title/battle/minigame/save-icon/logo/XMB visual assets are automatically generated from your ISO on first run.)*
5. Boot `Nendoroid Generation (Japan) [EN].iso` in **PPSSPP** or on CFW PSP.
   - **Important:** Do **not** enable in-game "Data Install" (it installs the untranslated PGD-encrypted `INSDIR/DATAPACK.KPD` to Memory Stick).
   - **Recommended PPSSPP Graphics Settings:** Keep **Skip Buffer Effects = OFF** (Buffered Rendering ON) for accurate lighting/fades, enable **Smart 2D Texture Filtering = ON** for razor-sharp English UI text, and set **Anisotropic Filtering = 16x**.

## Repository Layout
- `en_patch/build_patch.py` — End-to-end patch & ISO builder
- `en_patch/tools/` — `kpd_tool.py` (`DPLK`), `iso_tool.py`, `mwm_tool.py` (`MWMS`), `lbn_tool.py` (Lua 5.1 bytecode), `gim_tool.py` (PSP GIM/`@ANA`), `font_tool.py` (`FTLO`), `sfo_tool.py`, `eboot_tool.py`, asset generators, and QA/verification scripts
- `en_patch/text/` — `glossary.json`, `mwm/*.json`, and `lbn/*.json` translation databases
