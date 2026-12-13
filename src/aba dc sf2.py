"""
BEC503 Digital Communication - ABA (Group J, Problem 10)
Delta Modulation & Slope Overload Tracker with Step-by-Step Manual Math
Student: Nischith B V (1SJ24EC096), 5th Sem ECE, SJCIT
"""

import numpy as np
from scipy.signal import butter, filtfilt
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button


# 1. Core Delta Modulator & Distortion Classifier
def run_dm(fm, am, fs, delta):
    n = max(int(round(5 * fs / fm)), 200)
    t = np.arange(n) / fs
    m = am * np.sin(2 * np.pi * fm * t)

    mq = np.zeros(n)
    err_pred = np.zeros(n)
    prev = 0.0

    for i in range(n):
        err_pred[i] = m[i] - prev
        bit = 1.0 if err_pred[i] >= 0 else -1.0
        mq[i] = prev + delta * bit
        prev = mq[i]

    # Slope overload: prediction error magnitude exceeds step size delta
    sod = np.abs(err_pred) > delta

    # Reconstruct via 4th-order Butterworth LPF
    fc = min(1.5 * fm, 0.45 * fs)
    b, a = butter(4, fc / (0.5 * fs))
    m_rec = filtfilt(b, a, mq)

    # Evaluate on steady-state middle half (avoids LPF edge transients)
    s = slice(n // 4, 3 * n // 4)
    err = m[s] - mq[s]
    mse_sod = np.mean((err[sod[s]]) ** 2) if np.any(sod[s]) else 0.0
    mse_gran = np.mean((err[~sod[s]]) ** 2) if np.any(~sod[s]) else 0.0
    mse_total = np.mean(err ** 2)

    sig_pow = np.mean(m[s] ** 2)
    rec_err_pow = max(np.mean((m[s] - m_rec[s]) ** 2), 1e-12)
    snr_db = 10 * np.log10(sig_pow / rec_err_pow)
    delta_crit = (2 * np.pi * fm * am) / fs

    return t, m, mq, m_rec, sod, mse_sod, mse_gran, mse_total, snr_db, delta_crit


# 2. Mathematical & Empirical Optimum Step Size Sweep
def find_optimum_delta(fm, am, fs):
    d_crit = (2 * np.pi * fm * am) / fs
    deltas = np.linspace(0.2 * d_crit, 2.5 * d_crit, 45)
    mses = [run_dm(fm, am, fs, d)[7] for d in deltas]
    d_opt = deltas[int(np.argmin(mses))]
    return d_crit, d_opt, deltas, mses


# 3. Interactive GUI with 3 Panels
def main():
    fm0, am0, fs0 = 5.0, 1.0, 400.0
    d0 = (2 * np.pi * fm0 * am0) / fs0

    fig, (ax_wave, ax_opt, ax_math) = plt.subplots(
        1, 3, figsize=(16, 6.0), gridspec_kw={"width_ratios": [1.3, 1.0, 1.15]}
    )
    fig.canvas.manager.set_window_title("DM & Slope Overload Tracker — BEC503 Problem 10")
    plt.subplots_adjust(bottom=0.27, left=0.05, right=0.97, wspace=0.34)

    def update(_=None):
        fm, am, fs, delta = s_fm.val, s_am.val, s_fs.val, s_delta.val
        t, m, mq, m_rec, sod, mse_sod, mse_gran, mse_tot, snr_db, d_crit = run_dm(fm, am, fs, delta)
        _, d_opt, deltas, mses = find_optimum_delta(fm, am, fs)

        # ------------------ PANEL 1: Waveforms ------------------
        ax_wave.clear()
        win = t <= (2.0 / fm)
        ax_wave.plot(t[win] * 1000, m[win], "k-", lw=1.6, label="Input m(t)")
        ax_wave.step(t[win] * 1000, mq[win], where="post", lw=1.2, label="Staircase mq[n]")
        ax_wave.plot(t[win] * 1000, m_rec[win], "--", lw=1.3, label="LPF Output")
        ax_wave.fill_between(
            t[win] * 1000, -1.5 * am, 1.5 * am, where=sod[win],
            color="red", alpha=0.15, label="Slope Overload"
        )
        ax_wave.set_title(
            f"Tracking at fm={fm:.1f}Hz | delta={delta:.3f}V | SNR={snr_db:.1f}dB",
            fontsize=9.5, fontweight="bold"
        )
        ax_wave.set_xlabel("Time (ms)")
        ax_wave.set_ylabel("Amplitude (V)")
        ax_wave.set_ylim(-1.5 * am, 1.5 * am)
        ax_wave.grid(True, alpha=0.3)
        ax_wave.legend(loc="upper right", fontsize=8)

        # ------------------ PANEL 2: MSE Curve ------------------
        ax_opt.clear()
        ax_opt.plot(deltas, mses, "b-", lw=1.8, label="Total MSE")
        ax_opt.axvline(d_crit, color="k", ls=":", lw=1.5, label=f"d_crit ({d_crit:.3f}V)")
        ax_opt.axvline(d_opt, color="g", ls="--", lw=1.5, label=f"d_opt ({d_opt:.3f}V)")
        ax_opt.plot(delta, mse_tot, "ro", ms=6, label="Current delta")
        ax_opt.set_title("Total MSE vs. Step Size (delta)", fontsize=9.5, fontweight="bold")
        ax_opt.set_xlabel("Step Size delta (V)")
        ax_opt.set_ylabel("Mean Squared Error")
        ax_opt.grid(True, alpha=0.3)
        ax_opt.legend(loc="upper right", fontsize=8)

        # -------------- PANEL 3: Worked-Out Formulae --------------
        ax_math.clear()
        ax_math.axis("off")

        max_sig_slope = 2 * np.pi * fm * am
        max_dm_slope = delta * fs
        ts_ms = (1.0 / fs) * 1000.0
        in_band_gran = (delta ** 2 * fm) / (3.0 * fs)

        is_sod = max_dm_slope < max_sig_slope
        status_color = "#b30000" if is_sod else "#006622"
        status_text = "SLOPE OVERLOAD ACTIVE" if is_sod else "NO SLOPE OVERLOAD"

        math_text = (
            "MANUAL PROBLEM CALCULATIONS\n"
            "════════════════════════════════════\n"
            "Given Live Inputs:\n"
            f"  • m(t) = {am:.2f}·sin(2π·{fm:.1f}·t) V\n"
            f"  • Am = {am:.2f} V,  fm = {fm:.1f} Hz\n"
            f"  • fs = {fs:.0f} Hz  ==>  Ts = 1/fs = {ts_ms:.2f} ms\n"
            f"  • Current step size (δ) = {delta:.3f} V\n\n"
            "1. Maximum Signal Slope (zero-crossings):\n"
            "     |dm/dt|_max = 2π · fm · Am\n"
            f"                 = 2π · ({fm:.1f}) · ({am:.2f})\n"
            f"                 = {max_sig_slope:6.2f} V/s\n\n"
            "2. Maximum DM Staircase Slope:\n"
            "     (Slope)_max = δ · fs\n"
            f"                 = {delta:.3f} · {fs:.0f}\n"
            f"                 = {max_dm_slope:6.2f} V/s\n\n"
            "3. Slope Overload Condition:\n"
            "     Required: δ · fs  >=  2π · fm · Am\n"
            f"     Check:    {max_dm_slope:6.2f}  >=  {max_sig_slope:6.2f}  V/s\n"
            f"     Critical: δ_crit = (2π·fm·Am) / fs\n"
            f"                      = {d_crit:.4f} V\n\n"
            "4. Granular Noise Power (In-band B = fm):\n"
            "     N_gran = (δ² · fm) / (3 · fs)\n"
            f"            = ({delta:.3f}² · {fm:.1f}) / (3 · {fs:.0f})\n"
            f"            = {in_band_gran:.6f} W\n\n"
            f"  Analytical δ_crit = {d_crit:.3f} V\n"
            f"  Empirical  δ_opt  = {d_opt:.3f} V"
        )

        ax_math.text(
            0.02, 0.98, math_text,
            transform=ax_math.transAxes,
            fontsize=8.4,
            family="monospace",
            verticalalignment="top",
            bbox=dict(boxstyle="round,pad=0.6", facecolor="#f8f9fa", edgecolor="#ced4da", lw=1.2)
        )
        ax_math.text(
            0.05, 0.05, f"● {status_text}",
            transform=ax_math.transAxes,
            fontsize=9.2,
            fontweight="bold",
            color=status_color
        )

        fig.canvas.draw_idle()

    # Sliders (spaced so Am readout never crowds fs label)
    s_fm = Slider(plt.axes([0.11, 0.15, 0.45, 0.03]), "fm (Hz)", 1.0, 20.0, valinit=fm0, valstep=0.5)
    s_delta = Slider(plt.axes([0.11, 0.10, 0.45, 0.03]), "delta (V)", 0.01, 0.50, valinit=d0, valstep=0.005)
    s_am = Slider(plt.axes([0.11, 0.05, 0.17, 0.03]), "Am (V)", 0.2, 2.0, valinit=am0, valstep=0.1)
    s_fs = Slider(plt.axes([0.39, 0.05, 0.17, 0.03]), "fs (Hz)", 200.0, 1000.0, valinit=fs0, valstep=50.0)

    for s in (s_fm, s_delta, s_am, s_fs):
        s.on_changed(update)

    btn = Button(plt.axes([0.65, 0.09, 0.25, 0.06]), "Snap to Analytical d_crit")
    btn.on_clicked(lambda _: s_delta.set_val(
        np.clip((2 * np.pi * s_fm.val * s_am.val) / s_fs.val, s_delta.valmin, s_delta.valmax)
    ))

    update()
    plt.show()


if __name__ == "__main__":
    main()