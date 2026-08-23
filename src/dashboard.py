import os
import json
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, Any, List

from src.predict import MentalHealthPredictor
from src.explainability import TextExplainer
from src.utils import generate_pdf_report, plot_emotion_pie, plot_wordcloud

def style_dashboard() -> None:
    """Sets a premium look with custom CSS styling."""
    st.markdown("""
        <style>
        .main-header {
            font-size: 2.5rem;
            color: #336699;
            font-weight: bold;
            margin-bottom: 0.5rem;
        }
        .subheader {
            color: #555;
            margin-bottom: 2rem;
        }
        .card {
            background-color: #f7f9fc;
            padding: 1.5rem;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.05);
            margin-bottom: 1.5rem;
        }
        .traffic-light-green {
            background-color: #d4edda;
            color: #155724;
            padding: 8px;
            border-radius: 5px;
            font-weight: bold;
            border-left: 5px solid #28a745;
        }
        .traffic-light-yellow {
            background-color: #fff3cd;
            color: #856404;
            padding: 8px;
            border-radius: 5px;
            font-weight: bold;
            border-left: 5px solid #ffc107;
        }
        .traffic-light-orange {
            background-color: #ffe8d6;
            color: #d97706;
            padding: 8px;
            border-radius: 5px;
            font-weight: bold;
            border-left: 5px solid #f97316;
        }
        .traffic-light-red {
            background-color: #f8d7da;
            color: #721c24;
            padding: 8px;
            border-radius: 5px;
            font-weight: bold;
            border-left: 5px solid #dc3545;
        }
        </style>
    """, unsafe_allow_html=True)

