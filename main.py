import streamlit as st
import pandas as pd

# Konfiguration der Seite
st.set_page_config(page_title="DCF Modell", layout="centered")

st.title("Dynamisches DCF-Modell")
st.markdown("Passe die Regler an, um die Unternehmensbewertung in Echtzeit zu berechnen.")

# --- EINGABEN (Schieberegler & Textfelder) ---
st.subheader("1. Annahmen treffen")
col1, col2 = st.columns(2)

with col1:
    current_fcf = st.number_input("Aktueller Free Cash Flow (Mio. $)", value=1000, step=100)
    growth_rate = st.slider("Wachstumsrate (Jahre 1-5) in %", min_value=1, max_value=50, value=15) / 100

with col2:
    discount_rate = st.slider("Diskontierungssatz (WACC) in %", min_value=5, max_value=20, value=10) / 100
    terminal_rate = st.slider("Ewige Wachstumsrate (Terminal) in %", min_value=1, max_value=6, value=3) / 100

# --- BERECHNUNG (DCF Logik) ---
years = 5
cash_flows = []
discounted_cfs = []

# Cash Flows für Jahr 1 bis 5 berechnen
for i in range(1, years + 1):
    cf = current_fcf * ((1 + growth_rate) ** i)
    dcf = cf / ((1 + discount_rate) ** i)
    cash_flows.append(cf)
    discounted_cfs.append(dcf)

# Terminal Value (Endwert) berechnen
if discount_rate > terminal_rate:
    terminal_value = (cash_flows[-1] * (1 + terminal_rate)) / (discount_rate - terminal_rate)
    discounted_tv = terminal_value / ((1 + discount_rate) ** years)
else:
    terminal_value = 0
    discounted_tv = 0
    st.error("Der Diskontierungssatz muss höher sein als die ewige Wachstumsrate!")

# Gesamtwert berechnen
total_present_value = sum(discounted_cfs) + discounted_tv

# --- AUSGABE (Ergebnisse & Chart) ---
st.divider()
st.subheader("2. Ergebnis")

# Großes Ergebnis anzeigen
st.metric(label="Fairer Unternehmenswert (Present Value)", value=f"${total_present_value:,.2f} Mio.")

# Daten für das Diagramm aufbereiten
chart_data = pd.DataFrame({
    "Jahr": [f"Jahr {i}" for i in range(1, years + 1)] + ["Terminal Value"],
    "Abgezinster Cash Flow": discounted_cfs + [discounted_tv]
})

# Balkendiagramm zeichnen
st.bar_chart(chart_data.set_index("Jahr"))
