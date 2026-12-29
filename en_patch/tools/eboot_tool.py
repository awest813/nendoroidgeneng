"""In-place UTF-8 string patcher for decrypted ULJS00441 EBOOT.BIN."""
import re
from typing import Dict

FMT_RE = re.compile(r"%[-+0-9.*]*[diouxXeEfFgGaAcspn%]")

# Exact (file_offset, max_bytes_excluding_nul) -> English UTF-8 replacement
# Every replacement preserves exact printf format specifiers and fits <= max_bytes.
EBOOT_PATCHES: Dict[int, str] = {
    0x20d2d8: "Not enough free space on storage media.\nAt least %dKB more is needed to save.",
    0x20d350: "No save data found.\nPlease insert storage media\ncontaining save data.",
    0x20d3d4: "Save data is corrupted.",
    0x20d424: "Operation canceled due to Sleep Mode.",
    0x20d4b0: "Not enough free space on storage media.\nAt least %dKB more is needed to install.",
    0x20d530: "Data Install\n\nFailed to load install data.\nLoading from UMD only.\n\nUse Install Data has been set\nto OFF.",
    0x20d65c: "Install data could not be found.\nLoading from UMD only.\n\nUse Install Data has been set\nto OFF.",
    0x20d768: "Install data is corrupted.\nLoading from UMD only.\n\nUse Install Data has been set\nto OFF.",
    0x20d874: "Battery level is too low.\nAt least 50%% battery is needed\nto start Data Install.",
    0x20d908: "Downloadable content is corrupted.",
    0x20d94c: "No storage media inserted.\nPlease insert storage media.",
    0x20d9b8: "Storage media was removed.\nPlease insert storage media.",
    0x20da18: "Storage media is locked.\nPlease unlock the media\nand reinsert it.",
    0x20daa4: "Cannot access storage media.\nPlease reinsert storage media.",
    0x20db18: "File not found.\nPlease reinsert storage media.",
    0x20db80: "No UMD inserted.\nPlease insert the UMD.",
    0x20dbdc: "UMD was removed.\nPlease insert the UMD.",
    0x20dc30: "An internal error occurred.",
    0x20dc5c: "An error has occurred.",
    0x20dc88: "Install Data",
    0x20dca8: "Install Data for\n\"%s\".",
    0x20ea74: "Nendoroid Generation",
    0x21b934: "Storage media with at least %dMB\nof free space is required to\nsave Install Data.",
    0x21b9b4: "Save Install Data?\n\n*Takes approx. %d min.\n*Using AC power or a charged\nbattery is recommended.",
    0x21ba90: "Install Data save complete!\n\nDo not remove storage media or\npower off while the access\nindicator is flashing.\n\nUse Install Data is now ON.",
    0x21bc18: "Install Data is corrupted.\nOverwrite it?",
    0x21bc7c: "Install Data already exists.\nOverwrite it?",
    0x21bcf0: "Data Install was canceled.",
    0x21bd28: "Data Install was canceled because\nstorage media was removed\nduring installation.",
    0x21bdb0: "Data Install was canceled due\nto entering Sleep Mode.",
    0x21be1c: "Battery level is too low.\nData Install was canceled.",
    0x21be8c: "No UMD inserted.\nData Install was canceled.",
    0x21bee8: "An error occurred.\nData Install was canceled.",
    0x21bf48: "Storage media not found.\nCanceling Data Install.",
    0x21bfac: "Storage media is locked.",
    0x21bfe4: "Cannot access storage media.\nCanceling Data Install.",
    0x21c068: "Not enough free space.\n\nAt least %dMB of free space is\nneeded for Data Install.\n\nOpen the Delete Menu to remove\nunneeded data?",
    0x21c14c: "Use Install Data is now ON.",
    0x21c378: "System Data",
    0x21c3ec: "Scenario Data",
    0x21c458: "Replay Data",
    0x21c4d4: "System Data for\n\"%s\".",
    0x21c504: "%s\nPlay Time %d:%02d\nMoney %dG\n%s LV %d",
    0x21c540: "Ch.%d Ep.%d \"%s\"",
    0x21c55c: "Song \"%s\"\nStage \"%s\"\n%s\nScore %dP",
    # 32 Episode Titles (for save file info)
    0x21c598: "Strange Rumor",
    0x21c5a8: "School Mystery",
    0x21c5c0: "On the Rooftop",
    0x21c5d8: "Game Tournament!",
    0x21c5f0: "Friendship Quiz?",
    0x21c604: "Aim for the Goal!",
    0x21c620: "Nendoro Cave Treasure",
    0x21c63c: "Treasure Hunt!",
    0x21c650: "The True Treasure?",
    0x21c664: "Wish for Smiles",
    0x21c678: "Where's the Fruit!?",
    0x21c690: "Wish on Sacred Tree",
    0x21c6ac: "Academy Incident",
    0x21c6c8: "Shadow at School",
    0x21c6e4: "Seek Sacred Stone",
    0x21c6f8: "Dark Gold Blade",
    0x21c708: "Negacrai Army!!",
    0x21c720: "Girl of Nendoro Forest",
    0x21c740: "Sacred Tree Prayer",
    0x21c754: "Mystery Mage",
    0x21c76c: "Eraser Stone Power",
    0x21c788: "Cave Light",
    0x21c798: "Temple Rumor",
    0x21c7a8: "Clash! Negacrai Army",
    0x21c7c8: "Door to Another World",
    0x21c7e8: "Giant Forest!?",
    0x21c7f8: "Beware of Fakes",
    0x21c810: "Negacrai Castle!",
    0x21c824: "Battle at Negacrai Castle",
    0x21c840: "While Smiles Last",
    0x21c854: "Otherworld Labyrinth",
    0x21c870: "With All Our Might",
    0x21c888: "Vow of Smiles",
    0x21c89c: "Scenario Clear Data",
    # 22 Character Names (for save file info)
    0x21c948: "Black\u2605Rock Shooter",
    0x21c970: "Saber",
    0x21c980: "Dead Master",
    0x21c998: "Nanoha",
    0x21c9a8: "Fate Testarossa",
    0x21c9cc: "Rider",
    0x21c9dc: "Louise",
    0x21c9e8: "Black Gold Saw",
    0x21ca08: "Rin Tohsaka",
    0x21ca18: "Gumako",
    0x21ca24: "Haruhi",
    0x21ca34: "Yuki Nagato",
    0x21ca44: "Mikuru Asahina",
    0x21ca58: "Arf",
    0x21ca64: "Sakura",
    0x21ca70: "Illya",
    0x21ca7c: "Reimu Hakurei",
    0x21ca8c: "Marisa",
    0x21ca9c: "Kurisu Makise",
    0x21caac: "Mayuri Shiina",
    0x21cabc: "Remilia Scarlet",
    0x21cae0: "Millhiore",
    # Dance Songs & Stages (for replay saves)
    0x21cb54: "NEN-DO-ROIDO",
    0x21cb68: "Wonderful Generation",
    0x21cb90: "Anemone",
    0x21cbb0: "Colorful Synthesis",
    0x21cbcc: "Chronicle",
    0x21cbdc: "Waltz of Harvest",
    0x21cbf4: "Love-Colored Master Spark - Gen. Edit",
    0x21cc28: "Maiden's Capriccio - Gen. Edit",
    0x21ccd4: "Star Studio",
    0x21cce8: "Tree Stump Stage",
    0x21cd00: "House Stage",
    0x21cd14: "Rainbow Studio",
    0x21cd28: "Park Stage",
    # System / Save / Replay Dialogs
    0x21ce08: "No System Data found.\n\nCreate new System Data?",
    0x21ce6c: "System Data is corrupted and\ncould not be loaded.\n\nCreate new System Data?",
    0x21cf18: "Storage media not found.\n\nCancel storage media check?",
    0x21cf88: "Cancel storage media check?",
    0x21cfc8: "An error occurred while loading\nSystem Data.\n\nCancel System Data check?",
    0x21d068: "Not enough free space.\n\nAt least %dKB is required to\ncreate System Data.\n\nOpen Delete Menu to free space?",
    0x21d150: "Cancel System Data creation?",
    0x21d18c: "Storage media not found.\n\nMedia with at least %dKB free\nis needed for System Data.\n\nCancel System Data creation?",
    0x21d274: "Storage media is locked.\n\nUnlock the media and reinsert\nit to create System Data.\n\nCancel System Data creation?",
    0x21d36c: "An error occurred while creating\nSystem Data.\n\nCancel System Data creation?",
    0x21d404: "Storage media check was\ncanceled due to Sleep Mode.\n\nCancel storage media check?",
    0x21d4b0: "System Data creation was\ncanceled due to Sleep Mode.\n\nCancel System Data creation?",
    0x21d554: "Not enough free space.\n\nAt least %dKB is required to\nsave Scenario Data.\n\nOpen Delete Menu to free space?",
    0x21d640: "Cancel saving Scenario Data?",
    0x21d680: "Scenario Data save was\ncanceled due to Sleep Mode.\n\nCancel saving Scenario Data?",
    0x21d72c: "Scenario Data load was\ncanceled due to Sleep Mode.\n\nCancel loading Scenario Data?",
    0x21d7d8: "Storage media not found.\n\nCancel System Data check?",
    0x21d850: "System Data has been updated.\n\nSave the updated System Data?",
    0x21d8c8: "Cancel System Data check?",
    0x21d90c: "Cancel updating System Data?",
    0x21d948: "Not enough free space.\n\nAt least %dKB is required to\nupdate System Data.\n\nOpen Delete Menu to free space?",
    0x21da34: "Storage media not found.\n\nMedia with at least %dKB free\nis needed to update System Data.\n\nCancel System Data update?",
    0x21db1c: "Storage media is locked.\n\nUnlock the media and reinsert\nit to update System Data.\n\nCancel System Data update?",
    0x21dc14: "An error occurred while updating\nSystem Data.\n\nCancel updating System Data?",
    0x21dcac: "System Data check was\ncanceled due to Sleep Mode.\n\nCancel System Data check?",
    0x21dd5c: "System Data update was\ncanceled due to Sleep Mode.\n\nCancel updating System Data?",
    0x21de00: "Not enough free space.\n\nAt least %dKB is required to\nsave Replay Data.\n\nOpen Delete Menu to free space?",
    0x21deec: "Cancel saving Replay Data?",
    0x21df2c: "Replay Data save was\ncanceled due to Sleep Mode.\n\nCancel saving Replay Data?",
    0x21dfd8: "Replay Data load was\ncanceled due to Sleep Mode.\n\nCancel loading Replay Data?",
    # DLC Dialogs
    0x220348: "Failed to load DLC.\n\nTry loading again?",
    0x2203c8: "Failed to load DLC.\n\nSome equipment is unavailable.\n*Unequipped unavailable items.",
    0x220488: "Failed to load DLC.\n\nSome equipment cannot be worn.\n*Reset to default equipment.",
}


