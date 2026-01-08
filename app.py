import streamlit as st
import pandas as pd
import os
from datetime import datetime
from fpdf import FPDF

# --- KONFIGURATION & DATEN ---
st.set_page_config(page_title="Fastabend Abrechnung", layout="wide")

# Speicherpfad für die Tabellen
DATA_FOLDER = "fastabend_daten"
if not os.path.exists(DATA_FOLDER):
    os.makedirs(DATA_FOLDER)

# 1. HAUSHALTE
HAUSHALTE = [
    "1. Grützner, Cilly", "2. Bröker, Uli", "3. Tatje, Hans-Jürgen", "4. Krause-Hettlage", 
    "5. Banken, Sandra", "6. Brügge, Manfred", "7. Ostendorf, Hildegard", "8. Dirksmeyer, Klementine", 
    "9. Dirksmeyer, Franz-Josef", "10. Köllmann, Reinhard", "11. Rietmann, Edgar", "12. Kamp, Jörg", 
    "13. Farwig, Manfred", "14. Beckemeyer, Ewald", "15. Beckemeyer, Ingo", "16. Kellinghaus, Daniel", 
    "17. Tenambergen, Franz", "18. Remke, Timo", "19. Mentrup, Maria", "20. Lampe, Norbert", 
    "21. Lampe, Marga", "22. Artmeier, Matthias", "23. Niehoff, Dennis", "24. Bell & Frehe", 
    "25. Beckmann, Robert", "26. Niehaus, Christian", "27. Kuhlmann, Hermann", "28. Schemmann, Helga", 
    "29. Saatkamp, Hannes", "30. Saatkamp, Matthias", "31. Rescher, Laurita", "32. Meyer, Frank", 
    "33. Zeiser, Franz", "34. Lingemann, Heiner", "35. Husmann, Johannes", "36. Bosse, Thomas", 
    "37. Ahaus, Maria", "38. Brinkmann, Frank", "39. Hemmer, Margret", "40. Wessel, Mechtild", 
    "41. Bosse, Norbert", "42. Claus, Cornel", "43. Ruthenschröer, Helmut", "44. Schmerge, Günther", 
    "45. Weigel & Lorenzen", "46. Teeken, Marcus", "47. Vonstein, Winfried", "48. Teeken, Peter", 
    "49. Hemmer, Andreas", "50. Kamp, Reinhard", "51. Herkenhoff, Rainer", "52. Meyer, Kristian", 
    "53. Gerling & Visse", "54. Hindersmann, Rainer", "55. Kleinschmidt, Helga", "56. Focke, Hubert", 
    "57. Lampe, Monika", "58. Voß, Birgit", "59. Weber & Kampourakis", "60. Lasthaus & Nillies", 
    "61. Wiemers, Heinrich", "62. Schulze Lohoff, Christian", "63. Kellinghaus, Oliver", 
    "64. Teeken, Oliver", "65. Schneider, Uwe", "66. Twehues, Josef", "67. Twehues & Puls", 
    "68. Specking, Anne", "69. Specking, Ralf", "70. Nienhoff, Otto", "71. Niggemann, Johannes", 
    "72. Wessel, Manfred", "73. Ende, Benedikt", "74. Kurzen, Steffi", "75. Platzhalter 1", "76. Platzhalter 2"
]

