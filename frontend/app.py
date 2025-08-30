import streamlit as st
import requests
import json
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# API Configuration
API_URL = os.getenv("API_URL", "http://localhost:8000")

# Page configuration
st.set_page_config(
    page_title="Indian Legal & Policy Assistant",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1E3A8A;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #1E3A8A;
        margin-top: 1rem;
        margin-bottom: 0.5rem;
        border-bottom: 1px solid #E5E7EB;
        padding-bottom: 0.5rem;
    }
    .card {
        background-color: #F3F4F6;
        border-radius: 0.5rem;
        padding: 1rem;
        margin-bottom: 1rem;
        border-left: 4px solid #1E3A8A;
    }
    .highlight {
        font-weight: bold;
        color: #1E3A8A;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("<h1 class='main-header'>Indian Legal & Policy Assistant</h1>", unsafe_allow_html=True)
st.markdown("Multi-agent AI system for analyzing Indian legal clauses using collaborative reasoning")

# Sidebar
st.sidebar.image("https://upload.wikimedia.org/wikipedia/commons/5/55/Emblem_of_India.svg", width=100)
st.sidebar.title("About")
st.sidebar.info(
    "This application uses AI to analyze legal clauses in Indian contracts. "
    "It provides law references, clause breakdown, risk assessment, and actionable recommendations."
)

# Language selection
language_options = ["English", "Hindi", "Tamil"]
selected_language = st.sidebar.selectbox("Output Language", language_options, index=0)

# Main input area
st.markdown("<h2 class='sub-header'>Enter Legal Clause</h2>", unsafe_allow_html=True)
clause_text = st.text_area(
    "Paste your legal clause here:",
    height=150,
    placeholder="e.g., The employee shall not work with any competitor for 3 years after leaving."
)

# Process button
if st.button("Analyze Clause", type="primary"):
    if len(clause_text.strip()) < 10:
        st.error("Please enter a valid legal clause (at least 10 characters).")
    else:
        with st.spinner("Analyzing your clause..."):
            try:
                # Prepare request
                payload = {
                    "clause": clause_text,
                    "language": selected_language.lower()
                }
                
                # Make API request
                response = requests.post(f"{API_URL}/analyze", json=payload)
                
                if response.status_code == 200:
                    results = response.json()
                    
                    # Display results in a 2x2 grid
                    col1, col2 = st.columns(2)
                    
                    # Law References
                    with col1:
                        st.markdown("<h3 class='sub-header'>📚 Law References</h3>", unsafe_allow_html=True)
                        with st.container(border=True):
                            if "law_retrieval" in results and "laws" in results["law_retrieval"]:
                                for law in results["law_retrieval"]["laws"]:
                                    st.markdown(f"**{law.get('act', 'Unknown Act')} - Section {law.get('section', 'N/A')}**")
                                    st.markdown(f"{law.get('text', 'No text available')}")
                                    st.markdown(f"Match Type: {law.get('match_type', 'N/A')}")
                                    st.divider()
                            
                            if "law_retrieval" in results and "cases" in results["law_retrieval"]:
                                st.markdown("**Relevant Case Law:**")
                                for case in results["law_retrieval"]["cases"]:
                                    st.markdown(f"**{case.get('title', 'Unknown Case')}**")
                                    st.markdown(f"*Facts:* {case.get('facts', 'No facts available')}")
                                    st.markdown(f"*Holding:* {case.get('holding', 'No holding available')}")
                                    st.markdown(f"Relevance: {case.get('relevance_score', 0):.4f}")
                                    st.divider()
                    
                    # Clause Analysis
                    with col2:
                        st.markdown("<h3 class='sub-header'>🔍 Clause Analysis</h3>", unsafe_allow_html=True)
                        with st.container(border=True):
                            if "analysis" in results:
                                analysis = results["analysis"]
                                st.markdown(f"**Subject:** {analysis.get('subject', 'Not identified')}")
                                st.markdown(f"**Action:** {analysis.get('action', 'Not identified')}")
                                st.markdown(f"**Restriction:** {analysis.get('restriction', 'None')}")
                                st.markdown(f"**Duration:** {analysis.get('duration', 'Not specified')}")
                                
                                st.markdown("**Obligations:**")
                                obligations = analysis.get('obligations', [])
                                if obligations:
                                    for obligation in obligations:
                                        st.markdown(f"- {obligation}")
                                else:
                                    st.markdown("- None specified")
                                
                                st.markdown("**Exceptions:**")
                                exceptions = analysis.get('exceptions', [])
                                if exceptions:
                                    for exception in exceptions:
                                        st.markdown(f"- {exception}")
                                else:
                                    st.markdown("- None specified")
                    
                    col3, col4 = st.columns(2)
                    
                    # Comparison & Risk
                    with col3:
                        st.markdown("<h3 class='sub-header'>⚠️ Comparison & Risk</h3>", unsafe_allow_html=True)
                        with st.container(border=True):
                            if "comparison" in results:
                                comparison = results["comparison"]
                                
                                # Risk level based on compliance score
                                compliance_score = comparison.get('compliance_score', 0)
                                if compliance_score >= 80:
                                    risk_level = "low"
                                elif compliance_score >= 50:
                                    risk_level = "medium"
                                else:
                                    risk_level = "high"
                                    
                                risk_color = {
                                    'high': 'red',
                                    'medium': 'orange',
                                    'low': 'green'
                                }.get(risk_level, 'gray')
                                
                                st.markdown(f"**Risk Level:** <span style='color:{risk_color};font-weight:bold;'>{risk_level.upper()}</span>", unsafe_allow_html=True)
                                st.markdown(f"**Similarity to Standard:** {comparison.get('compliance_score', 'N/A')}%")
                                
                                st.markdown("**Clause Type:** " + comparison.get('clause_type', 'Unknown'))
                                
                                st.markdown("**Risks:**")
                                risks = comparison.get('risks', [])
                                if risks:
                                    for risk in risks:
                                        st.markdown(f"- {risk}")
                                else:
                                    st.markdown("- None identified")
                                
                                st.markdown("**Applicable Laws:**")
                                applicable_laws = comparison.get('applicable_laws', [])
                                if applicable_laws:
                                    for law in applicable_laws:
                                        st.markdown(f"- {law.get('act', 'Unknown Act')} Section {law.get('section', 'N/A')}: {law.get('description', 'No description')}")
                                else:
                                    st.markdown("- None identified")
                                
                                st.markdown(f"**Standard Comparison:** {comparison.get('comparison_summary', 'No comparison available')}")
                    
                    # Advisory
                    with col4:
                        st.markdown("<h3 class='sub-header'>💡 Recommendations</h3>", unsafe_allow_html=True)
                        with st.container(border=True):
                            if "advice" in results:
                                st.markdown(results["advice"])
                else:
                    st.error(f"Error: {response.status_code} - {response.text}")
            except Exception as e:
                st.error(f"An error occurred: {str(e)}")

# Example section
with st.expander("See Example"):
    st.markdown("""
    **Example Clause:**
    
    "The employee shall not work with any competitor for 3 years after leaving the company within the territory of India."
    
    **Expected Analysis:**
    
    - **Law References:** Section 27 of Indian Contract Act, relevant case law on non-compete clauses
    - **Clause Analysis:** Subject=Employee, Action=Non-compete, Restriction=3 years, Post-employment
    - **Comparison & Risk:** Typical Indian non-compete clauses limited to 12 months; 3 years is excessive
    - **Recommendations:** Negotiate reduction of non-compete duration; clause likely void under Indian law
    """)

# Footer
st.markdown("---")
st.markdown("© 2023 Indian Legal & Policy Assistant | Powered by Multi-Agent AI")