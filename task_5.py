# x = [1, 2, 3, 4, 5]
# 

def moving_average(x, window_size):       
    moving_avg = []

    if window_size <= 0 or window_size > len(x):
        raise ValueError("Invalid window size")

    for i in range(len(x) - window_size + 1):
        s= 0                                                        # (sum)
        for j in range(window_size):
            s = s + x[i + j]
        avg = s / window_size
        moving_avg.append(avg)
    return moving_avg


#difference  compared to prev. example
def first_derivative(x):         
    first_deriv = []

    for i in range(1, len(x)):
        deriv = x[i] - x[i - 1]
        first_deriv.append(deriv) 

    return first_deriv                   


# rate of change
def second_derivative(x):        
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

