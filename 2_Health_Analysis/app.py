import streamlit as st
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

# Load GOOGLE_API_KEY from .env
load_dotenv()

st.set_page_config(page_title="Blood Report Analyzer", page_icon="🩺", layout="centered")
st.title("🩺 AI Blood Report & Diet Assistant")

# Initialize the Gemini model
llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")

# Store results across tab switches
if "extracted_values" not in st.session_state:
    st.session_state.extracted_values = None
if "diet_plan" not in st.session_state:
    st.session_state.diet_plan = None

# Create the 3 tabs
tab1, tab2, tab3 = st.tabs(["1. Enter Report", "2. Extracted Values", "3. Diet Plan"])

# --- TAB 1: INPUT & SUBMIT ---
with tab1:
    st.subheader("Paste Blood Report Data")
    blood_report = st.text_area(
        "Enter or paste the blood report values below:",
        height=220,
        placeholder="Example:\nHemoglobin: 11.2 g/dL (Normal: 13.5-17.5)\nBilirubin Total: 0.8 mg/dL (Normal: 0.2-1.2)"
    )

    if st.button("Analyze Report", type="primary"):
        if not blood_report.strip():
            st.warning("Please enter blood report data before submitting.")
        else:
            # Step 1: Extraction
            with st.spinner("Step 1/2: Extracting and classifying blood values..."):
                extraction_prompt = f"""
You are a medical data extraction assistant.

From the blood report below, extract ALL test values and classify each one as HIGH, LOW, or NORMAL
based on the reference ranges provided in the report.

Format your response as:
- Test Name: value | Status: HIGH/LOW/NORMAL | Reference: range

Blood Report:
{blood_report}
"""
                extraction_response = llm.invoke(extraction_prompt)
                extracted_values = extraction_response.text
                st.session_state.extracted_values = extracted_values

            # Step 2: Diet Plan
            with st.spinner("Step 2/2: Generating personalized Indian diet plan..."):
                diet_prompt = f"""
You are a clinical nutritionist specializing in Indian dietary habits.

Based on the blood work analysis below, write:
1. A short health summary in 4-5 lines explaining the patient's condition in simple language
2. A short, practical Indian diet plan having only two sections (1) Foods to avoid (2) Foods to eat more of.
   Do not include any other sections in diet plan.

Blood Work Analysis:
{extracted_values}
"""
                extract_prompt = llm.invoke(diet_prompt)
                extracted_data = extract_prompt.text
                st.session_state.diet_plan = extracted_data

            st.success("Analysis complete! Switch to Tab 2 and Tab 3 to view your results.")

# --- TAB 2: STEP 1 RESULTS ---
with tab2:
    st.subheader("Extracted Blood Test Values")
    if st.session_state.extracted_values:
        st.markdown(st.session_state.extracted_values)
    else:
        st.info("No results yet. Enter a blood report in Tab 1 and click 'Analyze Report'.")

# --- TAB 3: STEP 2 RESULTS ---
with tab3:
    st.subheader("Health Summary & Indian Diet Plan")
    if st.session_state.diet_plan:
        st.markdown(st.session_state.diet_plan)
    else:
        st.info("No diet plan yet. Enter a blood report in Tab 1 and click 'Analyze Report'.")
