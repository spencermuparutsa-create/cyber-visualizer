# CYBER-DITHER 3D MUSIC VISUALIZER

An immersive, interactive cyberpunk 3D music visualizer built with **Python**, **JavaScript**, **Three.js**, and the **Web Audio API**. Features real-time FFT frequency extraction, adaptive color intelligence, Bayer matrix dithering, and custom GLSL glitch post-processing shaders.

---

## ⚡ Quick Start

Launch the local server with Python (zero external dependencies required):

```bash
python3 server.py
```

Then open your browser to:
👉 **[http://localhost:8080](http://localhost:8080)**

---

## 🚀 Key Features

### 1. Visual Style & Atmosphere
- **Cyberpunk Digital Aesthetic**: High-contrast neon cyan, hot magenta, electric acid green, and ultraviolet purple against a deep obsidian background.
- **Dynamic 3D Geometry**: Concentric morphing cyber-core (faceted icosahedron, wireframe polyhedrons, torus knots) surrounded by orbiting cubes, pyramids, toruses, and crystal shards.
- **Instanced Holographic Warp Field**: 2,000+ particles streaming forward in a cylindrical vortex tunnel.
- **Audio-Reactive Floor & Ceiling Grid**: Perspective neon grid undulating to sub-bass frequency waves.

### 2. Music-Reactive Visual Effects (Web Audio API)
- **Sub-Bass & Bass (20 - 250 Hz)**: Drives core expansion pulses, camera recoil, and undulating floor ripples.
- **Midrange (250 - 2500 Hz)**: Drives multi-axis polyhedron rotations, orbital debris expansion, and shape vertex displacement.
- **High Frequencies (2500 - 16000 Hz)**: Triggers particle sparkle, high-frequency jitter, and shader glitch slices.
- **Overall Energy & Volume**: Modulates global visual intensity, emissive bloom, and lighting brightness.

### 3. Adaptive Color Intelligence
The engine continuously analyzes tempo and smoothed musical energy (EMA) to adapt the entire environment:
- **Fast / Energetic Music**:
  - Hyper-saturated neon colors (electric blue, cyan, magenta, acid green).
  - Rapid color transitions and intense emissive glows.
  - Aggressive Bayer dithering, chromatic aberration, and transient glitch tears.
  - High-speed particle vortex and explosive object movements.
- **Slow / Mellow Music**:
  - Muted, desaturated color palette (midnight navy, charcoal, slate teal, dusty purple).
  - Slower, organic floating rotations.
  - Reduced particle speed and softer, clean digital dithering.
  - Near-zero glitch tearing for a calming, atmospheric experience.

### 4. Custom GLSL Dithering & Glitch Post-Processing
Implemented via a custom screen-space GLSL shader pipeline:
- **8x8 Bayer Matrix Dithering**: True ordered dithering with quantized color steps.
- **Chromatic Aberration (RGB Channel Splitting)**: Radial and directional color separation scaling with musical transients.
- **CRT Scanlines & Vignette**: Phosphor scanline simulation with corner darkening.
- **Dynamic Glitch Slices**: Transient horizontal scanline displacement triggered by kick drum / snare transients.

### 5. Interactive Floating HUD & Controls
- **START / STOP**: Plays or pauses audio playback and visual animations.
- **MUTE / UNMUTE**: Mutes sound without stopping visuals; unmuting restores volume.
- **SPEED CONTROLS**: Adjust playback speed between `0.5x`, `0.75x`, `1.0x`, `1.25x`, `1.5x`, `2.0x`, plus a `1x RESET` button.
- **VOLUME & INTENSITY SLIDERS**: Responsive neon sliders for master volume and visual intensity.
- **PALETTE SELECTOR**: Switch between *Adaptive Intelligence (Auto)*, *Cyberpunk Neon*, *Acid Matrix*, *Vaporwave Sunset*, *Midnight Muted*, and *Monochrome Dither*.
- **AUDIO SOURCES**:
  - Includes two built-in procedurally synthesized 44.1kHz demo tracks (`cyber_overdrive_140bpm.wav` & `neon_rain_ambient.wav`).
  - **Upload / Drag & Drop**: Drop any `.mp3`, `.wav`, or `.ogg` file onto the browser window.
  - **Live Microphone**: Click `MIC` to visualize live audio/music input from your microphone!
- **MINI SPECTRUM HUD**: Real-time oscilloscope and frequency bar analyzer embedded into the HUD.

---

## ⌨️ Keyboard Shortcuts

| Key | Action |
| :--- | :--- |
| `Space` | Play / Pause Audio & Visualizer |
| `M` | Mute / Unmute Audio |
| `[` / `]` | Decrease / Increase Playback Speed |
| `↑` / `↓` | Increase / Decrease Volume |
| `F` | Toggle Fullscreen |
| `H` | Hide / Show HUD Overlay |
| Drag & Drop | Drop any audio file onto the browser window to play |

---

## 📁 Project Structure

```
cyber-visualizer/
├── server.py                   # Python HTTP server with RFC 7233 Range requests & track API
├── generate_samples.py         # Procedural WAV track generator (140 BPM cyber & 68 BPM ambient)
├── test_server.py              # Server & API test suite
├── audio/                      # Audio tracks directory
│   ├── cyber_overdrive_140bpm.wav
│   └── neon_rain_ambient.wav
├── index.html                  # Cyberpunk HUD interface & Three.js canvas container
├── css/
│   └── style.css               # Cyberpunk styling, neon borders, and animations
└── js/
    ├── app.js                  # Main entry point & 60 FPS animation loop
    ├── audio-manager.js        # Web Audio API engine (FFT, transients, BPM, playbackRate)
    ├── color-intelligence.js   # Adaptive color engine (smooth LERP between energetic & mellow)
    ├── visualizer-scene.js     # Three.js 3D scene (morphing core, orbiting debris, particle tunnel)
    ├── ui-controller.js        # HUD controls, shortcuts, and frequency spectrum canvas
    └── shaders/
        ├── DitherGlitchShader.js # Custom GLSL post-processing shader (Bayer 8x8, RGB split, glitch)
        └── CyberComposer.js    # Self-contained post-processing quad pipeline
```
