# Digital Signal Processing Lab Tasks

A Python project with a Streamlit GUI for basic discrete-time signal operations. 
Built for a DSP course, with a tab per lab task so new tasks can be added easily.

## Task 1 features
- Read a signal from a `.txt` file (first 2 lines skipped, line 3 = N, then `index value` per line)
- Display signals as stem plots (matplotlib)
- Add any number of signals
- Subtract signals
- Multiply a signal by a constant
- Delay / advance a signal by k steps
- Fold (reverse) a signal, x(-n)
- Plots are saved automatically to `output/`
- Upload a test script and run it against the results (pass/fail shown in the app)

## Project structure
```
task_1.py   # signal logic (no GUI)
app.py      # Streamlit GUI, one tab per task
output/     # saved plots
```

## Run it
```
pip install streamlit matplotlib
streamlit run app.py
```
(On Windows: `py -m pip install streamlit matplotlib` and `py -m streamlit run app.py`.)

Then upload Signal 1 and Signal 2, pick an operation, and click Apply.
