# Digital Signal Processing Lab Tasks

A Python project for a Digital Signal Processing (DSP) course, featuring a Streamlit web interface for performing and visualizing discrete-time signal operations.

The application is organized into separate tabs for each implemented lab task.

## Implemented Tasks

### Task 1 – Basic Signal Operations

- Read input signals from `.txt` files.
- Display signals using discrete-time stem plots.
- Add multiple signals.
- Subtract two signals.
- Multiply a signal by a constant.
- Delay or advance a signal by a specified number of steps.
- Fold a signal, \(x[-n]\).
- Upload and run test scripts to check operation results.

### Task 2 – Signal Generation

- Generate sine and cosine signals.
- Configure amplitude, frequency, phase, and sampling frequency.
- Generate continuous and discrete representations of signals.
- Check the sampling frequency against the Nyquist criterion.

### Task 3 – Signal Quantization

- Quantize an input signal using either:
  - Number of bits.
  - Number of quantization levels.
- Calculate quantization intervals and representative values.
- Generate binary encoding for quantized samples.
- Calculate quantization errors.
- Visualize the original and quantized signals, along with the quantization error.
- Run test scripts against expected output files.

### Task 5 – Signal Processing Operations

- **Moving Average:** Apply a moving-average filter using a configurable window size.
- **Sharpening:** Calculate the first and second derivatives of a signal.
- **Convolution:** Compute the convolution of two input signals.
- Compare results against expected output files and optionally run checker scripts.

### Task 6 – Fourier Transform

- Apply the Discrete Fourier Transform (DFT) to an input signal.
- Calculate the magnitude and phase of the Fourier coefficients.
- Calculate the frequency corresponding to each frequency bin using the sampling frequency.
- Visualize frequency versus magnitude and frequency versus phase.
- Compare DFT results against expected output files.
- Reconstruct the original signal using the Inverse Discrete Fourier Transform (IDFT).
- Perform IDFT reconstruction from an amplitude/phase file.

## Project Structure

```text
dsp-tasks/
│
├── app.py
├── app_backup.py
│
├── task_1.py
├── task_2.py
├── task_3.py
├── task_5.py
├── task_6.py
│
├── DSP_Task_TEST_functions.py
│
├── fourier_testcases/
│   ├── DFT/
│   ├── IDFT/
│   └── signalcompare.py
│
├── task3_testing/
│   ├── Test 1/
│   └── Test 2/
│
├── task5/
│   ├── input signals/
│   └── testcases/
│
├── Signal1.txt
├── Signal2.txt
└── ...
```

## Technologies Used

- Python
- Streamlit – Web interface
- NumPy – Numerical operations
- Matplotlib – Signal visualization
- python-docx – Reading Word documents used in Fourier test cases

## Installation

Install the required packages:

```bash
pip install streamlit numpy matplotlib python-docx
```

On Windows, you can also use:

```bash
py -m pip install streamlit numpy matplotlib python-docx
```

## Running the Application

From the project directory, run:

```bash
streamlit run app.py
```

On Windows:

```bash
py -m streamlit run app.py
```

Open the local URL displayed in the terminal to access the application.

## Usage

1. Launch the Streamlit application.
2. Select the task you want to work with using the tabs.
3. Upload the required input signals or enter the required parameters.
4. Run the selected operation.
5. View the calculated results and plots.
6. Where supported, upload expected output files or test scripts to check the results.

Generated plots and output files are saved in the `output/` directory.
