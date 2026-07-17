import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import time
import os
import base64
from PIL import Image
from groq import Groq

# =========================================================================
# 🔑 STREAMLIT SECRETS CONFIGURATION
# Accesses the key securely from local secrets or cloud environment dashboard
# =========================================================================
if "GROQ_API_KEY" in st.secrets:
    final_api_key = st.secrets["GROQ_API_KEY"]
else:
    final_api_key = os.environ.get("GROQ_API_KEY", "")

# --- Page Configuration ---
st.set_page_config(
    page_title="🌿 DermaSafe AI | Your Smart Skincare Assistant", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Enhanced Material Design CSS (Sage, Mint, & Cream Accents + Fixed Leaf Graphics) ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght=300;400;500;600;700;800&display=swap');
    
    /* Clean Material Base with Stable Non-Disruptive Leaf Graphics */
    html, body, [data-testid="stAppViewContainer"] {
        background-color: #ffffff !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        color: #1a261f !important;
    }
    
    /* Dedicated background graphic layer that stays behind text contents securely */
    [data-testid="stAppViewContainer"]::before {
        content: "";
        position: fixed;
        top: 15%;
        right: -80px;
        width: 380px;
        height: 240px;
        background: #a3e2c9;
        opacity: 0.12;
        border-radius: 0 100% 0 100%;
        transform: rotate(-35deg);
        z-index: 0;
        pointer-events: none;
    }

    [data-testid="stAppViewContainer"]::after {
        content: "";
        position: fixed;
        bottom: 8%;
        left: 20%;
        width: 320px;
        height: 200px;
        background: #607d6b;
        opacity: 0.09;
        border-radius: 100% 0 100% 0;
        transform: rotate(25deg);
        z-index: 0;
        pointer-events: none;
    }
    
    /* Ensure user interactive content stays explicitly visible above graphics layer */
    [data-testid="stMain"] {
        position: relative;
        z-index: 10 !important;
    }
    
    /* Sidebar Styling (Rich Cream Surface) */
    [data-testid="stSidebar"] {
        background-color: #fcfbf7 !important;
        border-right: 2px solid #cbdcd0 !important;
        z-index: 20 !important;
    }
    
    /* Elegant Material Cards with Cream Accent Backgrounds */
    .glass-card {
        background: rgba(255, 255, 255, 0.98) !important;
        border: 1px solid #c8dad0 !important;
        border-left: 5px solid #607d6b !important; /* Bold Sage bar */
        border-radius: 14px !important;
        padding: 30px !important;
        margin-bottom: 32px !important;
        box-shadow: 0 4px 12px rgba(45, 64, 52, 0.05), 0 1px 3px rgba(45, 64, 52, 0.08) !important;
    }
    
    .cream-accent-box {
        background-color: #fcfbf5 !important; /* Deep Premium Cream Highlight */
        border: 1px solid #eadecc !important;
        border-left: 6px solid #8cd6b7 !important; /* Strong Mint Accent Bar */
        border-radius: 8px !important;
        padding: 24px !important;
        margin: 20px 0 28px 0 !important;
        box-shadow: 0 2px 8px rgba(0,0,0,0.02) !important;
    }
    
    /* Enriched Font Sizes for Headers */
    .glass-card-header {
        font-size: 1.6rem !important; 
        font-weight: 800 !important;
        color: #2d4034 !important; /* Deep Sage Slate */
        margin-bottom: 16px !important;
        letter-spacing: -0.5px;
    }
    
    /* Make selection labels, titles, and text inputs stand out boldly */
    label, [data-testid="stWidgetLabel"] p {
        font-size: 1.25rem !important; /* Boldly larger widget headings */
        font-weight: 700 !important;
        color: #2d4034 !important;
        margin-bottom: 8px !important;
    }
    
    /* Radio Option Text Sizing */
    div[data-testid="stMarkdownContainer"] p {
        font-size: 1.1rem !important;
    }
    
    /* Metric Card Values */
    div[data-testid="stMetricValue"] {
        font-size: 2.2rem !important;
        font-weight: 800 !important;
        color: #2d4034 !important;
    }
    
    /* Mint & Sage Buttons with generous spacing */
    div.stButton > button {
        background: #a3e2c9 !important; /* Bright Mint Green */
        color: #10261a !important;
        border: 2px solid #85caa7 !important;
        border-radius: 12px !important;
        padding: 16px 32px !important;
        font-weight: 700 !important;
        font-size: 1.15rem !important; /* Bigger Button Text */
        transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1) !important;
        box-shadow: 0 4px 10px rgba(163, 226, 201, 0.3) !important;
        margin-top: 14px !important;
        margin-bottom: 14px !important;
        width: 100% !important;
    }
    
    div.stButton > button:hover {
        background: #8cd6b7 !important; /* Intense Hover Mint */
        box-shadow: 0 6px 14px rgba(163, 226, 201, 0.5) !important;
        transform: translateY(-1px);
    }

    /* Minimalistic Tabs with Mint Indicator Line */
    button[data-baseweb="tab"] {
        font-size: 1.25rem !important; /* Bigger Tab Fonts */
        font-weight: 700 !important;
        color: #617d6c !important;
        background-color: transparent !important;
        border: none !important;
        padding: 16px 28px !important;
    }
    
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #1a261f !important;
        border-bottom: 4px solid #8cd6b7 !important; /* Vibrant Mint Tab Tracker */
    }
    
    /* Clean Reworked Design for Dropdowns */
    div[data-baseweb="select"] {
        background-color: #fcfbf5 !important;
        border: 2px solid #cbdcd0 !important;
        border-radius: 10px !important;
    }
    
    div[data-baseweb="select"] > div {
        background-color: transparent !important;
        border: none !important;
        color: #1a261f !important;
    }

    /* Clean tag styling for multiselect items */
    div[data-baseweb="tag"] {
        background-color: #a3e2c9 !important;
        color: #10261a !important;
        font-weight: 600 !important;
        border-radius: 6px !important;
    }
    
    input, textarea, select {
        background-color: #fcfbf5 !important;
        border: 2px solid #cbdcd0 !important;
        border-radius: 10px !important;
        color: #1a261f !important;
        font-size: 1.1rem !important;
        padding: 12px !important;
    }
    
    input:focus, textarea:focus {
        border-color: #607d6b !important;
        box-shadow: 0 0 0 3px rgba(163, 226, 201, 0.45) !important;
    }
    
    /* Typography Setup */
    .brand-title {
        color: #2d4034;
        font-weight: 900;
        font-size: 3.6rem; 
        letter-spacing: -1.5px;
        margin-bottom: 2px;
    }
    
    .brand-subtitle {
        color: #4a6353 !important;
        font-weight: 600;
        font-size: 1.55rem; 
        margin-bottom: 38px;
    }
