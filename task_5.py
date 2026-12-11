import os
# x = [1, 2, 3, 4, 5]
# 

def moving_average(x, window_size):       
    moving_avg = []

    for i in range(len(x) - window_size + 1): # O(N-W+1)
        s= 0                                                        # (sum)
        for j in range(window_size): #O(W)    
            s = s + x[i + j]
        avg = s / window_size
        moving_avg.append(avg)
    return moving_avg


#difference  compared to prev. example
def first_derivative(x):         
    first_deriv = []

    for i in range(1, len(x)):  #O(N)
        deriv = x[i] - x[i - 1]
        first_deriv.append(deriv) 

    return first_deriv                   


# rate of change
def second_derivative(x):         #O(N) 
    second_deriv = []

    for i in range(1, len(x) - 1):
        deriv = x[i + 1] - (2 *x[i]) + x[i-1]
        second_deriv.append(deriv) 

    return second_deriv   


def convolve(x, h):
    #list must be Ly= Lx + Lh - 1
    convolved = [0] * (len(x) +len(h)-1)  

    for i in range(len(x)):
        for j in range(len(h)):      
            convolved[i + j] = convolved[i + j] + (x[i] * h[j])           
    return convolved



































# wrappers for GUI
def moving_average_signal(sig, window_size):
    window_size = int(window_size)
    if window_size < 1 or window_size > len(sig[1]):
        raise ValueError(f"Window size must be between 1 and {len(sig[1])}")
    y = moving_average(sig[1], window_size)
    return list(range(len(y))), y            # expected files index from 0


def first_derivative_signal(sig):
    if len(sig[1]) < 2:
        raise ValueError("Signal needs at least 2 samples")
    y = first_derivative(sig[1])
    return list(range(len(y))), y


def second_derivative_signal(sig):
    if len(sig[1]) < 3:
        raise ValueError("Signal needs at least 3 samples")
    y = second_derivative(sig[1])
    return list(range(len(y))), y


def convolve_signals(sig1, sig2):
    y = convolve(sig1[1], sig2[1])
    start = int(sig1[0][0]) + int(sig2[0][0])   # output starts at start_x + start_h
    return list(range(start, start + len(y))), y


def _fmt(v):
    v = float(v)
    return str(int(v)) if v.is_integer() else str(round(v, 3))


def write_signal(path, indices, values):
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, "w") as f:
        f.write(f"0\n0\n{len(values)}\n")
        for i, v in zip(indices, values):
            f.write(f"{int(i)} {_fmt(v)}\n")


def compare_with_expected(indices, values, expected, tol=1e-3):
    """expected = (indices, values) parsed from output file.
    tol = 1e-3 because the files are rounded to 3 decimals."""
    exp_idx, exp_vals = expected
    if len(values) != len(exp_vals):
        return False, (f"Test case failed: expected {len(exp_vals)} samples, "
                       f"got {len(values)}")
    for k in range(len(values)):
        if int(indices[k]) != int(exp_idx[k]):
            return False, (f"Test case failed: index mismatch at position {k} "
                           f"(expected {int(exp_idx[k])}, got {int(indices[k])})")
        if abs(values[k] - exp_vals[k]) > tol:
            return False, (f"Test case failed: value mismatch at index {int(indices[k])} "
                           f"(expected {exp_vals[k]}, got {values[k]})")
    return True, "Test case passed successfully"