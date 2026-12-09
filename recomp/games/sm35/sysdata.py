"""Copy the system data the game reads from the player's own firmware (optional): shared fonts and data archives.

    sysdata.py --firmware <registered NCA folder> --keys <prod.keys> --data <data root> [--hactool PATH]
    sysdata.py --extracted <folder> --data <data root>

Writes <data root>/fonts/*.bfttf (the console's shared fonts, nn::pl: runtime/hle/pl.c substitutes a host font
without them, which looks different) and <data root>/sysdata/<title id>/ (the RomFS of system data archives the game
opens by data id, e.g. the Mii model data; runtime/services/fs.c serves them). The firmware is the NCA folder of a
system dump, e.g. Ryujinx's bis/system/Contents/registered. Keys are only handed to hactool and read in place;
hactool's output is never shown (it can echo key values), only whether each step worked.

--extracted takes the same files already extracted, so no keys, firmware or hactool are needed: a folder with fonts/
(the .bfttf files) and sysdata/<title id>/ (each archive's RomFS), as this script writes them (e.g. the data folder of
another install), or the .bfttf files and <title id> folders directly in it. The Standard and button-glyph fonts and
the word filter archive (0100000000000823, opened at boot) are required; the other fonts and archives are copied when
they are there. See README, "Fonts and system files without keys".

Lines for the launcher (runtime/ui/launcher.mm) start with '@', as setup.py's: "@progress <0..1>",
"@error <code>\t<what>\t<what to do>".
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from setup import HACTOOL_CRASHES, masked  # noqa: E402  (setup.py: the crash codes, output without key values)

FONT_TITLES = {
    '0100000000000810',  # NintendoExtension (button glyphs)
    '0100000000000811',  # Standard (Latin + Japanese)
    '0100000000000812',  # Korean
    '0100000000000813',  # Chinese (traditional)
    '0100000000000814',  # Chinese (simplified, + extension)
}
DATA_TITLES = {
    '0100000000000802',  # MiiModel: Mii face parts (nn::mii renders the players' Miis)
    '0100000000000806',  # NgWord (nn::ngc: text filter)
    '010000000000080e',  # TimeZoneBinary
    '0100000000000823',  # NgWord2
}


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')


def fail(code, what, hint):
    print(f'@error {code}\t{what}\t{hint}', flush=True)
    sys.exit(f'sysdata: {what}')


def nca_path(entry):
    # Ryujinx keeps each NCA as a folder <id>.nca/00; a plain dump has files
    return os.path.join(entry, '00') if os.path.isdir(entry) else entry


FAILS = []  # (exit code, output) of the NCAs hactool couldn't read, for the error
EMPTY = set()  # data titles found but extracted to nothing
EXT_TITLE, EXT_FONT = '0100000000000810', 'nintendo_ext_003.bfttf'  # (the button glyphs: required, see main)
REVISION = {}  # NCA path -> the master key its contents are encrypted with (hactool's "Master Key Revision")
# the firmware that first used each master key (21.0.0 = 0x14 checked on a dump; later ones are left unnamed)
FIRST_FIRMWARE = {0x0: '1.0.0', 0x1: '3.0.0', 0x2: '3.0.1', 0x3: '4.0.0', 0x4: '5.0.0', 0x5: '6.0.0', 0x6: '6.2.0',
                  0x7: '7.0.0', 0x8: '8.1.0', 0x9: '9.0.0', 0xa: '9.1.0', 0xb: '12.1.0', 0xc: '13.0.0', 0xd: '14.0.0',
                  0xe: '15.0.0', 0xf: '16.0.0', 0x10: '17.0.0', 0x11: '18.0.0', 0x12: '19.0.0', 0x13: '20.0.0',
                  0x14: '21.0.0'}


def title_id(hactool, keys, nca):
    r = run([hactool, '-k', keys, '--disablekeywarns', '-t', 'nca', nca])
    tid = None
    for line in r.stdout.splitlines():
        s = line.strip()
        if s.startswith('Title ID:'):
            tid = s.split(':', 1)[1].strip().lower()
        elif s.startswith('Master Key Revision:'):  # "0x14 (Unknown)": a number, not a key value
            try:
                REVISION[nca] = int(s.split(':', 1)[1].split()[0], 16)
            except (IndexError, ValueError):
                pass
    if tid:
        return tid
    FAILS.append((r.returncode, r.stdout + r.stderr))
    return None


def master_keys_in(keys):
    """The master key numbers prod.keys has, directly or as the kek hactool makes one from (names only)."""
    have = set()
    with open(keys, errors='replace') as f:
        for line in f:
            m = re.match(r'\s*master_ke[yk]_([0-9a-fA-F]{2})\s*=', line)
            if m:
                have.add(int(m.group(1), 16))
    return have


def keys_older_than(keys, ncas):
    """None, or the error for a prod.keys without the master key these NCAs' contents need: its header key opens
    a newer firmware's headers (title ids are read) but the contents come out as garbage ("section 0 is corrupted")."""
    need = max((REVISION.get(p, 0) for p in ncas), default=0)
    have = master_keys_in(keys)
    if not need or need in have:
        return None

    def name(n):
        return f'master_key_{n:02x}' + (f' (firmware {FIRST_FIRMWARE[n]})' if n in FIRST_FIRMWARE else '')
    top = max(have) if have else None
    return (f'prod.keys is older than the firmware: its system files need {name(need)}, and the newest master key in '
            f'prod.keys is ' + (name(top) if top is not None else 'missing'))