def render_dashboard() -> None:
    """Renders the main dashboard layouts, widgets, and sidebar controls."""
    st.set_page_config(
        page_title="Mental Health Text Monitor",
        page_icon="🧠",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    style_dashboard()

    # Session State Init
    if "history" not in st.session_state:
        st.session_state["history"] = []

    st.markdown("<div class='main-header'>🧠 Mental Health Monitoring Dashboard</div>", unsafe_allow_html=True)
    st.markdown("<div class='subheader'>An AI-assisted Text Analysis Screening Tool for Emotional Distress Detection</div>", unsafe_allow_html=True)

    # Sidebar Controls
    st.sidebar.header("🔧 Settings & Controls")
    model_choice = st.sidebar.selectbox(
        "Select Classification Model",
        ["roberta", "distilbert", "baseline"]
    )
    
    # Initialize Predictor and Explainer
    predictor = MentalHealthPredictor(model_choice)
    explainer = TextExplainer(predictor)
    
    st.sidebar.info(f"Active Model: {predictor.model_type.upper()}")
    
    if st.sidebar.button("Clear History Log"):
        st.session_state["history"] = []
        st.success("History cleared!")
        
    # Main Tabs
    tab_single, tab_batch, tab_analytics, tab_patient = st.tabs([
        "📝 Single Entry Assessment", 
        "📂 Bulk Batch Processing (CSV)", 
        "📊 Model Benchmarks & Statistics",
        "📥 Patient Submitted Reports"
    ])
    
    # Tab 1: Single Entry
    with tab_single:
        st.subheader("Analyze Text Sample")
        input_text = st.text_area(
            "Paste or write journal entries, statements, or message logs here:",
            placeholder="Type your text here...",
            height=150
        )
        
        col_btn, col_sample = st.columns([1, 4])
        with col_btn:
            analyze_clicked = st.button("Perform Diagnostics", type="primary")
            
        with col_sample:
            # Presets to help user test quickly
            sample_preset = st.selectbox(
                "Or load a sample statement:",
                [
                    "-- Select Preset --",
                    "I had an amazing weekend with my close friends and family. Feeling energetic!",
                    "I am constantly trembling and crying, worrying about my future and whether everything will collapse.",
                    "Everything feels so heavy lately. I don't feel like going out or doing anything, just sleeping all day.",
                    "I cannot handle this pain anymore, there is no hope. Everyone would be better off without me."
                ]
            )
            if sample_preset != "-- Select Preset --":
                input_text = sample_preset
                
        if analyze_clicked and input_text.strip():
            with st.spinner("Running deep learning diagnostics..."):
                results = predictor.predict(input_text)
                
                # Append to history
                st.session_state["history"].append({
                    "text": input_text[:50] + "...",
                    "prediction": results["prediction"],
                    "risk_score": results["risk_score"],
                    "risk_level": results["risk_level"]
                })
                
                # Layout
                col_left, col_right = st.columns(2)
                
                with col_left:
                    st.markdown("### 🏷️ Classification Results")
                    st.metric(
                        label="Predicted Category", 
                        value=results["prediction"], 
                        delta=f"Confidence: {results['confidence']:.2%}"
                    )
                    
                    # Risk score gauge representation
                    risk_val = results["risk_score"]
                    st.write(f"**Risk Score:** {risk_val:.1f} / 100")
                    st.progress(int(risk_val))
                    
                    # Traffic light alert
                    light = results["traffic_light"]
                    if light == "Green":
                        st.markdown(f"<div class='traffic-light-green'>🟢 LOW RISK STATUS: {results['risk_level']}</div>", unsafe_allow_html=True)
                    elif light == "Yellow":
                        st.markdown(f"<div class='traffic-light-yellow'>🟡 MODERATE RISK STATUS: {results['risk_level']}</div>", unsafe_allow_html=True)
                    elif light == "Orange":
                        st.markdown(f"<div class='traffic-light-orange'>🟠 HIGH RISK STATUS: {results['risk_level']}</div>", unsafe_allow_html=True)
                    else:
                        st.markdown(f"<div class='traffic-light-red'>🔴 CRITICAL RISK STATUS: {results['risk_level']}</div>", unsafe_allow_html=True)
                        
                    st.info(f"**Recommendation:** {results['recommendation']}")
                    
                    # Class breakdown bar chart
                    st.markdown("#### Class Confidence Probabilities")
                    prob_df = pd.DataFrame(
                        list(results["probabilities"].items()),
                        columns=["Category", "Probability"]
                    )
                    st.bar_chart(prob_df.set_index("Category"))

                with col_right:
                    st.markdown("### 🔬 Explainable AI Attribution")
                    st.write("Attribution of individual tokens toward the classification output (LOO feature importance):")
                    
                    word_scores = explainer.explain_text(input_text)
                    
                    # Render inline text highlight
                    highlighted_text = ""
                    for word, score in word_scores[:10]: # Top 10 words
                        color = "#fff"
                        if score > 0.05:
                            # Contributed to negative class
                            if results["prediction"] in ["Depression", "Anxiety", "Suicidal"]:
                                color = "#f8d7da" # Soft red
                            else:
                                color = "#d4edda" # Soft green
                        elif score < -0.05:
                            color = "#e2e3e5" # Grey
                        
                        highlighted_text += f"<span style='background-color:{color}; padding: 2px 4px; margin: 2px; border-radius: 3px; border: 1px solid #ccc;'>{word} ({score:.2f})</span> "
                    
                    st.markdown(f"<div style='border: 1px solid #ddd; padding: 10px; border-radius: 5px; background: white;'>{highlighted_text}</div>", unsafe_allow_html=True)
                    
                    # Emotion breakdown & Pie chart
                    st.markdown("#### Emotion Distribution")
                    pie_path = "outputs/temp_emotion_pie.png"
                    plot_emotion_pie(results["emotions"], pie_path)
                    st.image(pie_path, use_container_width=True)
                    
                    # PDF generation option
                    pdf_path = "outputs/screening_report.pdf"
                    generate_pdf_report(
                        text=input_text,
                        prediction=results["prediction"],
                        confidence=results["confidence"],
                        probabilities=results["probabilities"],
                        risk_score=results["risk_score"],
                        risk_level=results["risk_level"],
                        recommendation=results["recommendation"],
                        sentiment=results["sentiment"],
                        emotions=results["emotions"],
                        output_path=pdf_path
                    )
                    
                    with open(pdf_path, "rb") as f:
                        st.download_button(
                            label="📥 Download Clinical PDF Report",
                            data=f,
                            file_name="mental_health_report.pdf",
                            mime="application/pdf"
                        )
    
    # Tab 2: Batch Assessment
    with tab_batch:
        st.subheader("Process Bulk CSV Datasets")
        uploaded_file = st.file_uploader("Upload CSV containing text column", type=["csv"])
        
        if uploaded_file is not None:
            df = pd.read_csv(uploaded_file)
            st.write("Data Preview:", df.head())
            
            text_col = st.selectbox("Select Text Column Name", df.columns)
            
            if st.button("Run Bulk Analysis"):
                predictions = []
                risk_scores = []
                
                with st.spinner("Processing batch..."):
                    for text in df[text_col]:
                        res = predictor.predict(str(text))
                        predictions.append(res["prediction"])
                        risk_scores.append(res["risk_score"])
                        
                df["predicted_status"] = predictions
                df["risk_score"] = risk_scores
                
                st.success("Batch diagnostics completed!")
                st.write(df.head())
                
                # Plot trend / risk timeline
                st.subheader("Trend Analytics")
                fig, ax = plt.subplots(figsize=(10, 4))
                ax.plot(df["risk_score"], marker='o', linestyle='-', color='#336699')
                ax.set_title("Timeline of Calculated Risk Scores")
                ax.set_ylabel("Risk Score (0-100)")
                ax.set_xlabel("Entries Sequential Index")
                st.pyplot(fig)
                
                # Class Distribution pie
                st.subheader("Predicted Classes Distribution")
                fig_dist, ax_dist = plt.subplots()
                df["predicted_status"].value_counts().plot.pie(autopct='%1.1f%%', ax=ax_dist, colors=['#FF9999', '#66B2FF', '#99FF99', '#FFCC99'])
                ax_dist.set_ylabel('')
                st.pyplot(fig_dist)
                
                # CSV Export
                csv_data = df.to_csv(index=False).encode('utf-8')
                st.download_button("📥 Download predictions CSV", data=csv_data, file_name="predictions.csv", mime="text/csv")
                
    # Tab 3: Metrics & Visuals
    with tab_analytics:
        st.subheader("Model Validation & Training Visualizations")
        
        # Historical / Model performance dataframe loads
        if os.path.exists("outputs/model_comparison.csv"):
            comp_df = pd.read_csv("outputs/model_comparison.csv")
            st.dataframe(comp_df)
        else:
            st.info("Train the models (`train.py`) to show direct comparison tables here.")
            
        # Display confusion matrix & ROC graphs if generated
        col_m1, col_m2 = st.columns(2)
        with col_m1:
            st.markdown("### RoBERTa Confusion Matrix")
            if os.path.exists("outputs/roberta_cm.png"):
                st.image("outputs/roberta_cm.png")
            else:
                st.write("RoBERTa Confusion matrix not found on disk. Run evaluations (`evaluate.py`).")
                
        with col_m2:
            st.markdown("### RoBERTa ROC Curves")
            if os.path.exists("outputs/roberta_roc.png"):
                st.image("outputs/roberta_roc.png")
            else:
                st.write("RoBERTa ROC curve not found on disk. Run evaluations (`evaluate.py`).")

        # Wordcloud visualizer
        st.markdown("### Dataset Word Cloud")
        wc_path = "outputs/dataset_wordcloud.png"
        if not os.path.exists(wc_path) and os.path.exists("dataset/mental_health.csv"):
            df_wc = pd.read_csv("dataset/mental_health.csv")
            plot_wordcloud(df_wc['text'].tolist(), wc_path)
            
        if os.path.exists(wc_path):
            st.image(wc_path)
        else:
            st.write("Run evaluations or train the baseline to construct dataset wordclouds.")

    # Tab 4: Patient Submitted Reports
    with tab_patient:
        st.subheader("Remote Patient Submissions")
        log_path = "outputs/patient_logs.json"
        
        if not os.path.exists(log_path):
            st.info("No patient submissions logged yet. Once patients submit entries on the Patient Dashboard, they will appear here.")
        else:
            try:
                with open(log_path, "r") as f:
                    patient_logs = json.load(f)
            except Exception as e:
                st.error(f"Error reading submissions log: {str(e)}")
                patient_logs = []
                
            if not patient_logs:
                st.info("No patient submissions logged yet.")
            else:
                st.write(f"Showing {len(patient_logs)} remote submission(s)")
                
                # Render logs in a nice list expansion
                for idx, log in enumerate(patient_logs):
                    traffic_light = log.get("traffic_light", "Green")
                    
                    with st.expander(f"🕒 Submissions logged at: {log['timestamp']} | Category: {log['prediction']} | Risk: {log['risk_level']}"):
                        st.markdown(f"**Patient Text Input:**")
                        st.write(f"\"{log['text']}\"")
                        
                        col1, col2 = st.columns(2)
                        with col1:
                            st.write(f"**Model Category:** {log['prediction']} (Confidence: {log['confidence']:.2%})")
                            st.write(f"**Calculated Risk Rating:** {log['risk_score']:.1f}/100")
                            st.progress(int(log['risk_score']))
                            
                            # Alert badge
                            if traffic_light == "Green":
                                st.markdown(f"<div class='traffic-light-green'>🟢 LOW RISK STATUS: {log['risk_level']}</div>", unsafe_allow_html=True)
                            elif traffic_light == "Yellow":
                                st.markdown(f"<div class='traffic-light-yellow'>🟡 MODERATE RISK STATUS: {log['risk_level']}</div>", unsafe_allow_html=True)
                            elif traffic_light == "Orange":
                                st.markdown(f"<div class='traffic-light-orange'>🟠 HIGH RISK STATUS: {log['risk_level']}</div>", unsafe_allow_html=True)
                            else:
                                st.markdown(f"<div class='traffic-light-red'>🔴 CRITICAL RISK STATUS: {log['risk_level']}</div>", unsafe_allow_html=True)
                                
                        with col2:
                            st.write(f"**Detected Sentiment:** {log['sentiment']}")
                            st.info(f"**Assigned Recommendation:** {log['recommendation']}")
                            
                            # Generate individual PDF report
                            pdf_filename = f"outputs/screening_report_{idx}.pdf"
                            
                            generate_pdf_report(
                                text=log['text'],
                                prediction=log['prediction'],
                                confidence=log['confidence'],
                                probabilities={log['prediction']: log['confidence']},
                                risk_score=log['risk_score'],
                                risk_level=log['risk_level'],
                                recommendation=log['recommendation'],
                                sentiment=log['sentiment'],
                                emotions=log.get("emotions", {}),
                                output_path=pdf_filename
                            )
                            
                            if os.path.exists(pdf_filename):
                                with open(pdf_filename, "rb") as pdf_file:
                                    st.download_button(
                                        label="📥 Download Clinical PDF Report",
                                        data=pdf_file,
                                        file_name=f"patient_report_{log['timestamp'].replace(' ', '_').replace(':', '-')}.pdf",
                                        mime="application/pdf",
                                        key=f"dl_btn_{idx}"
                                    )

if __name__ == "__main__":
    render_dashboard()
