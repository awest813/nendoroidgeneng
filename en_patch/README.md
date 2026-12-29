# Nendoroid Generation (PSP / ULJS-00441) — English Translation Patch

## Output
- **Patched ISO**: `../Nendoroid Generation (Japan) [EN].iso` (816,513,024 bytes — in-place `DATAPACK.KPD` + `PARAM.SFO` patch, exact original ISO size and LBA layout).

## What Is Translated (100% Script & Table Coverage)
- **All 144 `.mwm` message tables** (133 unique + 11 mirrored copies): **4,974 / 4,974 entries** (menus, system messages, items, weapons, armor/costume parts, skills, characters, enemies, missions, battle barks, BGM titles, staffroll).
- **All 1,681 `.lbn` Lua 5.1 bytecode scripts**: **3,139 / 3,139 unique strings** (**15,170 total occurrences** across main scenario, sub-missions, battle scripts, and Nendoroid Channel).
- **All 452 `DPLK` archives** (outer `DATAPACK.KPD` + 451 nested `pkdata/*.kpd`) rebuilt cleanly with preserved 997-bucket hash tables and `0x800` alignment.
- **`PARAM.SFO`** title updated to `Nendoroid Generation`.
- **25 localized English visual assets (`.gim` / `@ANA`)**:
  - All 15 full-screen battle tutorial cards (`battle/tex/tutorial/tu_battle00..06`, `tu_performer00..04`, `tu_union00..02`)
  - Title screen menu (`pkdata/title.kpd::ti_logo01.ana` — New Game, Continue, Options, Data Install (JP), Download Content)
  - Boot-up notice screen (`pkdata/title.kpd::ti_logo00.ana`)
  - Intermission / World Map area labels (`im/im_command.ana` — Nendoro Academy/Forest/Cave/Temple, Real Forest, Mystery Cavern, Negacrai Castle/Labyrinth)
  - Menu & Shop UI sprite labels (`pkdata/menu.kpd::ana/menu.ana`, `pkdata/shop.kpd::ana/shop.ana` — PARTY, MISSION, SUB, ATTACKER, PERFORMER, MAIN)
  - Battle HUD & banners (`battle/ana/bt_moji.ana`, `result.ana`, `bt_main.ana`, `pkdata/mapcommon.kpd::ana/mi_clear.ana`, `ana/fd_menu.ana`)
- **Proportional pixel-width auto-wrapping** (`385 px`, tag-safe, `0` pages over 4 lines) using exact glyph trim metrics from `pkdata/font_00.kpd::fontlayout_00.flo`.

## Important Play / Testing Notes
- **Do NOT enable in-game "Data Install"**: `/PSP_GAME/INSDIR/DATAPACK.KPD` is a PGD-encrypted mirror of the original Japanese archive. Installing it to Memory Stick will override the patched UMD data.
- **Play directly from the patched ISO** in PPSSPP or on CFW PSP.

## Editing & Rebuilding
1. Edit any translation string (`"en"`) in `en_patch/text/mwm/*.json` or `en_patch/text/lbn/*.json`.
2. Validate tags and completeness:
   ```powershell
   python en_patch/tools/validate_text.py
   ```
3. Rebuild the patched ISO (~30s):
   ```powershell
   python en_patch/build_patch.py
   ```
4. Verify archive, script, and ISO integrity:
   ```powershell
   python en_patch/tools/verify_iso.py
   ```

## Creating a Distributable xdelta3 Patch
Once you have tested in-game in PPSSPP, generate a lightweight binary patch with `xdelta3`:
```powershell
xdelta3 -e -s "Nendoroid Generation (Japan).iso" "Nendoroid Generation (Japan) [EN].iso" "nendoroid_generation_en.xdelta"
```

## Optional Future Polish (v1.1)
- **UI Graphics**: Localized textures inside `.ana` (`@ANA` containers) and the 15 standalone battle tutorial `.gim` images (`battle/tex/tutorial/*.gim`).
- **`EBOOT.BIN`**: Dump decrypted `EBOOT.BIN` via PPSSPP to translate any remaining hardcoded PSP save/system prompts and optionally disable the Data Install menu item.
