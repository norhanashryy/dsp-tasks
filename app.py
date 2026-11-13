import streamlit as st
import matplotlib.pyplot as plt
import ast, io, contextlib, os, inspect, tempfile

from task_1 import *
from task_1 import plot_signal, save_plot
from task_2 import generate_signal, plot_continuous, plot_discrete
from task_3 import (bits_to_levels, quantize_signal, plot_quantized,
                    plot_error, write_quantization_output)
from task_5 import *

st.title("DSP Tasks")
tabs = st.tabs(["Task 1", "Task 2", "Task 3", "Task 5"]) 

def show(sig, title, name):
    fig = plot_signal(sig[0], sig[1], title)
    save_plot(fig, name)          # auto saving the plot to output folder
    st.pyplot(fig)
    plt.close(fig)

def load_checkers(source):
    tree = ast.parse(source)
    defs, calls = [], []
    for n in tree.body:
        if isinstance(n, (ast.FunctionDef, ast.Import, ast.ImportFrom)):
            defs.append(n)
        elif (isinstance(n, ast.Expr) and isinstance(n.value, ast.Call)
              and isinstance(n.value.func, ast.Name)):
            calls.append(n.value)        
    ns = {}
    module = ast.Module(body=defs, type_ignores=[])
    exec(compile(module, "test_script", "exec"), ns)
    return ns, calls

def compute(name, args, s1, s2):
    if "Add" in name:      return add_signals([s1, s2])
    if "Sub" in name:      return subtract_signals(s1, s2)
    if "Multiply" in name: return multiply_signal(*s1, args[0])
    if "Shift" in name:    return shift_signal(*s1, -args[0])   
    if "Fold" in name:     return fold_signal(*s1)
    return None

def run_all_tests(ns, calls, s1, s2):
    msgs = []
    for call in calls:
        name = call.func.id
        if name not in ns:
            continue
        try:
            args = [ast.literal_eval(a) for a in call.args[:-2]]
            res = compute(name, args, s1, s2)
        except Exception:
            msgs.append(f"{name}: couldn't read its arguments")
            continue
        if res is None:
            msgs.append(f"{name}: no matching function in my code")
            continue

        # saving plot of result
        tag = name + "_" + "_".join(str(a) for a in args)
        fig = plot_signal(res[0], res[1], tag)
        save_plot(fig, tag)
        plt.close(fig)

        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                ns[name](*args, *res)
        except Exception as e:
            buf.write(f"{name} error: {e}")
        msgs.append(buf.getvalue().strip() or f"{name}: no output")
    return msgs


with tabs[0]:
    c1, c2 = st.columns(2)
    for col, key in ((c1, "sig1"), (c2, "sig2")):
        with col:
            f = st.file_uploader(f"Signal {key[-1]}", type="txt", key=key + "_file")
            if f is not None:
                st.session_state[key] = parse_signal(f.getvalue().decode().splitlines())

    sig1 = st.session_state.get("sig1")
    sig2 = st.session_state.get("sig2")

    d1, d2 = st.columns(2)
    if d1.button("Display signal 1") and sig1:
        show(sig1, "Signal 1", "signal1")
    if d2.button("Display signal 2") and sig2:
        show(sig2, "Signal 2", "signal2")

    st.divider()

    choice = st.selectbox("Operation", ["Add", "Subtract", "Multiply", "Shift", "Fold"])
    target = st.selectbox("Apply to", ["Signal 1", "Signal 2"])
    chosen = sig1 if target == "Signal 1" else sig2

    if choice == "Add":
        extra = st.file_uploader("Extra signals (optional)", type="txt",
                                 accept_multiple_files=True)
    if choice == "Multiply":
        c = st.number_input("Constant", value=2.0)
    if choice == "Shift":
        k = st.number_input("k (positive = delay, negative = advance)", value=0, step=1)

    if st.button("Apply"):
        if choice in ("Add", "Subtract") and not (sig1 and sig2):
            st.warning("Load both signals first.")
        elif choice in ("Multiply", "Shift", "Fold") and not chosen:
            st.warning("Load that signal first.")
        else:
            if choice == "Add":
                sigs = [sig1, sig2] + [parse_signal(e.getvalue().decode().splitlines()) for e in extra]
                res = add_signals(sigs)
            elif choice == "Subtract":
                res = subtract_signals(sig1, sig2)
            elif choice == "Multiply":
                res = multiply_signal(*chosen, c)
            elif choice == "Shift":
                res = shift_signal(*chosen, int(k))
            else:
                res = fold_signal(*chosen)
            show(res, f"{choice} result", f"{choice.lower()}_result")

    st.divider()
    st.subheader("Run test script")
    test_file = st.file_uploader("Test script (.py)", type="py", key="test_file")

    if st.button("Run tests"):
        if not (sig1 and sig2):
            st.warning("Load Signal 1 and Signal 2 first.")
        elif test_file is None:
            st.warning("Select the test script first.")
        else:
            ns, calls = load_checkers(test_file.getvalue().decode())
            msgs = run_all_tests(ns, calls, sig1, sig2)

            os.makedirs("output", exist_ok=True)
            with open("output/test_results.txt", "w") as out:
                out.write("\n".join(msgs))

            for m in msgs:
                (st.success if "passed" in m else st.error)(m)
            if all("passed" in m for m in msgs):
                st.success("All tests completed successfully")
