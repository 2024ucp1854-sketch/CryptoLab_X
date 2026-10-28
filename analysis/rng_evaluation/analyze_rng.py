import math
from collections import Counter
from pathlib import Path


# ============================================================
# CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "datasets" / "rng_samples"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "rng_evaluation"

REPORT_FILE = OUTPUT_DIR / "analysis_report.txt"

# Approximate 5% critical value for chi-square with 255 degrees
# of freedom.
CHI_SQUARE_CRITICAL = 293.25


# ============================================================
# REPORTING
# ============================================================

def print_and_save(message, report):
    """Print a message and save it to the report."""
    print(message)
    report.append(message)


# ============================================================
# 1. BYTE-FREQUENCY DISTRIBUTION
# ============================================================

def analyze_byte_frequency(data, report):
    print_and_save("\n1. BYTE-FREQUENCY DISTRIBUTION", report)

    total_bytes = len(data)

    if total_bytes == 0:
        print_and_save("No data available.", report)
        return

    frequencies = Counter(data)

    expected_frequency = total_bytes / 256

    chi_square = sum(
        (frequencies.get(value, 0) - expected_frequency) ** 2
        / expected_frequency
        for value in range(256)
    )

    minimum_frequency = min(
        frequencies.get(value, 0) for value in range(256)
    )

    maximum_frequency = max(
        frequencies.get(value, 0) for value in range(256)
    )

    print_and_save(
        f"Distinct byte values: {len(frequencies)}", report
    )

    print_and_save(
        f"Expected frequency per value: {expected_frequency:.2f}",
        report
    )

    print_and_save(
        f"Minimum observed frequency: {minimum_frequency}",
        report
    )

    print_and_save(
        f"Maximum observed frequency: {maximum_frequency}",
        report
    )

    print_and_save(
        f"Chi-square statistic: {chi_square:.4f}", report
    )

    print_and_save(
        f"Approximate critical value: {CHI_SQUARE_CRITICAL}",
        report
    )

    if chi_square < CHI_SQUARE_CRITICAL:
        interpretation = (
            "Does not reject uniformity at the 5% level."
        )
    else:
        interpretation = (
            "Rejects uniformity at the 5% level; investigate."
        )

    print_and_save(f"Interpretation: {interpretation}", report)


# ============================================================
# 2. BIT DISTRIBUTION / MONOBIT TEST
# ============================================================

def analyze_bit_distribution(data, report):
    print_and_save("\n2. BIT DISTRIBUTION / MONOBIT TEST", report)

    total_bits = len(data) * 8

    if total_bits == 0:
        print_and_save("No data available.", report)
        return

    ones = sum(byte.bit_count() for byte in data)
    zeros = total_bits - ones

    # For independent, equally likely bits:
    # standard deviation of the number of ones = sqrt(n / 4).
    z_score = (ones - total_bits / 2) / math.sqrt(total_bits / 4)

    percentage_ones = (ones / total_bits) * 100

    print_and_save(f"Total bits: {total_bits:,}", report)
    print_and_save(f"Zero bits: {zeros:,}", report)
    print_and_save(f"One bits: {ones:,}", report)

    print_and_save(
        f"Percentage of ones: {percentage_ones:.4f}%", report
    )

    print_and_save(f"Monobit z-score: {z_score:.4f}", report)

    if abs(z_score) < 1.96:
        interpretation = "Bit balance is acceptable at 5%."
    else:
        interpretation = (
            "Unusual bit balance at 5%; investigate."
        )

    print_and_save(f"Interpretation: {interpretation}", report)


# ============================================================
# 3. REPEATED PATTERNS
# ============================================================

def analyze_repeated_patterns(data, report):
    print_and_save("\n3. REPEATED PATTERNS", report)

    if len(data) < 2:
        print_and_save("Insufficient data.", report)
        return

    # Count adjacent pairs of identical bytes.
    adjacent_pairs = sum(
        data[i] == data[i + 1]
        for i in range(len(data) - 1)
    )

    # Divide data into non-overlapping four-byte blocks.
    block_size = 4
    complete_length = len(data) - (len(data) % block_size)

    blocks = [
        data[i:i + block_size]
        for i in range(0, complete_length, block_size)
    ]

    block_counts = Counter(blocks)

    # Count repeated occurrences beyond the first occurrence
    # of each four-byte block.
    repeated_blocks = sum(
        count - 1
        for count in block_counts.values()
        if count > 1
    )

    print_and_save(
        f"Adjacent identical-byte pairs: {adjacent_pairs}",
        report
    )

    print_and_save(
        f"Repeated four-byte block occurrences: {repeated_blocks}",
        report
    )

    print_and_save(
        "Interpretation: Some repetitions are expected by chance.",
        report
    )


# ============================================================
# 4. SERIAL CORRELATION
# ============================================================

