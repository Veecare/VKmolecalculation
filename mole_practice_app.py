# File: mole_calculations.py

import streamlit as st
import pandas as pd
import os
import random
import re
import math

st.set_page_config(page_title="Mole Calculations", layout="wide")

# -----------------------------
# Initialize session state
# -----------------------------
if 'current_index' not in st.session_state:
    st.session_state.current_index = 0
if 'correct_count' not in st.session_state:
    st.session_state.correct_count = 0
if 'total_attempts' not in st.session_state:
    st.session_state.total_attempts = 0
if 'last_answer' not in st.session_state:
    st.session_state.last_answer = ""
if 'filtered_questions_initialized' not in st.session_state:
    st.session_state.filtered_questions_initialized = False

# -----------------------------
# Progress CSV
# -----------------------------
progress_file = "student_progress.csv"
if os.path.exists(progress_file):
    df_progress = pd.read_csv(progress_file)
else:
    df_progress = pd.DataFrame(columns=["Question", "Topic", "Difficulty", "Student Response", "Correct Answer"])
    df_progress.to_csv(progress_file, index=False)

# -----------------------------
# Question bank - 5 per subtopic
# -----------------------------
question_bank = [
    # Structure 1.4.1 — The mole
    {"topic":"The mole","difficulty":"Easy","question":"How many particles are in 1 mol of H2O?","answer":"6.02e23"},
    {"topic":"The mole","difficulty":"Easy","question":"Convert 0.5 mol of O2 to number of molecules.","answer":"3.01e23"},
    {"topic":"The mole","difficulty":"Medium","question":"Number of atoms in 2.5 mol of CO2?","answer":"1.505e24"},
    {"topic":"The mole","difficulty":"Medium","question":"Convert 0.75 mol of Na+ ions to number of ions.","answer":"4.515e23"},
    {"topic":"The mole","difficulty":"Hard","question":"Number of electrons in 0.002 mol of electrons?","answer":"1.204e21"},

    # Structure 1.4.2 — Relative mass
    {"topic":"Relative mass","difficulty":"Easy","question":"Calculate Mr of H2O.","answer":"18"},
    {"topic":"Relative mass","difficulty":"Easy","question":"Calculate Mr of CO2.","answer":"44"},
    {"topic":"Relative mass","difficulty":"Medium","question":"Calculate Mr of Na2SO4.","answer":"142"},
    {"topic":"Relative mass","difficulty":"Medium","question":"Calculate Mr of C6H12O6.","answer":"180"},
    {"topic":"Relative mass","difficulty":"Hard","question":"Calculate Mr of Al2(SO4)3.","answer":"342"},

    # Structure 3.1 — Periodic trend
    {"topic":"Periodic trend","difficulty":"Easy","question":"As atoms descend a group, which property generally increases?","answer":"atomic mass"},
    {"topic":"Periodic trend","difficulty":"Medium","question":"Explain why melting point changes down a group.","answer":"varies"},
    {"topic":"Periodic trend","difficulty":"Medium","question":"Which property might be related to mass increase?","answer":"density"},
    {"topic":"Periodic trend","difficulty":"Hard","question":"Relate atomic mass to chemical reactivity down a group.","answer":"reactivity"},
    {"topic":"Periodic trend","difficulty":"Hard","question":"How does atomic radius change down a group?","answer":"increases"},

    # Structure 1.4.3 — Molar mass
    {"topic":"Molar mass","difficulty":"Easy","question":"Calculate mass of 2 mol of H2O (g).","answer":"36"},
    {"topic":"Molar mass","difficulty":"Easy","question":"Convert 0.5 mol of CO2 to grams.","answer":"22"},
    {"topic":"Molar mass","difficulty":"Medium","question":"Find m of 0.25 mol of NaCl (g).","answer":"14.6"},
    {"topic":"Molar mass","difficulty":"Medium","question":"Mass of 0.1 mol of CaCO3?","answer":"10"},
    {"topic":"Molar mass","difficulty":"Hard","question":"Mass of 3.2 mol of Al2(SO4)3?","answer":"1094.4"},

    # Structure 2.1 — Reactivity (molar mass & stoichiometry)
    {"topic":"Reactivity","difficulty":"Easy","question":"Mass of 2 mol H2O produced from reaction of H2 + 1/2 O2?","answer":"36"},
    {"topic":"Reactivity","difficulty":"Medium","question":"How can molar masses determine product masses?","answer":"stoichiometry"},
    {"topic":"Reactivity","difficulty":"Medium","question":"Mass of 0.5 mol CO2 from reaction C + O2?","answer":"22"},
    {"topic":"Reactivity","difficulty":"Hard","question":"Find mass of Na2SO4 formed from 1 mol NaOH + 1 mol H2SO4.","answer":"142"},
    {"topic":"Reactivity","difficulty":"Hard","question":"Explain use of molar mass in reactions.","answer":"convert moles to grams"},

    # Structure 1.4.4 — Empirical & molecular formula
    {"topic":"Empirical formula","difficulty":"Easy","question":"Empirical formula of CH2O2?","answer":"CH2O2"},
    {"topic":"Empirical formula","difficulty":"Easy","question":"Molecular formula of glucose if Mr=180?","answer":"C6H12O6"},
    {"topic":"Empirical formula","difficulty":"Medium","question":"Determine molecular formula: empirical CH2O, Mr=60.","answer":"C2H4O2"},
    {"topic":"Empirical formula","difficulty":"Medium","question":"Simplest formula of 40% C, 6.7% H, 53.3% O?","answer":"CH2O"},
    {"topic":"Empirical formula","difficulty":"Hard","question":"Percentage composition → empirical formula: 36% C, 48% O, 16% H","answer":"CH2O"},

    # Structure 1.4.5 — Molar concentration
    {"topic":"Molar concentration","difficulty":"Easy","question":"Calculate [NaCl] if 0.1 mol in 1 dm3.","answer":"0.1 mol/dm3"},
    {"topic":"Molar concentration","difficulty":"Easy","question":"[HCl] in 0.5 mol in 2 dm3?","answer":"0.25 mol/dm3"},
    {"topic":"Molar concentration","difficulty":"Medium","question":"0.2 mol solute in 250 cm3 solution?","answer":"0.8 mol/dm3"},
    {"topic":"Molar concentration","difficulty":"Medium","question":"[NaOH] if 0.05 mol in 500 cm3?","answer":"0.1 mol/dm3"},
    {"topic":"Molar concentration","difficulty":"Hard","question":"Convert 2 g/L NaCl to mol/dm3 (Mr=58.5).","answer":"0.034 mol/dm3"},

    # Structure 1.4.6 — Avogadro’s law
    {"topic":"Gas volumes","difficulty":"Easy","question":"Volume of 2 mol of ideal gas at STP? (1 mol = 22.7 L)","answer":"45.4"},
    {"topic":"Gas volumes","difficulty":"Medium","question":"Calculate moles from 22.7 L O2 at STP.","answer":"1"},
    {"topic":"Gas volumes","difficulty":"Medium","question":"0.5 mol of H2 gas volume?","answer":"11.35"},
    {"topic":"Gas volumes","difficulty":"Hard","question":"Find moles in 113.5 L of gas at STP.","answer":"5"},
    {"topic":"Gas volumes","difficulty":"Hard","question":"Volume of 0.2 mol CO2 at STP?","answer":"4.54"},

    # Structure 1.5 — Ideal gases
    {"topic":"Ideal gases","difficulty":"Easy","question":"State one assumption of ideal gas model.","answer":"negligible volume"},
    {"topic":"Ideal gases","difficulty":"Easy","question":"State a second assumption of ideal gas model.","answer":"elastic collisions"},
    {"topic":"Ideal gases","difficulty":"Medium","question":"Why do real gases deviate at high P?","answer":"intermolecular forces"},
    {"topic":"Ideal gases","difficulty":"Medium","question":"Why do real gases deviate at low T?","answer":"condensation"},
    {"topic":"Ideal gases","difficulty":"Hard","question":"Use PV=nRT to find P if V=2L, n=0.5mol, T=300K, R=8.31","answer":"622.5"}
]