# 2. STRAFEN & PREISE
STRAFEN_DICT = {
    "1. Umlage Haushalt": 10.00,
    "2. Umlage Alleinstehend": 5.00,
    "3. Neu eintretenden Haushaltsvorstände": 2.50,
    "4. Geburt eines Kindes": 1.50,
    "5. Geburt eines Enkelkindes": 2.00,
    "6. Silberne oder Goldene Hochzeit": 2.50,
    "7. Verlobung in einem Haushalt": 1.00,
    "8. Hochzeit in einem Haushalt": 2.50,
    "9. Jubiläum": 1.50,
    "10. Runder Geburtstag (50., 60. etc.)": 1.50,
    "11. Abgeschlossene Berufsausbildung/Beförderung": 2.50,
    "12. Geschäftseröffnung": 5.00,
    "13. Eintritt in den Ruhestand": 2.50,
    "14. Neues Gebäude / Bauliche Veränderungen": 0.00,
    "15. Nichtweitergabe Bauernsprache (10 Min)": 0.50,
    "16. Nichtanzeige eines Sterbefalles": 0.50,
    "17. Nichtanzeige Geburtstag/Jubiläum/Hochzeit": 1.50,
    "18. Nichtweitergabe dieser Anzeige": 1.50,
    "19. Nichterfüllung der Trägerpflicht": 5.00,
    "20. Nichtteilnahme Fastabendversammlung": 2.50,
    "21. Zuspätkommen Fastabendversammlung": 0.50,
    "22. Entfernen vor dem Schluss": 0.50,
    "23. Hier-Rufen für einen Anderen": 1.00,
    "24. Nichtfügen in die Tagesordnung": 0.50,
    "25. Unanständiges Betragen / Schlägerei": 2.50,
    "26. Nichtmitglieder Teilnahme": 2.50,
    "27. Nichterfüllen Bringepflicht": 0.00,
    "28. Neuanschaffungen (Auto, Ebike etc)": 2.50,
    "29. Spenden": 0.00
}
STRAFEN_LISTE = list(STRAFEN_DICT.keys())

# --- HELPER FUNKTIONEN ---

def load_data(filename):
    filepath = os.path.join(DATA_FOLDER, f"{filename}.csv")
    if os.path.exists(filepath):
        return pd.read_csv(filepath)
    else:
        return pd.DataFrame(columns=["Haushalt", "Grund", "Betrag", "Zeitstempel"])

def save_data(df, filename):
    filepath = os.path.join(DATA_FOLDER, f"{filename}.csv")
    df.to_csv(filepath, index=False)

def generate_pdf(df, filename):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    
    # Titel
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(200, 10, txt=f"Abrechnung: {filename}", ln=True, align='C')
    pdf.set_font("Arial", size=10)
    pdf.cell(200, 10, txt=f"Erstellt am: {datetime.now().strftime('%d.%m.%Y')}", ln=True, align='C')
    pdf.ln(10)

    # Tabellenkopf
    pdf.set_font("Arial", 'B', 10)
    col_width = [60, 90, 30]
    pdf.cell(col_width[0], 10, "Name", 1)
    pdf.cell(col_width[1], 10, "Grund", 1)
    pdf.cell(col_width[2], 10, "Betrag", 1)
    pdf.ln()

    # Inhalt
    pdf.set_font("Arial", size=10)
    gesamtsumme = 0
    for index, row in df.iterrows():
        name = (str(row['Haushalt'])[:30] + '..') if len(str(row['Haushalt'])) > 30 else str(row['Haushalt'])
        grund = (str(row['Grund'])[:50] + '..') if len(str(row['Grund'])) > 50 else str(row['Grund'])
        betrag = f"{float(row['Betrag']):.2f} EUR"
        
        pdf.cell(col_width[0], 10, name, 1)
        pdf.cell(col_width[1], 10, grund, 1)
        pdf.cell(col_width[2], 10, betrag, 1)
        pdf.ln()
        gesamtsumme += float(row['Betrag'])

    # Summe
    pdf.ln(5)
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(150, 10, "GESAMTSUMME:", 0, 0, 'R')
    pdf.cell(40, 10, f"{gesamtsumme:.2f} EUR", 0, 1, 'R')

    return pdf.output(dest='S').encode('latin-1')

# --- MAIN APP UI ---

st.title("🍻 Fastabend Abrechnung App")

