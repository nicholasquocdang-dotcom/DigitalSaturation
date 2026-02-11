# Intel Digital Vibrance App

A lightweight Python desktop app for Intel laptops that exposes a simple slider to tune **digital vibrance**.

## What it does

- Detects connected display outputs.
- Shows a GUI with output selection and vibrance percentage slider.
- Applies vibrance using:
  - **Linux/X11:** `xrandr --output <name> --set Saturation <value>`
  - **Windows:** gamma ramp update through Win32 display APIs (vibrance-like effect)

## Requirements

- Python 3.10+ (Tkinter included in most system Python installs).
- Linux users: X11 session + `xrandr` installed.
- Windows users: standard desktop session (administrator rights may be needed on some systems).

## Run

```bash
python3 app.py
```

## Platform behavior

### Linux (Intel iGPU)

Intel iGPU support for an `xrandr` `Saturation` property depends on the display pipeline and active driver path. Some systems do not expose this property in `xrandr --verbose`; in that case the app will show an unsupported message.

To verify support manually:

```bash
xrandr --verbose
```

Look for `Saturation` in the section of your connected output (e.g., `eDP-1 connected`).

### Windows (Intel laptops)

On Windows, the app enumerates monitor names through PowerShell/CIM when available and falls back to `Primary Display` if the monitor name cannot be discovered. Vibrance is then applied with a Win32 gamma-ramp update so it can run on Intel laptops without `xrandr`. This is a practical vibrance-like adjustment path similar to tools such as ColorGoggles.

If detection or adjustment fails, try:

- Running the app as Administrator.
- Disabling conflicting display-color tools.
- Turning off HDR for testing.
