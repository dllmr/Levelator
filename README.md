# Levelator

A Python script for normalizing audio files to EBU R128 loudness standards using FFmpeg's two-pass loudnorm filter.

## Overview

Levelator performs professional audio normalization optimized for speech content, particularly podcasts and sermon recordings. It uses a two-pass approach to accurately normalize loudness while preserving dynamic range and reducing room noise during pauses.

## Features

- Two-pass loudness normalization for accurate EBU R128 compliance
- Noise gate to reduce room noise during speech pauses
- Targets podcast-friendly loudness levels (-16 LUFS)
- Maintains audio quality with 48kHz output sample rate

## Requirements

- Python 3.12 or higher
- FFmpeg with loudnorm filter support
- [uv](https://docs.astral.sh/uv/) (recommended) or standard Python

## Installation

Install uv (if not already installed):

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

## Usage

With uv (recommended):

```bash
uv run lvl.py input.wav output.wav
```

Or directly with Python:

```bash
./lvl.py input.wav output.wav
```

## Target Levels

- **Integrated Loudness (I)**: -16.0 LUFS
- **Loudness Range (LRA)**: +11.0 LU
- **True Peak (TP)**: -1.5 dBTP
- **Output Sample Rate**: 48kHz

These settings are optimal for podcast platforms (Spotify, Apple Podcasts, YouTube).

## Audio Processing Chain

1. **Noise Gate**: Reduces room noise below -50dB threshold during pauses
2. **Loudnorm (Pass 1)**: Analyzes input audio characteristics
3. **Loudnorm (Pass 2)**: Applies linear normalization based on analysis

## Adjusting the Noise Gate

If the noise gate is too aggressive or too gentle, edit the `threshold` value in `lvl.py`:

```python
agate=threshold=-50dB  # More negative = more aggressive
```

Common threshold values:
- `-40dB`: Light gating (removes only obvious noise)
- `-50dB`: Moderate gating (default)
- `-60dB`: Gentle gating (preserves more room tone)

## Technical Details

### Two-Pass Architecture

**First Pass (Analysis)**: Runs FFmpeg with the loudnorm filter to measure the input audio's loudness characteristics (integrated loudness, loudness range, true peak). The measurements are extracted as JSON data from stderr.

**Second Pass (Normalization)**: Uses the measurements from the first pass to apply linear normalization (`linear=true` mode) with the loudnorm filter for accurate and transparent loudness correction.

### Implementation Notes

- Uses PEP 723 inline script metadata (requires Python 3.12+)
- No external packages required (uses only stdlib: `subprocess`, `json`, `sys`)
- FFmpeg expected at `/usr/bin/ffmpeg`
- Uses `subprocess.run()` with `capture_output=True` to capture stderr where loudnorm outputs JSON statistics
- Parses JSON from stderr by locating opening `{` and closing `}` markers
- Error handling: exits with code 1 if FFmpeg fails in either pass
