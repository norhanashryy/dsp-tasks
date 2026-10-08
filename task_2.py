
import numpy as np
import matplotlib.pyplot as plt
import os


def generate_signal(signal_type, amplitude, frequency, phase, sampling_frequency):
    """

    Sine:
        x(t) = A sin(2*pi*f*t + theta)

    Cosine:
        x(t) = A cos(2*pi*f*t + theta)

    Sampling theorem:
        Fs >= 2F
    """

    if sampling_frequency < 2 * frequency:
        raise ValueError(
            f"Sampling frequency must be at least {2 * frequency} Hz."
        )

    # Generate 3 cycles of the signal
    duration = 3 / frequency

    t = np.arange(
        0,
        duration,
        1 / sampling_frequency
    )

    if signal_type == "Sine Wave":
        values = amplitude * np.sin(
            2 * np.pi * frequency * t + phase
        )

    elif signal_type == "Cosine Wave":
        values = amplitude * np.cos(
            2 * np.pi * frequency * t + phase
        )

    else:
        raise ValueError("Invalid signal type.")

    # Sample indices
    indices = list(range(len(t)))

    return indices, list(values), t


def plot_continuous(t, values, title):
    """
    Plot signal as a continuous waveform.
    """

    fig, ax = plt.subplots(figsize=(10, 4))

    ax.plot(t, values)

    ax.set_title(title)
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Amplitude")
    ax.grid(True, linestyle=":", alpha=0.7)

    return fig


def plot_discrete(indices, values, title):
    """
    Plot signal as a discrete signal.
    """

    fig, ax = plt.subplots(figsize=(10, 4))

    markerline, stemlines, baseline = ax.stem(
        indices,
        values
    )

    ax.set_title(title)
    ax.set_xlabel("n")
    ax.set_ylabel("Amplitude")
    ax.grid(True, linestyle=":", alpha=0.7)

    return fig


def save_plot(fig, name, folder="output"):
    """
    Save generated plot.
    """

    os.makedirs(folder, exist_ok=True)

    fig.savefig(
        os.path.join(folder, f"{name}.png"),
        dpi=150,
        bbox_inches="tight"
    )

