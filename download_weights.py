"""Download pinned upstream weights and verify both files before marking setup ready."""
import hashlib
from pathlib import Path
from huggingface_hub import hf_hub_download

REVISION = "751954dc8adf34aa1d636a39fc548b9089703c85"
WEIGHTS = {
    "flash.safetensors": "7b8b8c99275fd5c4501b0589cc7b4c4506456a5df83160ef4e207e147b30f714",
    "wan.safetensors": "638acb6a27c17ba87b2e66a1770f17e61a99ad87cfff6fa3d3e05c2d57f2eb98",
}

def matches(path, expected):
    if not path.is_file():
        return False
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest() == expected

SIZES = {"flash.safetensors": 127759784, "wan.safetensors": 10066399024}

def inventory():
    folder = Path(__file__).resolve().parent / "weights"
    for name, size in SIZES.items():
        path = folder / name
        yield name, "Installed" if path.is_file() and path.stat().st_size == size else "Download needed"

def available():
    return all(state == "Installed" for _, state in inventory())

def install(report=print):
    folder = Path(__file__).resolve().parent / "weights"
    for name, digest in WEIGHTS.items():
        target = folder / name
        report(f"Verifying {name}…")
        if matches(target, digest):
            continue
        for endpoint in ("https://huggingface.co", "https://hf-mirror.com"):
            try:
                report(f"Downloading {name} from {endpoint}…")
                hf_hub_download(repo_id="kopper/RelayVSR", filename=name, revision=REVISION,
                                local_dir=folder, endpoint=endpoint, token=False, force_download=target.exists())
                if matches(target, digest):
                    break
                print(f"Checksum mismatch for {name} from {endpoint}", flush=True)
            except OSError as error:
                print(f"{endpoint}: {error}", flush=True)
            except Exception as error:
                print(f"Could not download from {endpoint}: {error}", flush=True)
        else:
            raise RuntimeError(f"Could not verify {name}. Check your connection and retry in Settings.")

if __name__ == "__main__":
    install()
