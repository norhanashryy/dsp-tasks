import streamlit as st
import matplotlib.pyplot as plt
from task_1 import *
from task_1 import plot_signal, save_plot
from task_2 import generate_signal, plot_continuous, plot_discrete
import ast, io, contextlib, os
#bagrab haga
st.title("DSP Lab")
tabs = st.tabs(["Task 1", "Task 2"])   # adding future tabs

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


# py -m streamlit run app.py