def why_none():
    """What hactool said about the NCAs it couldn't read: a crash (no output, an exit code), or its last words."""
    if not FAILS:
        return ''
    if any('Invalid NCA header' in out for rc, out in FAILS):  # (masked() drops it: "Are keys correct?")
        return ' (prod.keys doesn\'t open them: the header key is missing or wrong)'
    silent = [rc for rc, out in FAILS if not out.strip()]
    if len(silent) == len(FAILS):
        code = silent[0] & 0xFFFFFFFF
        return f' (hactool stopped without a message: {HACTOOL_CRASHES.get(code, f"exit code {silent[0]} ({code:#x})")})'
    tail = [ln for rc, out in FAILS for ln in masked(out).splitlines() if ln.strip()][-2:]
    return f' (hactool: {" / ".join(tail)})' if tail else ''


# ------------------------------------------------------------------ already-extracted files (no keys, no firmware)
STD_FONT = 'nintendo_udsg-r_std_003.bfttf'
FONT_FILES = {  # file -> (system title, what it is); (std and ext: required, the game stops without them)
    STD_FONT: ('0100000000000811', 'Standard font'),
    EXT_FONT: (EXT_TITLE, 'button glyphs'),
    'nintendo_ext2_003.bfttf': (EXT_TITLE, 'more button glyphs'),
    'nintendo_udsg-r_ko_003.bfttf': ('0100000000000812', 'Korean font'),
    'nintendo_udjxh-db_zh-tw_003.bfttf': ('0100000000000813', 'Traditional Chinese font'),
    'nintendo_udsg-r_org_zh-cn_003.bfttf': ('0100000000000814', 'Simplified Chinese font'),
    'nintendo_udsg-r_ext_zh-cn_003.bfttf': ('0100000000000814', 'Simplified Chinese extension font'),
}
REQUIRED_FONTS = (STD_FONT, EXT_FONT)
DATA_WHAT = {'0100000000000802': 'Mii data', '0100000000000806': 'word filter', '010000000000080e': 'time zones',
             '0100000000000823': 'word filter 2, opened at startup'}
REQUIRED_DATA = ('0100000000000823',)
BFTTF_KEY = 0x49621806


def is_bfttf(path):
    """Whether a file is a console font (.bfttf) runtime/hle/pl.c can read: the same header test as its
    bfttf_decode (the size and the sfnt version under the XOR key, in either byte order)."""
    try:
        size = os.path.getsize(path)
        with open(path, 'rb') as f:
            head = f.read(12)
    except OSError:
        return False
    if len(head) < 12:
        return False
    w1, w2 = int.from_bytes(head[4:8], 'little'), int.from_bytes(head[8:12], 'little')
    for k in (BFTTF_KEY, int.from_bytes(BFTTF_KEY.to_bytes(4, 'little'), 'big')):
        n, ver = w1 ^ k, w2 ^ k
        if k != BFTTF_KEY:
            n = int.from_bytes(n.to_bytes(4, 'little'), 'big')
        if 0 < n <= size - 8 and ver in (0x00000100, 0x4F54544F):
            return True
    return False


def child_dirs(d):
    """{lower-case name: path} of the folders in d (title ids may be written in upper case)."""
    try:
        return {n.lower(): os.path.join(d, n) for n in os.listdir(d) if os.path.isdir(os.path.join(d, n))}
    except OSError:
        return {}


