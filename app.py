import streamlit as st
import pickle
import numpy as np

# ---------------- LOAD ----------------
model = pickle.load(open("models/model.pkl", "rb"))
scaler = pickle.load(open("models/scaler.pkl", "rb"))

# ---------------- PAGE ----------------
st.set_page_config(page_title="Loan Predictor", page_icon="🏦")

st.title("🏦 M&M Loan Predictor")

# ---------------- INPUT ----------------
income = st.number_input("Income")
co_income = st.number_input("Co Income")
loan = st.number_input("Loan Amount")
savings = st.number_input("Savings")
dependents = st.number_input("Dependents", step=1)
collateral = st.number_input("Collateral")
existing_loan = st.number_input("Existing Loan")
overdue = st.number_input("Overdue")
bounce = st.number_input("Bounce Count")

employment = st.selectbox("Employment", ["Salaried", "Self"])
purpose = st.selectbox("Purpose", ["Home", "Car", "Business"])
area = st.selectbox("Area", ["Urban", "Semi-Urban", "Rural"])
gender = st.selectbox("Gender", ["Male", "Female"])
education = st.selectbox("Graduate", ["Yes", "No"])

cibil = st.slider("CIBIL", 300, 900, 700)
tenure = st.selectbox("Tenure", [12,24,36,48,60])
age = st.number_input("Age", 18, 70)

# ---------------- ENCODING ----------------
employment_val = 1 if employment == "Salaried" else 0
education_val = 1 if education == "Yes" else 0
gender_val = 1 if gender == "Male" else 0

area_map = {"Urban": 2, "Semi-Urban": 1, "Rural": 0}
purpose_map = {"Home": 2, "Car": 1, "Business": 0}

# ---------------- EMI ----------------
def emi(principal, tenure, rate=10):
    r = rate / (12 * 100)
    return (principal * r * (1+r)**tenure) / ((1+r)**tenure - 1)

# ---------------- RISK ----------------
def calculate_risk(data, cibil):
    score = 0

    if data["income"] > data["loan"]/2:
        score += 20
    else:
        score -= 20

    if cibil > 750:
        score += 25
    elif cibil > 650:
        score += 15
    else:
        score -= 25

    if data["overdue"] > 0:
        score -= 15

    if data["bounce"] > 0:
        score -= 15

    if data["collateral"] > data["loan"]:
        score += 20

    return score

# ---------------- PREDICT ----------------
if st.button("Predict"):

    features = np.array([[ 
        income, co_income, loan, savings, dependents,
        collateral, existing_loan, overdue, bounce,
        employment_val, purpose_map[purpose], area_map[area],
        gender_val, education_val, cibil, tenure, age
    ]])

    features_scaled = scaler.transform(features)

    pred = model.predict(features_scaled)
    prob = model.predict_proba(features_scaled)  # 🔥 fix here also

    confidence = max(prob[0]) * 100

    data = {
        "income": income,
        "loan": loan,
        "overdue": overdue,
        "bounce": bounce,
        "collateral": collateral
    }

    risk = calculate_risk(data, cibil)
    emi_val = emi(loan, tenure)

    st.write("### 📊 Result")

    st.write("💰 EMI:", round(emi_val,2))
    st.write("🏦 Confidence:", round(confidence,2), "%")

    # ✅ result define cheyyi
    if pred[0] == 1:
        if risk > 20:
            result = "APPROVED"
            st.success("✅ APPROVED")
        else:
            result = "RISKY APPROVAL"
            st.warning("⚠️ RISKY APPROVAL")
    else:
        result = "REJECTED"
        st.error("❌ REJECTED")

    st.write("📊 Risk Score:", risk)

    # ✅ reasons add cheyyi
    reasons = []

    if income < loan / 2:
        reasons.append("Low income")

    if cibil < 600:
        reasons.append("Low CIBIL")

    if overdue > 0:
        reasons.append("Overdue payments")

    if existing_loan > income:
        reasons.append("High loan burden")

    if bounce > 0:
        reasons.append("Check bounce history")

    if collateral < loan:
        reasons.append("Low collateral")

    if not reasons:
        reasons.append("Strong profile")

    # ✅ PDF IMPORT (inside safe block)
    from utils.helper import generate_pdf

    pdf_data = {
        "income": income,
        "loan": loan,
        "emi": emi_val,
        "cibil": cibil,
        "result": result,
        "confidence": round(confidence, 2),
        "reasons": reasons
    }

    generate_pdf(pdf_data)

    with open("report.pdf", "rb") as file:
        st.download_button(
            "📄 Download Report",
            file,
            file_name="loan_report.pdf",
            mime="application/pdf"
        )
        
        
        
#to run the code 
#streamlit run app.py