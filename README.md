# Classic Pointer cursors

A classic desktop cursor theme for Linux: a white arrow with a crisp black outline, a gloved hand,
a thin I-beam and a blue spinning ring. It comes in a light and a dark variant.

![preview](preview.png)

All cursors are original artwork drawn as SVG, in the style of the classic desktop pointer.
The themes are ready to use in `themes/`. They work on X11 and Wayland, including GNOME, KDE, Hyprland,
Sway and niri, at sizes 24, 32, 48, 64 and 96. 32 matches the classic pointer size at 100% scale.

| Theme | Look |
|---|---|
| `Classic-pointer` | White cursors with a black outline |
| `Classic-pointer-dark` | Black cursors with a white outline |

## Install

```bash
git clone https://github.com/Finoo125/Classic-pointer-cursors.git
cd Classic-pointer-cursors
./install.sh          # for you, into ~/.local/share/icons
sudo ./install.sh     # or for every user, into /usr/share/icons
```

Then pick the theme in your desktop's settings. On Hyprland, set it for the session in `~/.config/uwsm/env`
(or your `env` lines) and apply it right away:

```bash
export XCURSOR_THEME=Classic-pointer
export XCURSOR_SIZE=32
```

```bash
hyprctl setcursor Classic-pointer 32
gsettings set org.gnome.desktop.interface cursor-theme Classic-pointer
```

## Build from source

The SVGs in `src/` are drawn on a 32 px grid for the light theme. `build.py` renders every size, builds the
dark theme by swapping white and black, animates the spinners, writes the Xcursor files and links all
X11/CSS cursor names. It needs `python3-gobject`, `python3-cairo` and `librsvg2`, which most desktops already have.

```bash
python3 build.py
```

Hotspots and cursor names live in `build.py`.

## License

GPL-3.0. See [LICENSE](LICENSE).