with tabs[1]:

    st.header("Signal Generation")

    # ========================================================
    # SIGNAL GENERATION MENU
    # ========================================================

    generation_type = st.selectbox(
        "Signal Generation",
        [
            "Sine Wave",
            "Cosine Wave"
        ]
    )

    st.divider()

    # ========================================================
    # SIGNAL 1 AND SIGNAL 2
    # ========================================================

    col1, col2 = st.columns(2)

    # ========================================================
    # SIGNAL 1
    # ========================================================

    with col1:

        st.subheader("Signal 1")

        amplitude1 = st.number_input(
            "Amplitude A",
            value=1.0,
            key="task2_amp1"
        )

        frequency1 = st.number_input(
            "Analog Frequency F (Hz)",
            min_value=0.1,
            value=5.0,
            key="task2_freq1"
        )

        phase1 = st.number_input(
            "Phase Shift θ (radians)",
            value=0.0,
            key="task2_phase1"
        )

        sampling1 = st.number_input(
            "Sampling Frequency Fs (Hz)",
            min_value=0.1,
            value=20.0,
            key="task2_sampling1"
        )

        representation1 = st.radio(
            "Representation",
            ["Continuous", "Discrete"],
            key="task2_representation1"
        )

        if st.button(
            "Generate Signal 1",
            key="task2_generate1"
        ):

            if sampling1 < 2 * frequency1:

                st.error(
                    f"Fs must be at least "
                    f"{2 * frequency1} Hz "
                    f"according to the sampling theorem."
                )

            else:

                signal = generate_signal(
                    generation_type,
                    amplitude1,
                    frequency1,
                    phase1,
                    sampling1
                )

                st.session_state["task2_signal1"] = signal

    # ========================================================
    # SIGNAL 2
    # ========================================================

    with col2:

        st.subheader("Signal 2")

        amplitude2 = st.number_input(
            "Amplitude A",
            value=1.0,
            key="task2_amp2"
        )

        frequency2 = st.number_input(
            "Analog Frequency F (Hz)",
            min_value=0.1,
            value=5.0,
            key="task2_freq2"
        )

        phase2 = st.number_input(
            "Phase Shift θ (radians)",
            value=0.0,
            key="task2_phase2"
        )

        sampling2 = st.number_input(
            "Sampling Frequency Fs (Hz)",
            min_value=0.1,
            value=20.0,
            key="task2_sampling2"
        )

        representation2 = st.radio(
            "Representation",
            ["Continuous", "Discrete"],
            key="task2_representation2"
        )

        if st.button(
            "Generate Signal 2",
            key="task2_generate2"
        ):

            if sampling2 < 2 * frequency2:

                st.error(
                    f"Fs must be at least "
                    f"{2 * frequency2} Hz "
                    f"according to the sampling theorem."
                )

            else:

                signal = generate_signal(
                    generation_type,
                    amplitude2,
                    frequency2,
                    phase2,
                    sampling2
                )

                st.session_state["task2_signal2"] = signal

    # ========================================================
    # DISPLAY BOTH SIGNALS
    # ========================================================

    st.divider()

    st.subheader("Generated Signals")

    signal1 = st.session_state.get("task2_signal1")
    signal2 = st.session_state.get("task2_signal2")

    if signal1 is not None:

        indices, values, t = signal1

        if representation1 == "Continuous":

            fig = plot_continuous(
                t,
                values,
                f"{generation_type} - Signal 1"
            )

        else:

            fig = plot_discrete(
                indices,
                values,
                f"{generation_type} - Signal 1"
            )

        st.pyplot(fig)
        plt.close(fig)

    if signal2 is not None:

        indices, values, t = signal2

        if representation2 == "Continuous":

            fig = plot_continuous(
                t,
                values,
                f"{generation_type} - Signal 2"
            )

        else:

            fig = plot_discrete(
                indices,
                values,
                f"{generation_type} - Signal 2"
            )

        st.pyplot(fig)
        plt.close(fig)

