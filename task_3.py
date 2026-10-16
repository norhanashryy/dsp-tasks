import numpy as np
import os
import matplotlib.pyplot as plt

def quantize_signal(signal, num_levels):
    signal = np.array(signal, dtype=float)      #  lists or arrays
    n = signal.size
    num_levels = int(num_levels)
    num_bits = int(np.ceil(np.log2(num_levels)))

    # step 1: get min and max values    
    min_val = np.min(signal)
    max_val = np.max(signal)

    # step 2: calculate the quantization step size
    #delta = max-min / levels
    step_size = (max_val - min_val) / num_levels

    #step 3: get the intervals    
    k = np.arange(num_levels)
    intervals = min_val + k * step_size

    # step 4: midpoint of each interval
    representative_values = intervals + step_size / 2


    # step 5: quantize each sample
    interval_indices = []
    encoded = []
    quantized = []
    errors = []

    for sample in signal:
        # Find which interval contains the sample
        j = int((sample - min_val) // step_size)

        # The maximum sample belongs to the last interval
        j = min(j, num_levels - 1)

        # Get the midpoint of that interval
        q = representative_values[j]

        # Save the interval number (starting from 1)
        interval_indices.append(j + 1)

        # Convert the interval number to binary
        code = bin(j)[2:].zfill(num_bits)
        encoded.append(code)

        # Save the quantized value
        quantized.append(q)

        # Calculate and save the error
        error = q - sample
        errors.append(error)

    return interval_indices, encoded, quantized, errors



def bits_to_levels(bits):
    return 2 ** int(bits)

def plot_quantized(indices, original, quantized, title):
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.stem(indices, original, linefmt="C0-", markerfmt="C0o", basefmt="k-", label="Original")
    ax.step(indices, quantized, where="mid", color="C1", label="Quantized")
    ax.plot(indices, quantized, "s", color="C1", markersize=4)
    ax.set_title(title)
    ax.set_xlabel("n")
    ax.set_ylabel("Amplitude")
    ax.grid(True, linestyle=":", alpha=0.7)
    ax.legend()
    return fig

def plot_error(indices, errors, title):
    fig, ax = plt.subplots(figsize=(10, 3))
    ax.stem(indices, errors, linefmt="C3-", markerfmt="C3o", basefmt="k-")
    ax.set_title(title)
    ax.set_xlabel("n")
    ax.set_ylabel("Error")
    ax.grid(True, linestyle=":", alpha=0.7)
    return fig

def write_quantization_output(file_path, encoded, quantized, intervals=None, errors=None):
    folder = os.path.dirname(file_path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(file_path, "w") as f:
        f.write("0\n0\n")
        f.write(f"{len(encoded)}\n")
        for i in range(len(encoded)):
            if intervals is None:
                f.write(f"{encoded[i]} {round(quantized[i], 4)}\n")
            else:
                f.write(f"{intervals[i]} {encoded[i]} "
                        f"{round(quantized[i], 4)} {round(errors[i], 4)}\n")