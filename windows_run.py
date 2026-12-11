"""Get Going Fast Windows launcher for the native RelayVSR inference pipeline."""
from pathlib import Path
import subprocess
import sys
from datetime import datetime

def main():
    if len(sys.argv) > 2:
        print("Drag one video at a time onto run.bat.")
        return 1
    value = sys.argv[1] if len(sys.argv) == 2 else input("Drag a video into this window, then press Enter: ").strip().strip('"')
    source = Path(value).resolve()
    if not source.is_file():
        print("Could not find that video.")
        return 1
    target = source.with_name(source.stem + "-RelayVSR-x4.mp4")
    if target.exists():
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        target = source.with_name(f"{source.stem}-RelayVSR-x4-{stamp}.mp4")
    print(f"Saving silent 4x video to {target}", flush=True)
    return subprocess.call([sys.executable, str(Path(__file__).with_name("inference.py")), "--input", str(source), "--output", str(target)])

if __name__ == "__main__":
    raise SystemExit(main())
