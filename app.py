import streamlit as st
import math
import numpy as np
import matplotlib.pyplot as plt

st.set_page_config(page_title="Advanced Wearable Antenna Designer", layout="centered")

st.title("🛰️ Advanced Wearable & Reconfigurable Antenna Designer")
st.caption("No datasets • No ML • Pure antenna theory")


# -----------------------------
# SECTION 1 – BASIC INPUTS
# -----------------------------
st.header("1️⃣ Antenna Substrate & Target Specs")

eps_r = st.number_input("Relative Permittivity εr", 1.0, 20.0, 4.4, 0.1)
h = st.number_input("Substrate Thickness (mm)", 0.1, 10.0, 1.6, 0.1) / 1000
freq_ghz = st.number_input("Target Resonant Frequency (GHz)", 0.5, 20.0, 2.45, 0.05)
freq = freq_ghz * 1e9

c = 3e8


# -----------------------------
# PATCH ANTENNA DIMENSIONS
# -----------------------------
st.header("2️⃣ Microstrip Patch Dimensions")

W = c / (2 * freq) * math.sqrt(2 / (eps_r + 1))
eps_eff = ((eps_r + 1) / 2) + ((eps_r - 1) / 2) * (1 / math.sqrt(1 + 12 * (h / W)))
delta_L = h * 0.412 * ((eps_eff + 0.3) * (W / h + 0.264)) / ((eps_eff - 0.258) * (W / h + 0.8))
L = c / (2 * freq * math.sqrt(eps_eff)) - 2 * delta_L

st.success(f"Patch Width W ≈ {W*1000:.2f} mm")
st.success(f"Patch Length L ≈ {L*1000:.2f} mm")


# -----------------------------
# BANDWIDTH & Q FACTOR
# -----------------------------
st.header("3️⃣ Bandwidth & Quality Factor")

bw = (c / (2 * math.pi * freq)) * math.sqrt((eps_r - 1) / eps_r)
Q = 1 / bw if bw != 0 else 0

st.info(f"Estimated Fractional Bandwidth ≈ {bw*100:.3f}%")
st.info(f"Approximate Quality Factor Q ≈ {Q:.2f}")


# -----------------------------
# VSWR & RETURN LOSS
# -----------------------------
st.header("4️⃣ VSWR and Return Loss")

gamma = st.slider("Reflection Coefficient |Γ|", 0.0, 1.0, 0.2, 0.01)

if gamma != 1:
    VSWR = (1 + gamma) / (1 - gamma)
else:
    VSWR = float("inf")

RL = -20 * math.log10(gamma + 1e-9)

st.write(f"VSWR ≈ **{VSWR:.2f}**")
st.write(f"Return Loss ≈ **{RL:.2f} dB**")


# -----------------------------
# BODY INTERACTION & DETUNING
# -----------------------------
st.header("5️⃣ Body Interaction (On-Body Operation)")

distance = st.slider("Antenna–skin distance (mm)", 0.5, 20.0, 3.0, 0.5) / 1000
tissue_eps = st.slider("Effective body permittivity", 10.0, 70.0, 38.0, 1.0)

detune = (tissue_eps / eps_r) * (h / (distance + h))
eff_loss = min(detune * 35, 45)

st.warning(f"Frequency detuning ≈ {detune*100:.2f}% downward")
st.error(f"Efficiency loss ≈ {eff_loss:.1f}%")


# -----------------------------
# BENDING EFFECT (WEARABLE CURVATURE)
# -----------------------------
st.header("6️⃣ Wearable Bending Effect")

radius = st.slider("Bending Radius of Body Curvature (cm)", 2.0, 20.0, 5.0, 0.5) / 100

bend_detune = (W / radius) * 100

st.write(f"Additional detuning due to bending ≈ **{bend_detune:.2f}%**")


# -----------------------------
# RECONFIGURABILITY SWITCHING
# -----------------------------
st.header("7️⃣ Reconfigurable Mode Switching")

switch = st.toggle("Enable Reconfiguration (PIN/MEMS/Varactor Emulation)")

if switch:
    tune_percent = st.slider("Tuning Range (%)", 1.0, 40.0, 15.0, 1.0)
    tuned_freq = freq_ghz * (1 + tune_percent/100)
    st.success(f"Tuned Frequency ≈ {tuned_freq:.3f} GHz")
else:
    st.info("Reconfiguration disabled")


# -----------------------------
# SIMPLE RADIATION PATTERN PLOT
# -----------------------------
st.header("8️⃣ Radiation Pattern (Conceptual)")

theta = np.linspace(0, 2*np.pi, 360)
pattern = abs(np.cos(np.cos(theta)))  # qualitative main-lobe cardioid-like

fig = plt.figure()
ax = fig.add_subplot(111, projection='polar')
ax.plot(theta, pattern)
ax.set_title("Normalized Radiation Pattern (Qualitative)", va='bottom')
st.pyplot(fig)


# -----------------------------
# SAR qualitative indicator
# -----------------------------
st.header("9️⃣ SAR Qualitative Estimate Indicator")

power = st.slider("Transmit Power (mW)", 1, 200, 50, 1)

sar_index = (power/100) * (tissue_eps/40)

if sar_index < 1:
    st.success("SAR within safe indicative range")
elif sar_index < 2:
    st.warning("SAR approaching concern range")
else:
    st.error("High indicative SAR – redesign recommended")


# -----------------------------
# EXPORTABLE SUMMARY
# -----------------------------
st.header("📄 Design Summary")

st.write(f"""
**Resonant Frequency:** {freq_ghz:.3f} GHz  
**Patch Size:** {W*1000:.2f} × {L*1000:.2f} mm  
**Bandwidth:** {bw*100:.3f}%  
**VSWR:** {VSWR:.2f}  
**Return Loss:** {RL:.2f} dB  
**Body detuning:** {detune*100:.2f}%  
**Bending detuning:** {bend_detune:.2f}%  
""")

st.success("🎉 Use this during viva — adjust sliders live and explain the physics!")
