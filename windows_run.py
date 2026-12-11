"""Get Going Fast Windows launcher for the native RelayVSR inference pipeline."""
from pathlib import Path
import subprocess
import sys
from datetime import datetime

def frame_count(source):
    import av
    with av.open(str(source)) as container:
        if not container.streams.video:
            raise ValueError("Input has no video stream.")
        stream = container.streams.video[0]
        if stream.frames:
            return stream.frames
        return sum(1 for _ in container.decode(stream))

def upscale(source, progress=None):
    source = source.resolve()
    target = source.with_name(source.stem + "-RelayVSR-x4.mp4")
    if target.exists():
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        target = source.with_name(f"{source.stem}-RelayVSR-x4-{stamp}.mp4")
    print(f"Saving silent 4x video to {target}", flush=True)
    command = [sys.executable, str(Path(__file__).with_name("inference.py")), "--input", str(source), "--output", str(target)]
    if progress is None:
        subprocess.run(command, check=True)
    else:
        total = frame_count(source)
        if total < 1:
            raise ValueError("No video frames were found.")
        progress(0, total)
        with subprocess.Popen(command + ["--progress"], stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, text=True, bufsize=1,
                              encoding="utf-8", errors="replace") as process:
            for line in process.stdout:
                line = line.strip()
                if line.startswith("GGF_PROGRESS "):
                    try:
                        progress(int(line.split()[1]), total)
                    except (ValueError, IndexError):
                        print(line, flush=True)
                elif line:
                    print(line, flush=True)
            if process.wait():
                raise RuntimeError(f"RelayVSR stopped with exit code {process.returncode}. See the console for details.")
    if not target.is_file():
        raise RuntimeError("Upscaling finished without saving the output video.")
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