# -----------------------------
# Sidebar filters
# -----------------------------
selected_topic = st.sidebar.selectbox("Select topic", ["All"] + sorted(set(q["topic"] for q in question_bank)))
selected_difficulty = st.sidebar.selectbox("Select difficulty", ["All","Easy","Medium","Hard"])

# -----------------------------
# Filter questions once
# -----------------------------
if not st.session_state.filtered_questions_initialized:
    st.session_state.filtered_questions = [
        q for q in question_bank
        if (selected_topic=="All" or q["topic"]==selected_topic)
        and (selected_difficulty=="All" or q["difficulty"]==selected_difficulty)
    ]
    random.shuffle(st.session_state.filtered_questions)
    st.session_state.filtered_questions_initialized = True

# -----------------------------
# Utility: Check answer
# -----------------------------
def check_answer(student_input, correct_answer):
    student_input = student_input.strip().replace("×10^", "e")
    correct_answer = correct_answer.strip().replace("×10^", "e")
    
    num_unit_pattern = r"([+-]?\d*\.?\d+(?:[eE][+-]?\d+)?)\s*([a-zA-Z0-9/\-]*)"
    correct_match = re.match(num_unit_pattern, correct_answer)
    student_match = re.match(num_unit_pattern, student_input)
    
    # Numeric comparison
    if correct_match and student_match:
        try:
            correct_value = float(correct_match.group(1))
            student_value = float(student_match.group(1))
        except:
            return False, None
        # Check 3 significant figure tolerance ±0.5%
        if math.isclose(student_value, correct_value, rel_tol=0.005):
            return True, None
        else:
            return False, correct_match.group(2)
    else:
        # Non-numeric answers, ignore case and spaces
        if student_input.lower().replace(" ", "") == correct_answer.lower().replace(" ", ""):
            return True, None
        else:
            return False, None

