# LayoutConverter

A lightweight Windows system-tray utility that converts selected text between Persian and English keyboard layouts. It is designed for cases where text was typed with the wrong keyboard language selected.

[فارسی](README_FA.md)

## Features

- Converts selected text in both directions: English keyboard layout ↔ Persian.
- Uses the global shortcut **Ctrl + \\***.
  - Main keyboard: **Ctrl + Shift + 8** on layouts where `*` is produced by `Shift + 8` (for example, US layout).
  - Numeric keypad: **Ctrl + Numpad \***.
- Runs quietly in the Windows notification area (system tray).
- Lets you enable or disable conversion from the tray menu.
- Can be configured to start automatically when you sign in to Windows.
- Prevents a second instance from running at the same time.
- Writes diagnostic logs to `%LOCALAPPDATA%\\LayoutConverter\\app.log`.

## How to use

1. Select the text you want to convert in an application that supports copy and paste.
2. Press **Ctrl + Shift + 8** or **Ctrl + Numpad \***, depending on your keyboard.
3. The selected text is converted and pasted back in place.
4. Use the tray icon's context menu to pause conversion or exit the application.

The shortcut is registered globally by Windows. Another application using the same shortcut can prevent LayoutConverter from registering it.

## Requirements

- Windows 10 or later.
- Python 3.10 or later to run from source or build the executable.
- Internet access during the first build to install the Python packages listed in `requirements.txt` and PyInstaller.

The packaged EXE does not require a separate Python installation on the target PC.

## Run from source

Open Command Prompt or PowerShell in the project directory and run:

```powershell
python -m pip install -r requirements.txt
python LayoutConverter.py
```

## Build the Windows executable

1. Install Python 3.10 or later and make sure `python` is available in `PATH`.
2. Double-click `build.bat`.
3. After a successful build, the executable will be created at:

```text
dist\\LayoutConverter.exe
```

The build script installs PyInstaller and the required packages automatically.

## Start automatically with Windows

After building the EXE:

1. Double-click `install_startup.bat`.
2. The script copies the executable to `%LOCALAPPDATA%\\Programs\\LayoutConverter`.
3. It creates a shortcut in your Windows Startup folder and launches the app.

The startup shortcut points to the installed copy, so the project folder can be moved after installation without breaking the startup entry.

To remove the installed copy and startup shortcut, run `uninstall_startup.bat`.

## Important behavior and limitations

- Only selected text that the target application allows to be copied can be converted.
- The application uses the Windows clipboard to read and replace the selection.
- The converted text remains in the clipboard after conversion; the previous clipboard contents are not restored.
- Clipboard-based conversion handles plain text. Rich-text formatting is not preserved.
- Characters not included in the conversion table are left unchanged.
- Persian `ی`/`ک` and the common Arabic variants `ي`/`ك` are supported for conversion back to English.
- Some applications, elevated windows, remote sessions, or protected text fields may restrict global shortcuts or clipboard operations.
- On non-US keyboard layouts, the main-keyboard shortcut may differ because the key that produces `*` is layout-dependent. The numeric-keypad shortcut is the more consistent alternative.

## Tests

The conversion logic is separated from the Windows-only tray and hotkey code. Run its unit tests from the project directory:

```powershell
python -m unittest discover -s tests -v
```

## Project structure

```text
LayoutConverter/
├── .github/workflows/tests.yml
├── assets/logo.svg
├── layout_converter/
│   ├── __init__.py
│   └── conversion.py
├── tests/test_conversion.py
├── LayoutConverter.py
├── build.bat
├── install_startup.bat
├── uninstall_startup.bat
├── requirements.txt
├── README.md
├── README_FA.md
├── CHANGELOG.md
├── CONTRIBUTING.md
├── LICENSE
└── .gitignore
```

## License

This project is distributed under the MIT License. See [LICENSE](LICENSE).
