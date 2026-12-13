# Delta Modulation (DM) & Adaptive Delta Modulation (ADM)

An interactive Python simulation for **Delta Modulation (DM)** and **Adaptive Delta Modulation (ADM)** featuring real-time Matplotlib sliders, distortion classification, and a `Snap to Analytical d_crit` button to explore the boundary between slope overload distortion and granular noise.

## Key Features
- **Interactive Sliders:** Dynamically adjust message frequency ($f_m$), amplitude ($A_m$), sampling frequency ($f_s$), and step size ($\Delta$) in real time.
- **Distortion Classification:** Visually and analytically separates **slope overload distortion** from **granular noise**.
- **Snap to Analytical $\Delta_{\text{crit}}$:** Automatically sets the critical step size threshold to avoid slope overload for the current signal parameters.
- **Reconstruction Filtering:** Uses a Butterworth low-pass filter (`scipy.signal.butter` / `filtfilt`) to reconstruct and compare the demodulated output.
## Output Dashboard

### 1. Critical Step Size ($\delta \approx \delta_{\text{crit}}$)
![DM Critical Step Size](plots/dm_dashboard.png)

*Live simulation showing $f_m = 5.0\text{ Hz}$, $A_m = 1.0\text{ V}$, $f_s = 400\text{ Hz}$, and $\delta = 0.080\text{ V}$ (just above $\delta_{\text{crit}} = 0.0785\text{ V}$, achieving **26.3 dB SNR** with no slope overload).*

### 2. Slope Overload Distortion ($\delta < \delta_{\text{crit}}$)
![DM Slope Overload](plots/dm_slope_overload.png)

*Small step size cannot keep up with the maximum signal slope at zero-crossings, triggering slope overload distortion.*

### 3. Granular Noise ($\delta > \delta_{\text{crit}}$)
![DM Granular Noise](plots/dm_granular_noise.png)

*Oversized step size tracks slopes easily but introduces noticeable staircase oscillation in flatter regions.*

## Quick Concept Recap (DM vs. ADM)
| Feature | Delta Modulation (DM) | Adaptive Delta Modulation (ADM) |
|---|---|---|
| Step Size ($\Delta$) | Fixed constant | Variable (adapts per sample) |
| Slope Overload | Occurs when input slope exceeds $\Delta / T_s$ | Minimized via step expansion |
| Granular Noise | Occurs in flat regions if $\Delta$ is too large | Reduced via step contraction |

## Project Structure
- `src/aba dc sf2.py` — Interactive DM/ADM simulation and Matplotlib UI
- `plots/` — Saved waveform and comparison plots
- `slides/` — Presentation deck
- `requirements.txt` — Python dependencies (`numpy`, `scipy`, `matplotlib`)

## Quickstart
```bash
git clone https://github.com/nischith-bv/delta-modulation-adm.git
cd delta-modulation-adm
pip install -r requirements.txt
python "src/aba dc sf2.py"
cd delta-modulation-adm
pip install -r requirements.txt
python "src/aba dc sf2.py"