# -----------------------------
# Main Question Display
# -----------------------------
if len(st.session_state.filtered_questions) == 0:
    st.warning("No questions available for this selection!")
else:
    idx = st.session_state.current_index % len(st.session_state.filtered_questions)
    q = st.session_state.filtered_questions[idx]

    st.markdown(f"**Topic:** {q['topic']}")
    st.markdown(f"**Question:** {q['question']}")

    st.session_state.last_answer = st.text_input("Type your answer here:", value=st.session_state.last_answer, key=f"input_{idx}")

    if st.button("Submit Answer"):
        st.session_state.total_attempts += 1
        result, expected_unit = check_answer(st.session_state.last_answer, q["answer"])

        if result:
            st.session_state.correct_count += 1
            st.success("Correct!")
            student_response = "Correct"
        else:
            st.error(f"Incorrect! Correct answer: {q['answer']}")
            student_response = "Incorrect"
            st.session_state.last_answer = ""  # Do not advance yet

        # Save progress
        new_entry = pd.DataFrame([{
            "Question": q["question"],
            "Topic": q["topic"],
            "Difficulty": q["difficulty"],
            "Student Response": student_response,
            "Correct Answer": q["answer"]
        }])
        df_progress = pd.concat([df_progress, new_entry], ignore_index=True)
        df_progress.to_csv(progress_file, index=False)

    if st.button("Next Question") and st.session_state.last_answer == "":
        st.session_state.current_index += 1
        st.experimental_rerun()

# -----------------------------
# Display progress
# -----------------------------
st.sidebar.markdown(f"**Correct:** {st.session_state.correct_count}")
st.sidebar.markdown(f"**Total Attempts:** {st.session_state.total_attempts}")

# -----------------------------
# Reset progress
# -----------------------------
if st.sidebar.button("Reset Progress"):
    if os.path.exists(progress_file):
        os.remove(progress_file)
    st.session_state.correct_count = 0
    st.session_state.total_attempts = 0
    st.session_state.current_index = 0
    st.session_state.last_answer = ""
    st.session_state.filtered_questions_initialized = False
    st.success("Progress has been reset. Start a new session now.")
