# AnimatedCursor 🐯

**TigerTrail · v0.6.0**

![Tater running after the pointer](preview/Tater-preview.gif)

Seven selectable desktop pets: Tater, plus a kitten and a tiger in each of Chibi, Storybook and 3D styles, that run toward your ordinary mouse pointer, pounce when they catch up, blink and fall asleep when you stop moving. It is a desktop companion, not a replacement for the system cursor. The mouse pointer stays normal and the pet's transparent overlay is designed to let clicks, dragging and scrolling pass through.

The six earlier designs are independently designed procedural 3D and illustrated vector artwork. With Tater, the app contains 1,904 transparent 144 × 144 PNG frames for the shared animations (272 per design), eight viewing directions, and four poses each (idle, run, pounce, sleep). Tater’s shared poses use an original custom pet atlas. Horizontal running and pouncing use source animation strips. The source has directional gaze but not separate vertical running strips, so vertical travel uses look poses with a gentle bob. A closed-eye reaction pose is reused for naps. No reference-product artwork or implementation is bundled. There is no audio, telemetry, account, network request during runtime, mouse event injection, startup service or kernel extension.

## Get the source

Clone the public repository or use GitHub’s **Code → Download ZIP**.

```bash
git clone https://github.com/vantuan5644/AnimatedCursor.git
cd AnimatedCursor
```

## 1. macOS

Native Swift / AppKit source; no Python or third-party cursor manager is required. macOS 12+ target. This source release is not a precompiled or notarized Mac app: it builds locally on your Mac, with your installed Apple tools.

1. Clone the repository or extract its ZIP to a writable folder.
2. In Terminal, change directory to **AnimatedCursor**.
3. Run:
   ```bash
   bash macOS/build.sh
   ```
   Apple Command Line Tools are needed. If the script says they are unavailable, run `xcode-select --install`, complete Apple's installation, then rerun the build command.
4. The script compiles, locally signs, verifies and opens `TigerTrail.app` next to this README.
5. Look for 🐯 in the menu bar. Choose pet → Tater • Original, or Tiger/Black kitten in Chibi, Storybook or 3D, then choose size, chase speed, Pause & Hide, or Quit TigerTrail. You can move the built app into Applications if desired.

The default pet size is Small (72 points). Choose **Pet size** in the menu bar to change it. TigerTrail remembers your selection.

**Left-click paw press** — On macOS, the pet raises a paw, taps the pointer tip, holds on during drags and pulls back when you release. Near the top of the screen it reaches up from below. The panel stays click-through. The app reads the left-button state and click count without recording clicks or sending mouse events.

![Four pet designs demonstrating the new paw press in slow motion](preview/Paw-press.gif)

The preview slows down the 15 new frames per pet. The 105 extra PNGs in `assets/press` are bundled with the Mac build. Tater uses the atlas’s downward gaze with a new animated body and paws. The illustrated and 3D designs use new poses in their respective renderers.

To build without launching: `bash macOS/build.sh --no-open`. It does not require sudo or changing macOS security settings. It does not modify the system cursor or start automatically after reboot. Quit the menu-bar app or remove TigerTrail.app to stop using it. If the pet distracts you, use Pause & Hide.

## 2. Linux (X11/Xorg)

Python 3.10+ and an X11 desktop are needed.

```bash
bash portable/run-linux.sh
```

The launcher creates a local virtual environment and installs Qt for Python on the first and subsequent runs. It opens a tray menu (or a small controls window if your desktop has no tray). Use Quit to exit.

**Wayland limitation:** a normal client cannot reliably obtain a compositor-wide cursor position and place a click-through overlay everywhere. This preview deliberately rejects an active Wayland session. It does not claim global support in GNOME/KDE Wayland; a compositor-specific integration would be needed. Use X11 only if your setup supports it. Do not bypass security restrictions or alter your compositor configuration.

## 3. Windows

Install Python 3.10+ with the Python launcher (the official python.org installer), clone the repository or extract the source ZIP, then double-click `portable/run-windows.bat`. This creates a local virtual environment and installs the Qt dependency. Use the TigerTrail system-tray icon to switch pets, pause, resize, change speed or quit. No administrator access or registry change is required.

Both portable launchers require Internet access for the initial dependency install. After install, use the local environment's Python to run `portable/tigertrail.py` directly if you want to skip pip. Application runtime is offline.

## Preview and status

Open `preview/Tater-preview.gif` for the original pet adaptation; open `preview/Chibi-preview.gif` for the new Chibi pets (large round heads, plush bodies, short muzzles and thick tails); `preview/Muzzle-refinement.png` shows the new cleaner muzzle treatment. Both illustrated styles use simplified feline noses and mouths without moustache-like lines. The 3D styles remain unchanged. Open `preview/Storybook-2D-preview.gif` for the Storybook chase demo, or `preview/TigerTrail-preview.gif` and `preview/KittenTrail-preview.gif` for the 3D chase demos (uses the same original sprites and portable motion logic, not a screen recording of the native Mac app). The preview is illustrative and enlarged relative to actual desktop use.

Validation performed: all 1,904 RGBA frames checked; five motion tests pass; Qt offscreen smoke test confirms asset loading, input-transparent flags, resize, pause/resume and clean event-loop exit; macOS plist and shell syntax checked. Native macOS arm64 build, local code-signature verification, live pointer following, and menu-driven resizing were tested successfully on December 31, 2026. Linux X11 input/stacking behavior and Windows execution still need live desktop testing. Fullscreen Spaces, multi-monitor arrangements and compositor stacking may behave differently.

## Optional source adjustments

- `render_tiger.py` and `kitten_scene.py`: original procedural ray tracer and kitten model. Run `python render_tiger.py` for tiger or `python render_tiger.py kitten` for kitten only to regenerate artwork (requires NumPy and Pillow); assets are already included.
- `adapt_tater.py`: deterministic extraction and frame adaptation from a compatible local Tater atlas at `source_art/Tater-atlas.png`. The seven ready-to-use pet sprite sets are bundled; the original personal atlas is not included in the public repository and is not required for installation.
- `render_chibi.py`: original separate Chibi sprite generator (shorter anatomy, round feline features).
- `render_2d.py`: original SVG storybook sprite generator (requires CairoSVG and Pillow to regenerate art).
- `render_press.py` regenerates the macOS press frames with NumPy, Pillow and CairoSVG. It uses the bundled Tater texture.
- `macOS/TigerTrail.swift` and `macOS/PawTap.swift` implement the native Mac app. From the repo root, test playback and toe alignment with `xcrun swiftc macOS/PawTap.swift macOS/tests/PawTapTests.swift -o /tmp/tigertrail-paw-tests && /tmp/tigertrail-paw-tests`.
- `portable/motion.py` and `portable/tigertrail.py`: shared starter for Linux and Windows. Run motion tests with `cd portable && python -m unittest -v test_motion.py`.
- `preview/make_preview.py`: demo animation generator.

Dependencies retain their own licenses. The app runs locally and does not require a ChatGPT account.