# --- SIDEBAR: Listenverwaltung ---
st.sidebar.header("Listen-Verwaltung")
files = [f.replace(".csv", "") for f in os.listdir(DATA_FOLDER) if f.endswith(".csv")]
if not files:
    files = ["Neue_Liste"]

selected_list = st.sidebar.selectbox("Tabelle wählen:", files)
new_list_name = st.sidebar.text_input("ODER neue Liste erstellen (Name):")

if st.sidebar.button("Neue Liste anlegen"):
    if new_list_name:
        empty_df = pd.DataFrame(columns=["Haushalt", "Grund", "Betrag", "Zeitstempel"])
        save_data(empty_df, new_list_name)
        st.sidebar.success(f"Liste '{new_list_name}' erstellt! Bitte oben auswählen.")
        st.rerun()

current_list = new_list_name if new_list_name else selected_list
df = load_data(current_list)

st.sidebar.markdown("---")
if st.sidebar.button("⚠️ Diese gesamte Liste löschen"):
    os.remove(os.path.join(DATA_FOLDER, f"{current_list}.csv"))
    st.sidebar.warning("Liste gelöscht.")
    st.rerun()

# --- HAUPTBEREICH: Eingabe ---
st.subheader(f"Bearbeite: {current_list}")

col1, col2 = st.columns(2)
with col1:
    haushalt = st.selectbox("1. Haushalt wählen", HAUSHALTE)
with col2:
    def update_price():
        st.session_state.preis_input = STRAFEN_DICT[st.session_state.grund_select]
    grund = st.selectbox("2. Strafe / Grund wählen", STRAFEN_LISTE, key="grund_select", on_change=update_price)

if "preis_input" not in st.session_state:
    st.session_state.preis_input = 10.00 

betrag = st.number_input("Betrag (€)", min_value=0.00, step=0.50, format="%.2f", key="preis_input")

if st.button("Hinzufügen", type="primary"):
    new_entry = {
        "Haushalt": haushalt,
        "Grund": grund,
        "Betrag": betrag,
        "Zeitstempel": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    df = pd.concat([df, pd.DataFrame([new_entry])], ignore_index=True)
    save_data(df, current_list)
    st.success("Eintrag hinzugefügt!")
    st.rerun()

# --- TABELLE & LÖSCHFUNKTION ---
st.markdown("---")
st.subheader("Aktuelle Einträge")

if df.empty:
    st.info("Noch keine Einträge vorhanden.")
else:
    # Wir erstellen eine schöne Kopfzeile
    h1, h2, h3, h4 = st.columns([3, 4, 2, 1])
    h1.markdown("**Name**")
    h2.markdown("**Grund**")
    h3.markdown("**Betrag**")
    h4.markdown("**Aktion**")
    
    # Wir iterieren durch die Tabelle und erstellen für JEDE Zeile einen Löschen-Button
    for index, row in df.iterrows():
        c1, c2, c3, c4 = st.columns([3, 4, 2, 1])
        
        with c1: st.write(row['Haushalt'])
        with c2: st.write(row['Grund'])
        with c3: st.write(f"{float(row['Betrag']):.2f} €")
        with c4:
            # Der Button bekommt einen eindeutigen Key durch den Index
            if st.button("🗑️", key=f"del_{index}", help="Eintrag löschen"):
                # Zeile löschen
                df = df.drop(index)
                # Speichern
                save_data(df, current_list)
                # Seite neu laden
                st.rerun()
    
    # Gesamtsumme anzeigen
    st.markdown("---")
    total_sum = df["Betrag"].sum()
    st.metric(label="GESAMTSUMME", value=f"{total_sum:.2f} €")

# --- PDF EXPORT ---
if not df.empty:
    st.markdown("---")
    pdf_bytes = generate_pdf(df, current_list)
    st.download_button(
        label="📄 Tabelle als PDF herunterladen",
        data=pdf_bytes,
        file_name=f"Abrechnung_{current_list}.pdf",
        mime="application/pdf"
    )