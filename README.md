# Intel Digital Vibrance App

A lightweight Python desktop app for Linux Intel laptops that exposes a simple slider to tune **digital vibrance** through `xrandr` output properties.

## What it does

- Detects connected display outputs via `xrandr --query`.
- Shows a GUI with output selection and vibrance percentage slider.
- Applies the value through `xrandr --output <name> --set Saturation <value>` when supported by your output/driver stack.

## Requirements

- Linux desktop session with X11.
- `xrandr` installed and available in your `PATH`.
- Python 3.10+ (Tkinter included in most system Python installs).

## Run

```bash
python3 app.py
```

## Notes for Intel laptops

Intel iGPU support for a `Saturation` property depends on the display pipeline and active driver path. Some systems do not expose this property in `xrandr --verbose`; in that case the app will show an unsupported message.

To verify support manually:

```bash
xrandr --verbose
```

Look for `Saturation` in the section of your connected output (e.g., `eDP-1 connected`).
