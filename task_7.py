import math
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
import matplotlib.pyplot as plt


# Read the samples of a signal file
def read_signal(file_name):
    pairs = []    # lines like: index value
    singles = []  # lines with only one number (or a long row of numbers)
    with open(file_name, "r") as f:
        for line in f:
            parts = line.replace(",", " ").split()
            if len(parts) == 2:
                pairs.append(float(parts[1]))
            else:
                for p in parts:
                    singles.append(float(p))
    if len(pairs) > 0:
        return pairs
    return singles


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


# ---------- Buttons ----------

def run_correlation():
    file1 = filedialog.askopenfilename(title="Select signal 1")
    file2 = filedialog.askopenfilename(title="Select signal 2")
    if not file1 or not file2:
        return
    r = correlate(read_signal(file1), read_signal(file2))
    indices = list(range(len(r)))

    expected = filedialog.askopenfilename(title="Select expected output (or Cancel)")
    if expected:
        Compare_Signals(expected, indices, r)  # result is printed in the console

    plt.figure()
    plt.stem(indices, r)
    plt.title("Correlation")
    plt.xlabel("Lag")
    plt.show()


def run_time_delay():
    file1 = filedialog.askopenfilename(title="Select signal 1")
    file2 = filedialog.askopenfilename(title="Select signal 2")
    if not file1 or not file2:
        return
    Fs = simpledialog.askfloat("Input", "Enter Fs:")
    if not Fs:
        return
    delay = time_delay(read_signal(file1), read_signal(file2), Fs)
    messagebox.showinfo("Time delay", "Time delay = " + str(delay) + " seconds")


def run_classification():
    files1 = filedialog.askopenfilenames(title="Select ALL Class 1 (down) files")
    files2 = filedialog.askopenfilenames(title="Select ALL Class 2 (up) files")
    test_file = filedialog.askopenfilename(title="Select the test file")
    if not files1 or not files2 or not test_file:
        return

    class1 = []
    for file_name in files1:
        class1.append(read_signal(file_name))
    class2 = []
    for file_name in files2:
        class2.append(read_signal(file_name))

    test = read_signal(test_file)
    avg1 = class_average(test, class1)
    avg2 = class_average(test, class2)

    if avg1 > avg2:
        answer = "Class 1 (down movement)"
    else:
        answer = "Class 2 (up movement)"

    messagebox.showinfo("Result", answer +
                        "\nClass 1 average = " + str(round(avg1, 4)) +
                        "\nClass 2 average = " + str(round(avg2, 4)))


# Call this function from your framework to add the menu
def add_correlation_menu(menubar):
    menu = tk.Menu(menubar, tearoff=0)
    menu.add_command(label="Direct correlation", command=run_correlation)
    menu.add_command(label="Time delay", command=run_time_delay)
    menu.add_command(label="Classify", command=run_classification)
    menubar.add_cascade(label="Correlation", menu=menu)


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Correlation")
    root.geometry("400x200")
    menubar = tk.Menu(root)
    add_correlation_menu(menubar)
    root.config(menu=menubar)
    root.mainloop()