def find_extracted(src):
    """The fonts ({file name: path}) and data archives ({title id: folder}) in a folder of extracted system files:
    fonts/ and sysdata/<title id>/ (setup's own layout), the files and <title id> folders at the top, or each title's
    extracted RomFS in a folder named by its title id (a romfs/ folder inside it is looked into)."""
    def romfs_of(d):
        r = os.path.join(d, 'romfs')
        return r if os.path.isdir(r) else d

    top = child_dirs(src)
    font_dirs = [top.get('fonts'), src] + [romfs_of(top[t]) for t in sorted(FONT_TITLES) if t in top]
    fonts = {}
    for d in font_dirs:
        if not d:
            continue
        for n in sorted(os.listdir(d)):
            if n.lower().endswith('.bfttf') and n not in fonts and os.path.isfile(os.path.join(d, n)):
                fonts[n] = os.path.join(d, n)
    data = {}
    places = [child_dirs(top['sysdata'])] if 'sysdata' in top else []
    for found in places + [top]:
        for tid in sorted(DATA_TITLES):
            if tid in found and tid not in data:
                d = romfs_of(found[tid])
                if any(not n.startswith('.') for n in os.listdir(d)):
                    data[tid] = d
    return fonts, data


def same_path(a, b):
    return os.path.exists(b) and os.path.realpath(a) == os.path.realpath(b)