with tabs[2]:

    st.header("Signal Quantization")

    # ---------- load the signal ----------
    q_file = st.file_uploader("Input signal (.txt)", type="txt", key="task3_file")
    if q_file is not None:
        st.session_state["task3_signal"] = parse_signal(
            q_file.getvalue().decode().splitlines()
        )
    q_sig = st.session_state.get("task3_signal")

    # ---------- bits or levels ----------
    mode = st.radio("Quantize by", ["Number of bits", "Number of levels"],
                    horizontal=True, key="task3_mode")
    if mode == "Number of bits":
        bits = st.number_input("Number of bits", min_value=1, value=3,
                               step=1, key="task3_bits")
        levels = bits_to_levels(bits)
        st.caption(f"{int(bits)} bits  ->  {levels} levels")
    else:
        levels = int(st.number_input("Number of levels", min_value=2, value=4,
                                     step=1, key="task3_levels"))

    # ---------- quantize ----------
    if st.button("Quantize", key="task3_go"):
        if not q_sig:
            st.warning("Load a signal first.")
        else:
            idx, vals = q_sig
            try:
                intervals, encoded, quantized, errors = quantize_signal(vals, levels)
            except ValueError as e:
                st.error(str(e))
            else:
                st.session_state["task3_result"] = {
                    "indices": idx, "original": vals, "levels": levels,
                    "intervals": intervals, "encoded": encoded,
                    "quantized": quantized, "errors": errors,
                }
                # auto-save the plots
                fig = plot_quantized(idx, vals, quantized, f"Quantized signal ({levels} levels)")
                save_plot(fig, "quantized_signal")
                plt.close(fig)
                fig = plot_error(idx, errors, "Quantization error")
                save_plot(fig, "quantization_error")
                plt.close(fig)
                # auto-save the result files (same layouts as the TA's files)
                write_quantization_output("output/quantization_encoded_quantized.txt",
                                          encoded, quantized)
                write_quantization_output("output/quantization_full.txt",
                                          encoded, quantized, intervals, errors)

    # ---------- show the result ----------
    res = st.session_state.get("task3_result")
    if res is not None:
        st.subheader(f"Result ({res['levels']} levels)")
        st.dataframe({
            "n": res["indices"],
            "original": res["original"],
            "interval index": res["intervals"],
            "encoded": res["encoded"],
            "quantized": res["quantized"],
            "error": res["errors"],
        })
        fig = plot_quantized(res["indices"], res["original"], res["quantized"],
                             f"Quantized signal ({res['levels']} levels)")
        st.pyplot(fig)
        plt.close(fig)
        fig = plot_error(res["indices"], res["errors"], "Quantization error")
        st.pyplot(fig)
        plt.close(fig)

    # ---------- run the test script ----------
    st.divider()
    st.subheader("Run test script")
    qt_script = st.file_uploader("Test script (.py)", type="py", key="task3_script")
    qt_expected = st.file_uploader("Expected output file (.txt)", type="txt",
                                   key="task3_expected")

    qns, checker_names = {}, []
    if qt_script is not None:
        try:
            qns, _ = load_checkers(qt_script.getvalue().decode())
            checker_names = [n for n, f in qns.items()
                             if inspect.isfunction(f) and "Quant" in n]
        except Exception as e:
            st.error(f"Couldn't read the test script: {e}")

    checker = None
    if checker_names:
        checker = st.selectbox("Checker function", checker_names, key="task3_checker")

    if st.button("Run quantization test", key="task3_run"):
        if res is None:
            st.warning("Quantize a signal first (use the same bits/levels as the test).")
        elif qt_script is None or qt_expected is None or checker is None:
            st.warning("Select the test script and the expected output file first.")
        else:
            fn = qns[checker]
            n_params = len(inspect.signature(fn).parameters)
            with tempfile.NamedTemporaryFile("wb", suffix=".txt", delete=False) as tmp:
                tmp.write(qt_expected.getvalue())
            if n_params == 3:        # (file, encoded, quantized)
                args = (tmp.name, res["encoded"], res["quantized"])
            elif n_params == 5:      # (file, intervals, encoded, quantized, error)
                args = (tmp.name, res["intervals"], res["encoded"],
                        res["quantized"], res["errors"])
            else:
                args = None
            if args is None:
                st.error(f"Unknown checker layout: {checker} takes {n_params} arguments.")
            else:
                buf = io.StringIO()
                try:
                    with contextlib.redirect_stdout(buf):
                        fn(*args)
                except Exception as e:
                    buf.write(f"{checker} error: {e}")
                msg = buf.getvalue().strip() or f"{checker}: no output"
                (st.success if "passed" in msg else st.error)(msg)
            os.remove(tmp.name)


