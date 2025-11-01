#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///

import subprocess
import json
import sys

ffmpeg_bin = '/usr/bin/ffmpeg'
target_il = -16.0
target_lra = 11.0
target_tp = -1.5
samplerate = '48k'

if len(sys.argv) != 3:
    print(f"Usage: {sys.argv[0]} input.wav output.wav")
    sys.exit(1)

ff_args = [
    ffmpeg_bin, '-hide_banner',
    '-i', sys.argv[1],
    '-af', f'agate=threshold=-50dB:ratio=2:attack=10:release=100,loudnorm=I={target_il}:LRA={target_lra}:tp={target_tp}:print_format=json',
    '-f', 'null', '-'
]

print("First pass...")
result = subprocess.run(ff_args, capture_output=True, text=True)

if result.returncode == 0:
    stderr_lines = result.stderr.splitlines()
    # Find the JSON block in stderr (starts with '{' and ends with '}')
    json_start = None
    for i, line in enumerate(stderr_lines):
        if line.strip().startswith('{'):
            json_start = i
            break

    if json_start is not None:
        json_lines = []
        for line in stderr_lines[json_start:]:
            json_lines.append(line)
            if line.strip().endswith('}'):
                break
        stats = json.loads('\n'.join(json_lines))
    else:
        print("Failed to find JSON output in ffmpeg stderr")
        sys.exit(1)
    loudnorm_string = (
        f"agate=threshold=-50dB:ratio=2:attack=10:release=100,"
        f"loudnorm=print_format=summary:linear=true:"
        f"I={target_il}:LRA={target_lra}:tp={target_tp}:"
        f"measured_I={stats['input_i']}:"
        f"measured_LRA={stats['input_lra']}:"
        f"measured_tp={stats['input_tp']}:"
        f"measured_thresh={stats['input_thresh']}:"
        f"offset={stats['target_offset']}"
    )
else:
    print(result.stderr)
    sys.exit(1)

ff_args = [
    ffmpeg_bin, '-y', '-hide_banner', '-nostats',
    '-i', sys.argv[1],
    '-af', loudnorm_string,
    '-ar', samplerate,
    sys.argv[2]
]

print("Second pass...")
result = subprocess.run(ff_args, capture_output=True, text=True)

if result.returncode == 0:
    print(result.stderr)
    sys.exit(0)
else:
    print(result.stderr)
    sys.exit(1)