def from_extracted(src, data_root):
    """--extracted: check the folder, then copy its fonts and data archives where the firmware step puts them."""
    if not os.path.isdir(src):
        fail('NO_SYSFILES', 'The folder of extracted fonts and system files was not found',
             'Choose the folder that holds fonts/ and sysdata/ (README: "Fonts and system files without keys").')
    print('@progress 0', flush=True)
    fonts, data = find_extracted(src)
    missing = [f'fonts/{f} ({FONT_FILES[f][1]}, system title {FONT_FILES[f][0]})' for f in REQUIRED_FONTS
               if f not in fonts]
    missing += [f'sysdata/{t}/ ({DATA_WHAT[t]})' for t in REQUIRED_DATA if t not in data]
    if missing:
        fail('SYSFILES_MISSING', f'Missing from the chosen folder ({src}): {"; ".join(missing)}',
             'The game needs these. Add them to that folder (README: "Fonts and system files without keys" says '
             'where they come from), or use prod.keys and the firmware instead.')
    bad = sorted(f for f, p in fonts.items() if not is_bfttf(p))
    if bad:
        fail('SYSFILES_BAD', f'Not console font files (.bfttf), or damaged: {", ".join(bad)}',
             'Copy them again from the extracted shared font titles (0100000000000810-814), unchanged.')
    out_fonts = os.path.join(data_root, 'fonts')
    os.makedirs(out_fonts, exist_ok=True)
    for f, p in sorted(fonts.items()):
        q = os.path.join(out_fonts, f)
        if not same_path(p, q):  # (the chosen folder may be this data folder itself)
            if os.path.islink(q):
                os.remove(q)
            shutil.copyfile(p, q)
    print('@progress 0.5', flush=True)
    for tid, d in sorted(data.items()):
        out = os.path.join(data_root, 'sysdata', tid)
        if same_path(d, out):
            continue
        if os.path.islink(out) or os.path.isfile(out):
            os.remove(out)
        elif os.path.isdir(out):
            shutil.rmtree(out)
        shutil.copytree(d, out, ignore=shutil.ignore_patterns('.*'))
    optional = [f'fonts/{f} ({FONT_FILES[f][1]})' for f in FONT_FILES if f not in fonts]
    optional += [f'sysdata/{t}/ ({DATA_WHAT[t]})' for t in sorted(DATA_TITLES) if t not in data]
    print(f'sysdata: {len(fonts)} shared font files, {len(data)} data archives (from the extracted folder)'
          + (f' (not in it, optional: {"; ".join(optional)})' if optional else ''))
    print('@progress 1', flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--firmware', default='')
    ap.add_argument('--keys', default='')
    ap.add_argument('--extracted', default='', help='a folder of already-extracted fonts and system files (no keys)')
    ap.add_argument('--data', required=True)
    ap.add_argument('--hactool', default=shutil.which('hactool') or os.path.expanduser('~/smm-work/tools/bin/hactool'))
    a = ap.parse_args()
    if a.extracted:
        if a.firmware or a.keys:
            ap.error('pass --extracted, or --firmware and --keys, not both')
        from_extracted(a.extracted, a.data)
        return
    if not a.hactool or not os.path.exists(a.hactool):
        fail('NO_HACTOOL', 'hactool was not found', 'It comes with this program: reinstall it, or pass --hactool.')
    if not os.path.isfile(a.keys):
        fail('NO_KEYS', 'prod.keys was not found', 'Choose your console\'s prod.keys (dumped with Lockpick_RCM), or '
             'a folder of already-extracted fonts and system files instead (no keys needed).')
    if not os.path.isdir(a.firmware):
        fail('NO_FIRMWARE', 'The firmware folder was not found',
             'Choose the folder of your console\'s system NCAs, e.g. Ryujinx\'s bis/system/Contents/registered.')
    want = FONT_TITLES | DATA_TITLES
    found = {}
    ncas = sorted(n for n in os.listdir(a.firmware) if n.endswith('.nca'))
    if not ncas:
        fail('NO_FIRMWARE', 'The firmware folder has no NCA files',
             'Choose the folder of your console\'s system NCAs, e.g. Ryujinx\'s bis/system/Contents/registered '
             '(after installing your firmware dump in Ryujinx), or the registered folder of a NAND dump.')
    for i, name in enumerate(ncas):
        print(f'@progress {0.8 * i / len(ncas):.3f}', flush=True)
        p = nca_path(os.path.join(a.firmware, name))
        if not os.path.isfile(p) or os.path.getsize(p) < 0x8000:  # (data archives are larger: skip tiny NCAs quickly)
            continue
        tid = title_id(a.hactool, a.keys, p)
        if tid in want:
            found[tid] = p
        if len(found) == len(want):
            break
    fonts = os.path.join(a.data, 'fonts')
    os.makedirs(fonts, exist_ok=True)
    nf = nd = 0
    for tid, p in sorted(found.items()):
        if tid in FONT_TITLES:
            with tempfile.TemporaryDirectory() as tmp:
                run([a.hactool, '-k', a.keys, '--disablekeywarns', '-t', 'nca', '--romfsdir', tmp, p])
                for f in os.listdir(tmp):
                    if f.endswith('.bfttf'):
                        shutil.copy(os.path.join(tmp, f), os.path.join(fonts, f))
                        nf += 1
        else:
            out = os.path.join(a.data, 'sysdata', tid)
            if os.path.isdir(out):
                shutil.rmtree(out)
            os.makedirs(out)
            run([a.hactool, '-k', a.keys, '--disablekeywarns', '-t', 'nca', '--romfsdir', out, p])
            if os.listdir(out):
                nd += 1
            else:
                EMPTY.add(tid)
    missing = sorted(want - set(found))
    print(f'sysdata: {nf} shared font files, {nd} data archives'
          + (f' (not in this firmware: {", ".join(missing)})' if missing else ''))
    print('@progress 1', flush=True)
    ext_ok = os.path.isfile(os.path.join(fonts, EXT_FONT))
    old = keys_older_than(a.keys, [p for tid, p in found.items()
                                   if tid in EMPTY or tid in FONT_TITLES and not nf or tid == EXT_TITLE and not ext_ok])
    if old:
        fail('KEYS_OLD', old,
             'Dump prod.keys again from your console with a Lockpick_RCM version that supports its firmware version '
             '(an older Lockpick_RCM still writes a prod.keys, without the newest keys), then run setup again.')
    if not found:
        why = why_none()
        print(f'sysdata: {len(FAILS)} NCAs unreadable{why}', flush=True)
        if 'without a message' in why:
            fail('HACTOOL_CRASH', 'The firmware couldn\'t be read' + why,
                 'Please report this with the setup log. hactool, which comes with this program, didn\'t run '
                 'properly on this computer.')
        fail('KEYS', 'No system titles could be read from the firmware' + why,
             'prod.keys must be your console\'s and hold the keys for that firmware version (dump them again with a '
             'current Lockpick_RCM after updating). A newer firmware than this program\'s hactool knows can also do this.')
    if 'nintendo_udsg-r_std_003.bfttf' not in os.listdir(fonts):
        fail('FONTS_MISSING', 'The console\'s shared fonts were not found in the firmware',
             'Choose the folder of your console\'s system NCAs (with the shared font titles 0100000000000810-814).')
    if not ext_ok:  # (the button glyphs: SMM2 Recomp's #130, the same runtime stops at startup without them)
        fail('FONT_EXT', f'The console\'s button-glyph font ({EXT_TITLE}) couldn\'t be read from the firmware',
             'The game needs it to start. Choose the complete folder of your console\'s system NCAs (e.g. Ryujinx\'s '
             'bis/system/Contents/registered) and the prod.keys dumped from the same console after its last update.')


if __name__ == '__main__':
    main()
