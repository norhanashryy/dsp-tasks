# Task 8: FIR filtering
from project.main import design_fir_filter, choose_window
from task_5 import convolve_signals   # direct method
from task_6 import dft, idft          # fast method


def design(filter_type, fs, attenuation, transition_band, fc=0, f1=0, f2=0):
    """Returns h as (indices, values), the same shape as the other signals."""
    pairs = design_fir_filter(filter_type, fs, attenuation, fc=fc, f1=f1, f2=f2,
                              transition_band=transition_band)
    return [n for n, _ in pairs], [v for _, v in pairs]


def filter_direct(x, h):             # y = x * h in the time domain.
    return convolve_signals(x, h)


def filter_fast(x, h, fs):          #y = IDFT( DFT(x) . DFT(h) )
    x_idx, x_val = x
    h_idx, h_val = h
    N = len(x_val) + len(h_val) - 1          # length of the linear convolution

    # zero-pad both to N, otherwise the result wraps around (circular)
    x_pad = list(x_val) + [0] * (N - len(x_val))
    h_pad = list(h_val) + [0] * (N - len(h_val))

    X = dft(x_pad, fs)[0]
    H = dft(h_pad, fs)[0]
    y = idft([a * b for a, b in zip(X, H)])

    start = int(x_idx[0] + h_idx[0])         # first output index
    return list(range(start, start + N)), list(y)


def save_coefficients(h, file_name):
    idx, val = h
    with open(file_name, "w") as f:
        f.write(f"0\n0\n{len(idx)}\n")
        for n, v in zip(idx, val):
            f.write(f"{int(n)} {v:.10f}\n")