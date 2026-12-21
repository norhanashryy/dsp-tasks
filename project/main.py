
import math


# Choose the appropriate window according to stopband attenuation
def choose_window(attenuation):

    if attenuation <= 21:
        return "rectangular"

    elif attenuation <= 44:
        return "hann"

    elif attenuation <= 53:
        return "hamming"

    elif attenuation <= 74:
        return "blackman"

    else:
        raise ValueError("Unsupported stopband attenuation")


# Calculate the number of filter coefficients
def calculate_length(window, transition_band):

    if window == "rectangular":
        constant = 0.9

    elif window == "hann":
        constant = 3.1

    elif window == "hamming":
        constant = 3.3

    else:
        constant = 5.5

    length = math.ceil(constant / transition_band)  # rounding to the nearest odd number because it needs to be symmetric and odd

    # Number of coefficients must be odd
    if length % 2 == 0:
        length += 1

    return length


# Calculate the ideal low pass impulse response
def low_pass(fc, n):
    if n == 0:
        return 2 * fc

    else:
        return math.sin(2 * math.pi * fc * n) / (math.pi * n)


# Calculate the ideal impulse response for any filter type
def calculate_ideal_response(filter_type, n, f1, f2=0):

    if filter_type == "low pass":
        return low_pass(f1, n)

    elif filter_type == "high pass":
        return (1 if n == 0 else 0) - low_pass(f1, n)

    elif filter_type == "band pass":
        return low_pass(f2, n) - low_pass(f1, n)

    elif filter_type == "band stop":
        band_pass = low_pass(f2, n) - low_pass(f1, n)

        return (1 if n == 0 else 0) - band_pass

    else:
        raise ValueError("Invalid filter type")


# Calculate the window value
def calculate_window(window, n, length):

    if window == "rectangular":
        return 1

    elif window == "hann":
        return 0.5 + 0.5 * math.cos(2 * math.pi * n / length)

    elif window == "hamming":
        return 0.54 + 0.46 * math.cos(2 * math.pi * n / length)

    elif window == "blackman":
        return (0.42
                + 0.5 * math.cos(2 * math.pi * n / (length -1))
                + 0.08 * math.cos(4 * math.pi * n /  (length -1)))


# Main reusable FIR filter design function
def design_fir_filter(filter_type, fs, attenuation,
                      fc=0, f1=0, f2=0, transition_band=0):

    filter_type = filter_type.lower()

    # Normalize transition bandwidth
    delta = transition_band / fs

    # Choose window
    window = choose_window(attenuation)

    # Calculate filter length
    length = calculate_length(window, delta)

    # Adjust cutoff frequencies
    if filter_type == "low pass":
        fc = (fc + transition_band / 2) / fs

    elif filter_type == "high pass":
        fc = (fc - transition_band / 2) / fs

    elif filter_type == "band pass":
        f1 = (f1 - transition_band / 2) / fs
        f2 = (f2 + transition_band / 2) / fs

    elif filter_type == "band stop":
        f1 = (f1 + transition_band / 2) / fs
        f2 = (f2 - transition_band / 2) / fs

    else:
        raise ValueError("Invalid filter type")

    # Check adjusted frequencies
    if filter_type in ["low pass", "high pass"]:
        if fc <= 0 or fc >= 0.5:
            raise ValueError("Invalid cutoff frequency")

    else:
        if f1 <= 0 or f2 >= 0.5 or f1 >= f2:
            raise ValueError("Invalid band frequencies")

    # Calculate coefficients
    half = length // 2

    coefficients = []

    for n in range(-half, half + 1):

        hd = calculate_ideal_response(filter_type, n, fc if filter_type in ["low pass", "high pass"] else f1,f2)

        w = calculate_window(window, n, length)

        h = hd * w

        coefficients.append((n, h))

    return coefficients


# Save coefficients to a text file
def save_coefficients(coefficients, filename):

    with open(filename, "w") as file:

        for n, value in coefficients:
            file.write(f"{n} {value:.10f}\n")


# Print coefficients
def print_coefficients(coefficients):

    for n, value in coefficients:
        print(n, value)


if __name__ == "__main__":
    coefficients = design_fir_filter(
        filter_type="low pass", fs=8000, attenuation=50,
        fc=1500, transition_band=500)
    print_coefficients(coefficients)
    save_coefficients(coefficients, "LPFCoefficients.txt")