def patch_eboot(orig_bytes: bytes) -> bytes:
    """Safely patch all hardcoded UTF-8 strings in-place inside decrypted EBOOT.BIN."""
    buf = bytearray(orig_bytes)
    n = len(buf)
    patched = 0
    for off, new_txt in EBOOT_PATCHES.items():
        end = buf.index(b"\x00", off)
        orig_raw = bytes(buf[off:end])
        orig_txt = orig_raw.decode("utf-8")
        # Determine exact safe slot (up to last zero before next non-zero byte, keeping >= 1 NUL)
        slot_end = end
        while slot_end < n and buf[slot_end] == 0:
            slot_end += 1
        max_len = (slot_end - off) - 1

        # Verify printf format specifiers match exactly
        orig_fmts = FMT_RE.findall(orig_txt)
        new_fmts = FMT_RE.findall(new_txt)
        # Allow %% in new_txt where original used fullwidth ％
        new_fmts_clean = [x for x in new_fmts if x != "%%"]
        assert orig_fmts == new_fmts_clean, (
            f"Format specifier mismatch at 0x{off:x}: orig={orig_fmts} new={new_fmts_clean}"
        )

        enc = new_txt.encode("utf-8")
        assert len(enc) <= max_len, (
            f"EBOOT string too long at 0x{off:x}: {len(enc)} > {max_len} ({new_txt!r})"
        )
        buf[off : off + len(enc)] = enc
        # Zero-pad remaining original bytes
        buf[off + len(enc) : end + 1] = b"\x00" * (end + 1 - (off + len(enc)))
        patched += 1
    assert len(buf) == len(orig_bytes)
    return bytes(buf)
