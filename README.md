# Listorez2047

**Listorez2047** / **Листорез2047** is an offline desktop app: it splits a multi-page PDF into **one file per page** and names each file from a template.

Офлайн-программа: режет многостраничный PDF **по одной странице** и даёт файлу имя по шаблону.

[Русский README](README.ru.md)

**Author:** vibic (`vibic@yandex.ru`)

**Download / Скачать:** [GitHub Releases](https://github.com/vibic777/Listorez2047/releases/latest) — Windows `Listorez2047.exe`

Windows build from source: `dist/Listorez2047.exe`  
Linux build: `dist/Listorez2047`

---

## Antivirus / VirusTotal (false positives)

Some antivirus engines on [VirusTotal](https://www.virustotal.com/) may flag the portable Windows build. That is a **false positive** on the packaging, not malware in the app or in RapidOCR/Qt.

**Why it happens**

- The release is a **PyInstaller `--onefile`** exe: at start it unpacks Python, DLLs, and OCR models into a temp folder (`%TEMP%\_MEI…`) and runs from there. Real droppers do the same, so heuristics often label it `Dropper.Agent` / generic “malware”.
- The exe is **not code-signed**. Unsigned self-extracting PE files are scored more aggressively.
- Builds are packed **without UPX** (`--noupx`) to avoid an extra false-positive trigger.

**What VirusTotal typically shows** (same packaging; a few engines out of ~60+)

| Engine (examples) | Label | Meaning |
|---|---|---|
| Zillya | `Dropper.Agent.Win32…` | Heuristic: self-extracting / packed agent |
| Generic / ML engines | `W32.Malware.…` / “Suspicious” | Structure/hash heuristics, not a known Trojan family |
| (zip builds) SentinelOne Static ML | `Suspicious Archive` | PE inside a zip archive |

Most engines stay **Undetected**. Source code and `python -m listorez2047` are not treated the same way — the hit is the single-file launcher.

**How to verify a release**

1. Prefer downloads from [GitHub Releases](https://github.com/vibic777/Listorez2047/releases/latest) only.
2. Check the SHA-256 published in the release notes against your file.
3. Open the hash on VirusTotal, e.g. `https://www.virustotal.com/gui/file/<SHA256>`.
4. If your AV quarantines the file, add an exception for this known app, or run from source.

A future **code-signing certificate** would reduce SmartScreen/AV noise; it is optional and not required for the program to work.

---

## What it does

OCR (RapidOCR / PP-OCRv5, CPU only) is used **only to fill the filename**. The original page is copied into a one-page PDF. Scans are images; digital PDFs already have a text layer.

- Draw fields on the page, or load a form profile (`.pdfocr.json`).
- Build names with `{1}`, `{2}` and counters such as `{235:+1}` / `{505:+1#}`.
- Work page by page, or run **Auto** on the whole file.
- Empty or ambiguous fields pause for review instead of saving silently.
- A bad formula or OCR pattern shows a warning; the app stays open.

Evaluate expression belongs in the **default value**, not the OCR pattern. Remember last value copies the last **applied** value (Apply or Save), not a raw OCR hit.

**Auto** recognizes pages in a background thread. The preview stays usable: zoom, pan, and Save view.

## Features

- Digital PDF and scans
- Preview: zoom, fit, pan; field frames stick to the page
- Filename template `{1}`, `{2}` and counters `{505:+1}` / `{1:+1#}` (`+ - * %`), always-editable name
- Per-page flow and **Auto**
- Form profiles (`.pdfocr.json`)
- UI Russian / English, four skins and four icons
- Log file with DEBUG / INFO / WARNING / ERROR / CRITICAL (including unhandled Qt failures)
- Portable Windows `.exe` and Linux binary — no Python on the target machine

Hardware target: about **4 GB RAM**, **2–4 CPU cores**. No CUDA.

## Requirements (from source)

- Python 3.11 or 3.12, 64-bit
- Windows 10/11 or Linux x64
- See [requirements.txt](requirements.txt). PySide6 is pinned to 6.9.3. Surya, PyTorch, and CUDA are not included.

## Run from source

```bash
python -m pip install -r requirements.txt
set PYTHONPATH=src
python -m listorez2047
```

On Linux / macOS: `export PYTHONPATH=src` and `python3 -m listorez2047`.

Logging is **off by default**. When enabled, choose TRACE / DEBUG / INFO / WARNING / ERROR / CRITICAL. Default path from source: `%APPDATA%\Listorez2047\Listorez2047.log` (or `~/.config/Listorez2047` on Linux).  
Packaged app: `Listorez2047.log` next to `Listorez2047.exe` / `Listorez2047`.

Output folder may be absolute or relative (checkbox); it is stored in the form profile. Missing folders are offered for creation.

Local settings: `%APPDATA%\Listorez2047\config.json`. If `config.json` sits next to the exe, that copy wins (portable mode). Older `%APPDATA%\PDFOCRsplitter` and `%APPDATA%\Listorez` are read once if the new folder is still empty.

## Build

```powershell
powershell -File scripts/build_windows.ps1
```

Output: `dist/Listorez2047.exe`. Faster-start folder: `powershell -File scripts/build_windows.ps1 -Onedir`.

Linux:

```bash
bash scripts/build_linux.sh
```

Output: `dist/Listorez2047`. Folder variant: `bash scripts/build_linux.sh --onedir`.

Clean (does not delete source, `.venv`, or user config):

```powershell
powershell -File scripts/clean.ps1
```

## Patterns

- `DD.M.DDDD` — numeric or written month → `01.06.2026`
- `D{1,4}` / `C+` — variable length without padding
- `DD.DD.DDDD` — numeric date with zero padding

In-app help: **F1**. Cheat sheet: **F2**.

## Tests

```bash
set PYTHONPATH=src
python -m pytest
```

## License

License to be chosen; source and Windows releases are published at [github.com/vibic777/Listorez2047](https://github.com/vibic777/Listorez2047).
