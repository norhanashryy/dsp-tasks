import math
import os
import io
import tempfile
import contextlib



# Normalized cross-correlation (periodic)
def correlate(signal1, signal2):
    x1 = list(signal1)
    x2 = list(signal2)

    # make both signals the same length by adding zeros
    # while len(x1) < len(x2):
    #     x1.append(0)
    # while len(x2) < len(x1):
    #     x2.append(0)
    N = len(x1)

    # the normalization value (bottom of the equation)
    sum1 = 0
    sum2 = 0
    for n in range(N):
        sum1 = sum1 + x1[n] ** 2
        sum2 = sum2 + x2[n] ** 2
    norm = math.sqrt(sum1 * sum2) / N
    if norm == 0:
        return [0.0] * N

    result = []
    for j in range(N):
        total = 0
        for n in range(N):
            #assuming its periodic becaus eit matches the input output
            total = total + x1[n] * x2[(n + j) % N]  # % N wraps around periodic
        result.append((total / N) / norm)
    return result


# Time delay = lag of the biggest correlation value / Fs
def time_delay(x1, x2, Fs):
    r = correlate(x1, x2)
    lag = 0
    for j in range(len(r)):
        if abs(r[j]) > abs(r[lag]):
            #find the max correlation   #0 12 3 -4 5 7 8      1/fs
            lag = j
    return lag / Fs #lag=samples, Fs=samples/sec, lag/Fs=seconds


# Average of the max correlation between the test signal and one class
def class_average(test, templates):
    total = 0
    for template in templates:
        r = correlate(test, template)
        total = total + max(r)
    return total / len(templates)


def Compare_Signals(file_name, Your_indices, Your_samples):
    expected_indices = []
    expected_samples = []
    with open(file_name, 'r') as f:
        line = f.readline()
        line = f.readline()
        line = f.readline()
        line = f.readline()
        while line:
            L = line.strip()
            if len(L.split(' ')) == 2:
                L = line.split(' ')
                V1 = int(L[0])
                V2 = float(L[1])
                expected_indices.append(V1)
                expected_samples.append(V2)
                line = f.readline()
            else:
                break
    print("Current Output Test file is: ")
    print(file_name)
    print("\n")
    if len(expected_samples) != len(Your_samples) or len(expected_indices) != len(Your_indices):
        print("Shift_Fold_Signal Test case failed, your signal have different length from the expected one")
        return
    for i in range(len(Your_indices)):
        if (Your_indices[i] != expected_indices[i]):
            print("Shift_Fold_Signal Test case failed, your signal have different indicies from the expected one")
            return
    for i in range(len(expected_samples)):
        if abs(Your_samples[i] - expected_samples[i]) < 0.01:
            continue
        else:
            print("Correlation Test case failed, your signal have different values from the expected one")
            return
    print("Correlation Test case passed successfully")






















# Read the samples of a signal file
def read_signal_from_lines(lines):
    pairs = []    # lines like: index value
    singles = []  # lines with only one number (or a long row of numbers)
    for line in lines:
        parts = line.replace(",", " ").split()
        if len(parts) == 2:
            pairs.append(float(parts[1]))
        else:
            for p in parts:
                singles.append(float(p))
    if len(pairs) > 0:
        return pairs
    return singles


def read_signal(file_name):
    with open(file_name, "r") as f:
        return read_signal_from_lines(f)

# ---------- helper for the GUI ----------
# Runs Compare_Signals on an uploaded expected file and returns the last printed line
def compare_bytes(expected_bytes, indices, samples):
    with tempfile.NamedTemporaryFile("wb", suffix=".txt", delete=False) as tmp:
        tmp.write(expected_bytes)
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            Compare_Signals(tmp.name, list(indices), list(samples))
    except Exception as e:
        buf.write(f"Compare error: {e}")
    finally:
        os.remove(tmp.name)
    lines = [l for l in buf.getvalue().strip().splitlines() if l.strip()]
    return lines[-1] if lines else "Compare_Signals: no output"