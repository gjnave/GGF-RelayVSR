"""Get Going Fast Windows launcher for the native RelayVSR inference pipeline."""
from pathlib import Path
import subprocess
import sys
from datetime import datetime

def upscale(source):
    source = source.resolve()
    target = source.with_name(source.stem + "-RelayVSR-x4.mp4")
    if target.exists():
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        target = source.with_name(f"{source.stem}-RelayVSR-x4-{stamp}.mp4")
    print(f"Saving silent 4x video to {target}", flush=True)
    subprocess.run([sys.executable, str(Path(__file__).with_name("inference.py")), "--input", str(source), "--output", str(target)], check=True)
    return target

def main():
    import download_weights
    from gui import main as open_gui
    if len(sys.argv) > 2:
        print("Drag one video at a time onto run.bat.")
        return 1
    if len(sys.argv) == 2 and download_weights.available():
        path = Path(sys.argv[1])
        if not path.is_file():
            print("Could not find that video.")
            return 1
        upscale(path)
    else:
        open_gui(sys.argv[1] if len(sys.argv) == 2 else None)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
