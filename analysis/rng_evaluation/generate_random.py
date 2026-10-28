import os
import subprocess
from pathlib import Path

# Generate 1 MiB = 1,048,576 bytes per mechanism
SIZE = 1024 * 1024

# Project directories
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "datasets" / "rng_samples"


def generate_linux_urandom():
    """Generate random bytes using Linux /dev/urandom."""
    output_file = DATA_DIR / "linux_urandom.bin"

    with open("/dev/urandom", "rb") as source:
        data = source.read(SIZE)

    output_file.write_bytes(data)

    print(f"[SUCCESS] Linux /dev/urandom: {len(data)} bytes")


def generate_openssl_random():
    """Generate random bytes using OpenSSL."""
    output_file = DATA_DIR / "openssl_random.bin"

    try:
        subprocess.run(
            [
                "openssl",
                "rand",
                "-out",
                str(output_file),
                str(SIZE)
            ],
            check=True
        )

        print(
            f"[SUCCESS] OpenSSL rand: "
            f"{output_file.stat().st_size} bytes"
        )

    except FileNotFoundError:
        print("[ERROR] OpenSSL is not installed or not in PATH.")

    except subprocess.CalledProcessError as error:
        print(f"[ERROR] OpenSSL failed: {error}")


def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    print("=" * 50)
    print("CRYPTOGRAPHIC RANDOM DATA GENERATOR")
    print("=" * 50)
    print(f"Output directory: {DATA_DIR}")
    print(f"Target size: {SIZE} bytes (1 MiB)\n")

    generate_linux_urandom()
    generate_openssl_random()

    print("\nGeneration completed.")


if __name__ == "__main__":
    main()