def analyze_serial_correlation(data, report):
    print_and_save("\n4. SERIAL CORRELATION", report)

    n = len(data)

    if n < 2:
        print_and_save("Insufficient data.", report)
        return

    # Correlation between consecutive byte values.
    x_values = data[:-1]
    y_values = data[1:]

    mean_x = sum(x_values) / len(x_values)
    mean_y = sum(y_values) / len(y_values)

    covariance = sum(
        (x - mean_x) * (y - mean_y)
        for x, y in zip(x_values, y_values)
    )

    variance_x = sum(
        (x - mean_x) ** 2 for x in x_values
    )

    variance_y = sum(
        (y - mean_y) ** 2 for y in y_values
    )

    denominator = math.sqrt(variance_x * variance_y)

    if denominator == 0:
        correlation = 0.0
    else:
        correlation = covariance / denominator

    print_and_save(
        f"Lag-1 correlation: {correlation:.6f}", report
    )

    print_and_save(
        "Interpretation: Values near zero indicate little "
        "linear correlation between consecutive byte values.",
        report
    )


# ============================================================
# 5. RUNS TEST
# ============================================================

def analyze_runs_test(data, report):
    print_and_save("\n5. RUNS TEST", report)

    total_bits = len(data) * 8

    if total_bits < 2:
        print_and_save("Insufficient data.", report)
        return

    ones = sum(byte.bit_count() for byte in data)
    zeros = total_bits - ones

    if ones == 0 or zeros == 0:
        print_and_save(
            "Cannot perform the runs test: one bit value is absent.",
            report
        )
        return

    # Count transitions between adjacent bits within each byte.
    within_byte_transitions = sum(
        ((byte ^ (byte >> 1)) & 0x7F).bit_count()
        for byte in data
    )

    # Count transitions between consecutive bytes.
    # The least significant bit of the previous byte is compared
    # with the most significant bit of the next byte.
    boundary_transitions = sum(
        (data[i] & 1) != (data[i + 1] >> 7)
        for i in range(len(data) - 1)
    )

    # A sequence with T transitions contains T + 1 runs.
    runs = (
        within_byte_transitions
        + boundary_transitions
        + 1
    )

    expected_runs = (
        2 * ones * zeros / total_bits
    ) + 1

    variance = (
        2 * ones * zeros
        * (2 * ones * zeros - total_bits)
        / (total_bits**2 * (total_bits - 1))
    )

    if variance <= 0:
        print_and_save(
            "Runs-test variance is invalid.", report
        )
        return

    standard_deviation = math.sqrt(variance)

    z_score = (
        runs - expected_runs
    ) / standard_deviation

    print_and_save(f"Number of runs: {runs}", report)

    print_and_save(
        f"Expected runs: {expected_runs:.2f}", report
    )

    print_and_save(
        f"Runs-test z-score: {z_score:.4f}", report
    )

    if abs(z_score) < 1.96:
        interpretation = (
            "No significant deviation at the 5% level."
        )
    else:
        interpretation = (
            "Unusual number of runs; investigate."
        )

    print_and_save(
        f"Interpretation: {interpretation}", report
    )


# ============================================================
# ANALYZE ONE FILE
# ============================================================

def analyze_file(filename, report):
    file_path = DATA_DIR / filename

    if not file_path.exists():
        print_and_save(
            f"\n[SKIPPED] {filename} not found.", report
        )
        return

    data = file_path.read_bytes()

    print_and_save("\n" + "=" * 65, report)
    print_and_save(
        f"RANDOM DATA ANALYSIS: {filename}", report
    )
    print_and_save("=" * 65, report)

    print_and_save(
        f"File size: {len(data):,} bytes", report
    )

    if not data:
        print_and_save(
            "Cannot analyze an empty file.", report
        )
        return

    analyze_byte_frequency(data, report)
    analyze_bit_distribution(data, report)
    analyze_repeated_patterns(data, report)
    analyze_serial_correlation(data, report)
    analyze_runs_test(data, report)

    print_and_save(
        "\nNOTE: These tests do not prove cryptographic security.",
        report
    )


# ============================================================
# MAIN FUNCTION
# ============================================================

def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    report = []

    header = [
        "=" * 65,
        "CRYPTOGRAPHIC RANDOM NUMBER GENERATOR ANALYSIS",
        "=" * 65,
    ]

    for line in header:
        print_and_save(line, report)

    # The third sample is generated using .NET on Linux.
    # It is NOT a Windows CNG sample.
    filenames = [
    "linux_urandom.bin",
    "openssl_random.bin",
    "dotnet_linux_random.bin",
    "windows_random.bin",
]

    for filename in filenames:
        analyze_file(filename, report)

    REPORT_FILE.write_text(
        "\n".join(report) + "\n",
        encoding="utf-8"
    )

    print(f"\nReport saved to: {REPORT_FILE}")


if __name__ == "__main__":
    main()