with tabs[3]:

    st.header("Task 5 - Moving Average, Derivatives & Convolution")

    # ========================================================
    # 1. MOVING AVERAGE
    # ========================================================

    st.subheader("1. Moving Average")

    ma_file = st.file_uploader(
        "Upload Moving Average Input",
        type="txt",
        key="task5_ma_input"
    )

    window_size = st.selectbox(
        "Window Size",
        [3, 5],
        key="task5_ma_window"
    )

    if st.button("Calculate Moving Average", key="task5_ma_button"):

        if ma_file is None:
            st.warning("Upload MovingAvg_input.txt first.")

        else:
            try:
                signal = parse_signal(
                    ma_file.getvalue().decode().splitlines()
                )

                indices, values = signal

                result = moving_average(values, window_size)

                result_indices = indices[:len(result)]

                show(
                    (result_indices, result),
                    f"Moving Average (Window = {window_size})",
                    f"moving_average_{window_size}"
                )

                st.success(
                    f"Moving average calculated: {len(result)} samples."
                )

            except Exception as e:
                st.error(f"Error: {e}")

    st.divider()

    # ========================================================
    # 2. FIRST AND SECOND DERIVATIVES
    # ========================================================

    st.subheader("2. First and Second Derivatives")

    derivative_file = st.file_uploader(
        "Upload Derivative Input",
        type="txt",
        key="task5_derivative_input"
    )

    if st.button("Calculate Derivatives", key="task5_derivative_button"):

        if derivative_file is None:
            st.warning("Upload Derivative_input.txt first.")

        else:
            try:
                signal = parse_signal(
                    derivative_file.getvalue().decode().splitlines()
                )

                indices, values = signal

                # First derivative
                first = first_derivative(values)
                first_indices = indices[1:]

                st.write("First Derivative")

                show(
                    (first_indices, first),
                    "First Derivative",
                    "first_derivative"
                )

                st.success(
                    f"First derivative: {len(first)} samples."
                )

                # Second derivative
                second = second_derivative(values)
                second_indices = indices[1:-1]

                st.write("Second Derivative")

                show(
                    (second_indices, second),
                    "Second Derivative",
                    "second_derivative"
                )

                st.success(
                    f"Second derivative: {len(second)} samples."
                )

            except Exception as e:
                st.error(f"Error: {e}")

    st.divider()

    # ========================================================
    # 3. CONVOLUTION
    # ========================================================

    st.subheader("3. Convolution")

    col1, col2 = st.columns(2)

    with col1:
        conv_file1 = st.file_uploader(
            "Upload Signal 1",
            type="txt",
            key="task5_conv_signal1"
        )

    with col2:
        conv_file2 = st.file_uploader(
            "Upload Signal 2",
            type="txt",
            key="task5_conv_signal2"
        )

    if st.button("Calculate Convolution", key="task5_conv_button"):

        if conv_file1 is None or conv_file2 is None:
            st.warning("Upload both convolution signals first.")

        else:
            try:
                signal1 = parse_signal(
                    conv_file1.getvalue().decode().splitlines()
                )

                signal2 = parse_signal(
                    conv_file2.getvalue().decode().splitlines()
                )

                indices1, values1 = signal1
                indices2, values2 = signal2

                result = convolve(values1, values2)

                start_index = indices1[0] + indices2[0]

                result_indices = [
                    start_index + i
                    for i in range(len(result))
                ]

                show(
                    (result_indices, result),
                    "Convolution",
                    "convolution"
                )

                st.success(
                    f"Convolution calculated: {len(result)} samples."
                )

            except Exception as e:
                st.error(f"Error: {e}")
