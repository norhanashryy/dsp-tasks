import matplotlib.pyplot as plt
import os
import matplotlib.pyplot as plt 

def parse_signal(lines):
    n = int(lines[2])
    indices, values = [], []
    for line in lines[3:3 + n]:
        i, v = line.split()
        indices.append(int(i))
        values.append(float(v))
    return indices, values

def read_signal(file_path):
    with open(file_path, 'r') as file:
        lines = file.readlines()
    return parse_signal(lines)

def save_plot(fig, name, folder="output"):
    os.makedirs(folder, exist_ok=True)
    fig.savefig(os.path.join(folder, f"{name}.png"), dpi=150, bbox_inches="tight")

def add_signals(signals):
    results= {}

    for indices, values in signals:
        for i, val in zip(indices, values):
            results[i] = results.get(i, 0) + val

    result_indices = sorted(results)
    result_values = [results[i] for i in result_indices]
    return result_indices, result_values


def multiply_signal(indices, values, constant):
    multiplied_values = [value * constant for value in values]
    return indices, multiplied_values

def subtract_signals(signal1, signal2):
    indices1, values1 = signal1
    indices2, values2 = signal2
    multiplied_indices, multiplied_values = multiply_signal(indices2, values2, -1)
    return add_signals([(indices1, values1), (multiplied_indices, multiplied_values)])

def shift_signal(indices, values, shift):
    # for delays, shift right = add k to shift indices and vice versa
    shifted_indices = [i + shift for i in indices]
    return shifted_indices, values

# n = 0, 1, 2 ->  
# val = 4, 9, 2 -> 

# y(-0) =y(0)= x(0) = 4
# y(-1) = x(-(-1)) = x(1) = 9 
# y(-2) = x(2) = 2

# n = 0, -1, -2
# val = 4, 9, 2

# n= -2, -1, 0
# val = 2, 9, 4

def fold_signal(indices, values):
    indices1 = indices[::-1]
    indices1 =[-i for i in indices1] 
    values1 = values[::-1]
    return indices1, values1 


def plot_signal(indices, values, title):
    fig, ax = plt.subplots(figsize=(10, 4))
    markerline, stemlines, baseline = ax.stem(indices, values)
    plt.setp(markerline, color="#8E7CC3")
    plt.setp(stemlines, color='#9CAF88')
    plt.setp(baseline, color='#555555')
    ax.set_title(title)
    ax.set_xlabel('n')
    ax.set_ylabel('x[n]')
    ax.grid(True, linestyle=':', alpha=0.7)
    return fig        

if __name__ == "__main__":
    s1 = read_signal('signal1.txt')
    s2 = read_signal('signal2.txt')
    print("add:", *add_signals([s1, s2]))
    print("sub:", *subtract_signals(s1, s2))
    print("mul:", *multiply_signal(*s1, 3))
    print("shift:", *shift_signal(*s1, 2))
    print("fold:", *fold_signal(*s1))
    plot_signal(*s1, 'signal1')
    plot_signal(*s2, 'signal2')
    plt.show()