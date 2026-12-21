import cmath
import math

"""

fourier coeff. = X[k]  = a+jb
magnitude/ampl. = |X[k]| = sqrt(a^2 + b^2)
phase = angle(X[k]) = atan2(b, a)   ==> math.atan2 (rad) 

k is the index of the freq. bin (it spans 0 toN-1)
f[k] = k * Fs / N  (Hz)  ==> freq. of the kth bin

"""


# DFT on input
def dft(x, Fs): 
    N = len(x)

    Xf = []
    magnitude = []
    phases = []
    freqs = []
    for k in range(N): # for every freq we calculate; 
        summm = 0j
        for n in range(N):
            summm += x[n] * ( cmath.exp(-1j * (2 *math.pi*k * n) / N ) )      # complex number
        Xf.append(summm)
        magnitude.append(abs(summm))
        phases.append(math.atan2(summm.imag, summm.real))  # get imaginary and real part of complex number to get phase
                                                           #where atan2(b, a) = angle of complex number
        freq = (k *Fs)/N
        freqs.append(freq)

    return Xf, magnitude, phases, freqs


def idft(Xf):    # list of complex coeffs.
    N = len(Xf) 
    x = []
    for n in range(N):
        summm = 0j #complex accum.
        for k in range(N):
            summm += Xf[k] * cmath.exp(1j * (2 * math.pi * k * n) / N)

        summm = summm / N
        x.append(summm.real) #real to discard imaginary no. errors (from division)

    return x