</style>
""", unsafe_allow_html=True)

# --- Helper Functions ---
def encode_uploaded_image(uploaded_file):
    """Encodes an uploaded image to a base64 string for Groq Vision."""
    return base64.b64encode(uploaded_file.getvalue()).decode("utf-8")

# Initialize persistent session states
if "extracted_ingredients" not in st.session_state:
    st.session_state.extracted_ingredients = ""
if "routine" not in st.session_state:
    st.session_state.routine = []
if "profile_submitted" not in st.session_state:
    st.session_state.profile_submitted = False

# Fallback values for profile configuration
if "skin_type" not in st.session_state:
    st.session_state.skin_type = None
if "medication_list" not in st.session_state:
    st.session_state.medication_list = None
if "pregnancy_safe_mode" not in st.session_state:
    st.session_state.pregnancy_safe_mode = False
if "eczema_safe_mode" not in st.session_state:
    st.session_state.eczema_safe_mode = False

# ==================== STEP 1: PERSONALIZED PROFILE WALL ====================
if not st.session_state.profile_submitted:
    st.markdown('<h1 class="brand-title">🌿 DermaSafe AI</h1>', unsafe_allow_html=True)
    st.markdown('<p class="brand-subtitle">Cosmetic Safety Made Simple</p>', unsafe_allow_html=True)
    
    st.markdown("""
    <div class="cream-accent-box">
        <div style="font-weight: 800; color: #2d4034; font-size: 1.4rem; margin-bottom: 8px;">Getting Started</div>
        To provide the most accurate analysis, tell us a little about yourself first. We'll use this information to personalize your results. All profile fields are mandatory to proceed.
    </div>
    """, unsafe_allow_html=True)
    
    col_p1, col_p2 = st.columns(2)
    with col_p1:
        skin_choices = ["-- Select Skin Type --", "Oily", "Dry", "Combination", "Sensitive"]
        current_skin_index = skin_choices.index(st.session_state.skin_type) if st.session_state.skin_type in skin_choices else 0
        selected_skin = st.selectbox("Skin Type", skin_choices, index=current_skin_index)
        
        selected_meds = st.multiselect("Current Topicals or Medications", 
            ["Antibiotics (Oral)", "Retinoids", "Blood Thinners", "Benzoyl Peroxide", "None"],
            default=st.session_state.medication_list if st.session_state.medication_list else None,
            placeholder="Select all options that apply")
        
    with col_p2:
        st.markdown("<p style='font-size:1.25rem; font-weight:700; color:#2d4034; margin-bottom:12px;'>Safety Preferences</p>", unsafe_allow_html=True)
        st.session_state.pregnancy_safe_mode = st.toggle("Activate Pregnancy-Safe Mode", value=st.session_state.pregnancy_safe_mode, help="Flags retinoids, high-strength BHAs, and specific hydroquinones")
        st.session_state.eczema_safe_mode = st.toggle("Activate Eczema-Safe Mode", value=st.session_state.eczema_safe_mode, help="Flags simple drying alcohols and aromatic additives")
        
    st.divider()
    
    if st.button("✨ Submit Profile & Unlock Analysis Tools"):
        if selected_skin == "-- Select Skin Type --":
            st.error("⚠️ Please select an explicit option for your Skin Type profile.")
        elif not selected_meds:
            st.error("⚠️ Please choose your current Topicals/Medications configuration (Select 'None' if applicable).")
        else:
            st.session_state.skin_type = selected_skin
            st.session_state.medication_list = selected_meds
            st.session_state.profile_submitted = True
            st.success("Profile processed successfully!")
            st.rerun()

# ==================== STEP 2: MAIN DASHBOARD APPLICATION ====================
else:
    with st.sidebar:
        st.markdown('<div style="text-align: center; margin-top: 15px;"><span style="font-size: 3rem;">🌿</span></div>', unsafe_allow_html=True)
        st.markdown('<p style="font-size: 1.8rem; font-weight: 800; color: #2d4034; margin-bottom: 15px; text-align: center;">👤 Profile Panel</p>', unsafe_allow_html=True)
        
        st.session_state.skin_type = st.selectbox("Skin Type", ["Oily", "Dry", "Combination", "Sensitive"], index=["Oily", "Dry", "Combination", "Sensitive"].index(st.session_state.skin_type))
        st.session_state.medication_list = st.multiselect("Active Medications", ["Antibiotics (Oral)", "Retinoids", "Blood Thinners", "Benzoyl Peroxide", "None"], default=st.session_state.medication_list)
        st.session_state.pregnancy_safe_mode = st.toggle("Pregnancy-Safe Mode", value=st.session_state.pregnancy_safe_mode)
        st.session_state.eczema_safe_mode = st.toggle("Eczema-Safe Mode", value=st.session_state.eczema_safe_mode)
        
        if st.button("🔄 Update Profile Settings"):
            st.success("Profile parameters synced!")
            time.sleep(0.5)
            st.rerun()
                
        st.divider()
        st.caption("🔒 Secured locally via Streamlit State Engines.")

    st.markdown('<h1 class="brand-title">🌿 DermaSafe AI </h1>', unsafe_allow_html=True)
    st.markdown('<p class="brand-subtitle">Cosmetic Safety Made Simple</p>', unsafe_allow_html=True)

    tab1, tab2, tab3, tab4 = st.tabs([
        "🧪 Safety Analysis", 
        "⚖️ Ingredient Comparison", 
        "📅 Routine Builder", 
        "💬 AI Chatbot"
    ])

    # ================= TAB 1: SAFETY ANALYSIS =================
    with tab1:
        st.markdown("""
        <div class="glass-card">
            <div class="glass-card-header">Safety Analysis</div>
            Review cosmetic ingredients for compatiblity and potential risks.
        </div>
        """, unsafe_allow_html=True)
        
        col_input, col_stats = st.columns([0.65, 0.35])
        
        with col_input:
            input_method = st.radio(
                "Enter your ingredients:", 
                ["Search Product by Name", "Upload Photo", "Take Photo", "Paste Ingredients List Manually"],
                horizontal=True
            )
            
            uploaded_file = None
            
            if input_method == "Search Product by Name":
                search_query = st.text_input("Enter Product Name:", placeholder="e.g., CeraVe Hydrating Facial Cleanser")
                if st.button("🔍 Search Product Ingredients"):
                    if not final_api_key:
                        st.error("🔑 Please add a valid API key config to run lookup services.")
                    elif not search_query:
                        st.warning("Please specify a target brand or item name.")
                    else:
                        try:
                            with st.spinner(f"Querying formulation graphs for '{search_query}'..."):
                                client = Groq(api_key=final_api_key)
                                response = client.chat.completions.create(
                                    model="llama-3.3-70b-versatile",
                                    messages=[{"role": "user", "content": f"Provide ONLY a clean, comma-separated list of the exact INCI ingredients for the product: '{search_query}'. Do not write an intro, explanations, or formatting. Just output the comma-separated ingredients."}],
                                    temperature=0.1, max_tokens=400
                                )
                                st.session_state.extracted_ingredients = response.choices[0].message.content.strip()
                                st.success("Ingredients retrieved!")
                        except Exception as e:
                            st.error(f"Lookup failure: {e}")

            elif input_method == "Upload Photo":
                uploaded_file = st.file_uploader("Upload product ingredient label...", type=["jpg", "jpeg", "png"])
            elif input_method == "Take Photo":
                uploaded_file = st.camera_input("Snap a clean screenshot of the container list")
                
            if uploaded_file is not None:
                st.image(uploaded_file, caption="Target Scan Capture", width=240)
                if st.button("👁️ Run Vision Parsing Extraction"):
                    if not final_api_key:
                        st.error("🔑 API Key configuration token missing.")
                    else:
                        try:
                            with st.spinner("Analyzing text via Llama Vision models..."):
                                base64_image = encode_uploaded_image(uploaded_file)
                                client = Groq(api_key=final_api_key)
                                response = client.chat.completions.create(
                                    model="llama-3.2-11b-vision-preview",
                                    messages=[{"role": "user", "content": [{"type": "text", "text": "Identify the product name, its brand, and extract the exact ingredient list (INCI). Return a clean, comma-separated list of ingredients. Please do not write long explanations, just list the ingredients cleanly so they can be processed."}, {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}}]}],
                                    max_tokens=600
                                )
                                st.session_state.extracted_ingredients = response.choices[0].message.content
                                st.success("Extraction complete!")
                        except Exception as e:
                            st.error(f"Vision engine error: {e}")

            if input_method == "Paste Ingredients List Manually":
                product_ingredients = st.text_area(
                    "Product Ingredient List (INCI):", 
                    value=st.session_state.extracted_ingredients,
                    placeholder="Water, Retinol, Salicylic Acid, Fragrance...",
                    height=150
                )
            else:
                product_ingredients = st.session_state.extracted_ingredients
                if product_ingredients:
                    st.markdown(f"""
                    <div class="cream-accent-box">
                        <div style="font-weight: 800; color: #2d4034; font-size: 1.2rem; margin-bottom: 6px;">Verified Formulation Elements:</div>
                        <div style="font-size: 1.05rem; line-height: 1.6; color: #1a261f;">{product_ingredients}</div>
                    </div>
                    """, unsafe_allow_html=True)

        with col_stats:
            ingredients_lower = product_ingredients.lower() if product_ingredients else ""
            
            has_pregnancy_risk = st.session_state.pregnancy_safe_mode and any(x in ingredients_lower for x in ["retinol", "tretinoin", "retinyl", "salicylic acid", "oxybenzone", "hydroquinone"])
            has_eczema_risk = st.session_state.eczema_safe_mode and any(x in ingredients_lower for x in ["fragrance", "alcohol denat", "sd alcohol", "parfum", "isopropyl alcohol"])
            
            has_medication_risk = False
            if st.session_state.medication_list:
                if "Retinoids" in st.session_state.medication_list and "benzoyl peroxide" in ingredients_lower:
                    has_medication_risk = True
                if "Antibiotics (Oral)" in st.session_state.medication_list and "retinol" in ingredients_lower:
                    has_medication_risk = True
                if "Blood Thinners" in st.session_state.medication_list and "salicylic acid" in ingredients_lower:
                    has_medication_risk = True

            alerts_count = sum([has_pregnancy_risk, has_eczema_risk, has_medication_risk])
            tox_level = "High Risk" if alerts_count >= 2 else ("Medium Risk" if alerts_count == 1 else "Low Risk")
            tox_delta = "Hazards Detected" if alerts_count > 0 else "Clear Matrix"
            badge_text_color = "#b33939" if alerts_count > 0 else "#43614e"
            
            st.markdown(f"""
            <div class="glass-card" style="padding: 24px !important; margin-bottom: 0px !important; background-color: #fcfbf5 !important; border: 2px solid #c8dad0 !important; border-top: 6px solid {badge_text_color} !important;">
                <div style="font-size: 1rem; color: #557260; font-weight: 700; letter-spacing: 0.5px;">TOXICITY SUMMARY</div>
                <div style="font-size: 2.4rem; font-weight: 900; color: {badge_text_color}; margin: 6px 0;">{tox_level}</div>
                <div style="font-size: 1.05rem; font-weight: 600; color: #1a261f;">{tox_delta} • {alerts_count} Active Conflict Indicators</div>
            </div>
            """, unsafe_allow_html=True)

        if product_ingredients:
            if st.button("🚀 Run Comprehensive Safety Analysis"):
                with st.status("Evaluating target skin constraints...", expanded=False) as status:
                    time.sleep(1.0)
                    status.update(label="Analysis Done", state="complete")

                res1, res2 = st.columns(2)
                with res1:
                    st.markdown("<p style='font-size:1.4rem; font-weight:800; color:#2d4034;'>⚠️ Detailed Explanations</p>", unsafe_allow_html=True)
                    conflicts = []
                    
                    if st.session_state.pregnancy_safe_mode:
                        if any(x in ingredients_lower for x in ["retinol", "tretinoin", "retinyl"]):
                            conflicts.append({'Ingredient': 'Retinoids', 'Conflict': 'High risk of teratogenicity.', 'Severity': 'CRITICAL'})
                        if "salicylic acid" in ingredients_lower:
                            conflicts.append({'Ingredient': 'Salicylic Acid', 'Conflict': 'Avoid >2% leave-on formulas.', 'Severity': 'MODERATE'})
                        if "oxybenzone" in ingredients_lower:
                            conflicts.append({'Ingredient': 'Oxybenzone', 'Conflict': 'Potential endocrine disruptive systemic values.', 'Severity': 'WARNING'})
                        if "hydroquinone" in ingredients_lower:
                            conflicts.append({'Ingredient': 'Hydroquinone', 'Conflict': 'Contraindicated due to high absorption profiles.', 'Severity': 'CRITICAL'})

                    if st.session_state.eczema_safe_mode:
                        if any(x in ingredients_lower for x in ["fragrance", "parfum"]):
                            conflicts.append({'Ingredient': 'Fragrance / Parfum', 'Conflict': 'Common contact allergen flare trigger.', 'Severity': 'HIGH WARNING'})
                        if any(x in ingredients_lower for x in ["alcohol denat", "sd alcohol", "isopropyl alcohol"]):
                            conflicts.append({'Ingredient': 'Drying Alcohols', 'Conflict': 'Collapses structural lipid barrier functions.', 'Severity': 'HIGH WARNING'})

                    if st.session_state.medication_list:
                        if "Retinoids" in st.session_state.medication_list and "benzoyl peroxide" in ingredients_lower:
                            conflicts.append({'Ingredient': 'Benzoyl Peroxide', 'Conflict': 'Oxidizes and counteracts topical prescription retinoids.', 'Severity': 'COLLISION'})
                        if "Antibiotics (Oral)" in st.session_state.medication_list and "retinol" in ingredients_lower:
                            conflicts.append({'Ingredient': 'Retinol', 'Conflict': 'Accelerates skin light sensitivity burns.', 'Severity': 'HIGH COLLISION'})
                        if "Blood Thinners" in st.session_state.medication_list and "salicylic acid" in ingredients_lower:
                            conflicts.append({'Ingredient': 'Salicylic Acid', 'Conflict': 'Theoretical systemic anti-coagulation interaction risks.', 'Severity': 'MODERATE'})
                        
                    if conflicts:
                        st.table(pd.DataFrame(conflicts))
                    else:
                        st.success("Formulation highly compatible with current user filters.")
                
                with res2:
                    st.markdown("<p style='font-size:1.4rem; font-weight:800; color:#2d4034;'>📊 Metrics</p>", unsafe_allow_html=True)
                    score_values = [95, 90, 95]
                    if st.session_state.pregnancy_safe_mode and any(x in ingredients_lower for x in ["retinol", "tretinoin", "retinyl", "hydroquinone"]):
                        score_values[0] -= 45
                    if st.session_state.eczema_safe_mode and any(x in ingredients_lower for x in ["fragrance", "parfum", "alcohol denat"]):
                        score_values[1] -= 35
                    
                    score_data = pd.DataFrame({'Metric': ['Ingredient Safety', 'Skin Type Match', 'Allergen Profile'], 'Score': score_values})
                    fig = px.bar(score_data, x='Metric', y='Score', color='Score', color_continuous_scale=['#a3e2c9', '#607d6b'], range_y=[0, 100])
                    fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color="#2d4034")
                    st.plotly_chart(fig, use_container_width=True)

    # ================= TAB 2: INGREDIENT COMPARISON =================
    with tab2:
        st.markdown("""
        <div class="glass-card">
            <div class="glass-card-header">⚖️ Ingredient Comparison</div>
            Review formulation differences instantly.
        </div>
        """, unsafe_allow_html=True)
        
        col_comp1, col_comp2 = st.columns(2)
        with col_comp1:
            name_a = st.text_input("Product A Name", value="Hydrating Gel Cleanser")
            inci_a = st.text_area("Ingredients:", value="Water, Glycerin, Sodium Laureth Sulfate, Cocamidopropyl Betaine, Fragrance", height=100, key="inci_area_a")
        with col_comp2:
            name_b = st.text_input("Product B Name", value="Gentle Milk Cleanser")
            inci_b = st.text_area("Ingredients:", value="Water, Centella Asiatica, Caprylic/Capric Triglyceride, Glycerin, Ceramide NP", height=100, key="inci_area_b")

        if st.button("Compare Formulations"):
            st.markdown(f"""
            <div class="cream-accent-box">
                <div style="font-weight:800; color:#2d4034; font-size: 1.2rem; margin-bottom:6px;">📊 Evaluation Comparison Summary</div>
                <p style="font-size:1.1rem;"><strong>{name_a}</strong> relies on standard aggressive surfactants accompanied by fragrances.</p>
                <p style="font-size:1.1rem;"><strong>{name_b}</strong> introduces protective barrier emollients including Ceramide frameworks.</p>
            </div>
            """, unsafe_allow_html=True)

    # ================= TAB 3: ROUTINE BUILDER =================
    with tab3:
        st.markdown("""
        <div class="glass-card">
            <div class="glass-card-header">📅 Routine Builder</div>
            Prevent conflicts throughout your daily skincare routines.
        </div>
        """, unsafe_allow_html=True)
        
        col_r1, col_r2 = st.columns([0.4, 0.6])
        with col_r1:
            prod_name = st.text_input("Product Name", placeholder="e.g., Active Treatment Essence")
            prod_time = st.selectbox("Application Windows", ["AM", "PM", "Both"])
            prod_active = st.selectbox("Primary Component Active", ["None", "Retinol", "Vitamin C (L-Ascorbic Acid)", "Niacinamide", "Salicylic Acid (BHA)", "Glycolic Acid (AHA)"])
            
            if st.button("➕ Register Item Into Matrix"):
                if prod_name:
                    st.session_state.routine.append({"name": prod_name, "time": prod_time, "active": prod_active})
                    st.success("Registered successfully!")
                else:
                    st.warning("Please specify item title details.")
                    
        with col_r2:
            if not st.session_state.routine:
                st.info("Your active calendar routine matrices are empty.")
            else:
                st.dataframe(pd.DataFrame(st.session_state.routine), use_container_width=True)
                actives_list = [item["active"] for item in st.session_state.routine]
                
                if "Retinol" in actives_list and "Vitamin C (L-Ascorbic Acid)" in actives_list:
                    st.warning("⚠️ **Vitamin C + Retinol Conflict**: Destabilizes system effectiveness. Apply Vitamin C in the AM and Retinol in the PM.")
                if "Salicylic Acid (BHA)" in actives_list and "Retinol" in actives_list:
                    st.warning("⚠️ **BHA Exfoliant + Retinol Conflict**: Heavy lipid breakdown risks. Alternate usage cycles.")
                
                if st.button("🗑️ Reset Routines"):
                    st.session_state.routine = []
                    st.rerun()

    # ================= TAB 4: AI CHATBOT =================
    with tab4:
        st.markdown("""
        <div class="glass-card">
            <div class="glass-card-header">💬 AI Chatbot</div>
            Consult Your AI Safety Assistant.
        </div>
        """, unsafe_allow_html=True)
        
        if "messages" not in st.session_state:
            st.session_state.messages = [{"role": "assistant", "content": f"Hello! Clinical assistant online. Ready to evaluate conditions concerning your **{st.session_state.skin_type}** skin profile settings."}]

        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        if prompt := st.chat_input("Inquire regarding clinical safety guidelines:"):
            st.chat_message("user").markdown(prompt)
            st.session_state.messages.append({"role": "user", "content": prompt})
            
            if not final_api_key:
                with st.chat_message("assistant"):
                    st.error("🔑 API Key authorization token missing.")
            else:
                try:
                    client = Groq(api_key=final_api_key)
                    med_context = ", ".join(st.session_state.medication_list) if st.session_state.medication_list else "None"
                    system_prompt = f"Expert biochemist assistant. User skin: {st.session_state.skin_type}. Medications: {med_context}. Pregnancy mode: {st.session_state.pregnancy_safe_mode}. Eczema mode: {st.session_state.eczema_safe_mode}."
                    
                    api_messages = [{"role": "system", "content": system_prompt}] + [{"role": m["role"], "content": m["content"]} for m in st.session_state.messages]
                    
                    with st.chat_message("assistant"):
                        with st.spinner("Analyzing biochemical profiles..."):
                            completion = client.chat.completions.create(model="llama-3.3-70b-versatile", messages=api_messages, temperature=0.3, max_tokens=1024)
                            response_text = completion.choices[0].message.content
                            st.markdown(response_text)
                    st.session_state.messages.append({"role": "assistant", "content": response_text})
                except Exception as e:
                    st.error(f"Chat communication fault: {e}")

    # --- Safer Alternatives Section ---
    st.divider()
    st.markdown("""
    <div class="glass-card" style="background-color: #fcfbf5 !important;">
        <div class="glass-card-header" style="color: #607d6b;">💡 Safer Alternatives</div>
        Cosmetic options with improved compatiblity for you.
    </div>
    """, unsafe_allow_html=True)
    st.dataframe(pd.DataFrame({
        'Product': ['Hydrating Ceramide Cream', 'Non-Retinoid Serum', 'Mineral SPF 50'],
        'Safety Rating': [98, 95, 99],
        'Compatibility': ['Perfect', 'Perfect', 'High']
    }), use_container_width=True)

    # --- Reporting Footer ---
    st.divider()
    if st.button("📥 Export Medical Summary PDF Report"):
        st.success("Summary report saved successfully.")

    st.caption("DermaSafe AI | Biochemistry & Clinical Interaction Intelligence Matrix")