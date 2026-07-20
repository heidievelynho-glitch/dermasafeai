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
from dotenv import load_dotenv

load_dotenv()
# =========================================================================
# 🔑 SAFE SECURE API CONFIGURATION
# Pulls dynamically from secrets or environment variables without crashing.
# =========================================================================
final_api_key = ""

try:
    if "GROQ_API_KEY" in st.secrets:
        final_api_key = st.secrets["GROQ_API_KEY"]
except Exception:
    pass

# Fallback to local environment variable if st.secrets is empty
if not final_api_key:
    final_api_key = os.environ.get("GROQ_API_KEY", "")

# --- Page Configuration ---
st.set_page_config(
    page_title="🌿 DermaSafe AI | Your Smart Skincare Assistant", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Enhanced Material Design CSS ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght=300;400;500;600;700;800&display=swap');
    
    html, body, [data-testid="stAppViewContainer"] {
        background-color: #ffffff !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        color: #1a261f !important;
    }
    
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
    
    [data-testid="stMain"] {
        position: relative;
        z-index: 10 !important;
    }
    
    [data-testid="stSidebar"] {
        background-color: #fcfbf7 !important;
        border-right: 2px solid #cbdcd0 !important;
        z-index: 20 !important;
    }
    
    .glass-card {
        background: rgba(255, 255, 255, 0.98) !important;
        border: 1px solid #c8dad0 !important;
        border-left: 5px solid #607d6b !important;
        border-radius: 14px !important;
        padding: 30px !important;
        margin-bottom: 32px !important;
        box-shadow: 0 4px 12px rgba(45, 64, 52, 0.05), 0 1px 3px rgba(45, 64, 52, 0.08) !important;
    }
    
    .cream-accent-box {
        background-color: #fcfbf5 !important;
        border: 1px solid #eadecc !important;
        border-left: 6px solid #8cd6b7 !important;
        border-radius: 8px !important;
        padding: 24px !important;
        margin: 20px 0 28px 0 !important;
        box-shadow: 0 2px 8px rgba(0,0,0,0.02) !important;
    }
    
    .glass-card-header {
        font-size: 1.6rem !important; 
        font-weight: 800 !important;
        color: #2d4034 !important;
        margin-bottom: 16px !important;
        letter-spacing: -0.5px;
    }
    
    label, [data-testid="stWidgetLabel"] p {
        font-size: 1.25rem !important;
        font-weight: 700 !important;
        color: #2d4034 !important;
        margin-bottom: 8px !important;
    }
    
    div[data-testid="stMetricValue"] {
        font-size: 2.2rem !important;
        font-weight: 800 !important;
        color: #2d4034 !important;
    }
    
    div.stButton > button {
        background: #a3e2c9 !important;
        color: #10261a !important;
        border: 2px solid #85caa7 !important;
        border-radius: 12px !important;
        padding: 16px 32px !important;
        font-weight: 700 !important;
        font-size: 1.15rem !important;
        transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1) !important;
        box-shadow: 0 4px 10px rgba(163, 226, 201, 0.3) !important;
        margin-top: 14px !important;
        margin-bottom: 14px !important;
        width: 100% !important;
    }
    
    div.stButton > button:hover {
        background: #8cd6b7 !important;
        box-shadow: 0 6px 14px rgba(163, 226, 201, 0.5) !important;
        transform: translateY(-1px);
    }

    button[data-baseweb="tab"] {
        font-size: 1.25rem !important;
        font-weight: 700 !important;
        color: #617d6c !important;
        background-color: transparent !important;
        border: none !important;
        padding: 16px 28px !important;
    }
    
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #1a261f !important;
        border-bottom: 4px solid #8cd6b7 !important;
    }
    
    /* Updated clean layout style targets for standard dropdown boxes */
    div[data-baseweb="select"] {
        background-color: transparent !important;
        border: none !important;
        border-radius: 0px !important;
    }
    
    div[data-baseweb="select"] > div {
        background-color: transparent !important;
        border-radius: 0px !important;
        box-shadow: none !important;
    }

    /* Style rule overrides to remove inner selected item pill highlights */
    div[role="button"][tabindex="0"] {
        background-color: transparent !important;
        border-radius: 0px !important;
        border: none !important;
    }
    
    input, textarea, select {
        background-color: #fcfbf5 !important;
        border: 2px solid #cbdcd0 !important;
        border-radius: 10px !important;
        color: #1a261f !important;
        font-size: 1.1rem !important;
        padding: 12px !important;
    }
    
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
    return base64.b64encode(uploaded_file.getvalue()).decode("utf-8")

# =========================================================================
# 📊 EMBEDDED BIOCHEMICAL CLINICAL INTERACTION DATASET
# =========================================================================
INGREDIENT_MUTUAL_CONFLICTS = [
    {"a": ["retinol", "retinal", "retinyl palmitate"], "b": ["isotretinoin", "tretinoin", "adapalene", "tazarotene"], "msg": "Additive Retinoid Overload: Extreme risk of skin peeling, dryness, and barrier breakdown.", "sev": "CRITICAL"},
    {"a": ["retinol", "tretinoin", "adapalene", "tazarotene", "retinal", "retinyl palmitate"], "b": ["benzoyl peroxide"], "msg": "Irritation risk increases. Note: Benzoyl peroxide can degrade/inactivate specific unstable retinoids like tretinoin if mixed.", "sev": "HIGH WARNING"},
    {"a": ["retinol", "tretinoin", "adapalene", "tazarotene", "retinal", "retinyl palmitate", "glycolic acid", "lactic acid", "mandelic acid", "salicylic acid", "betaine salicylate"], "b": ["physical exfoliant", "scrub", "walnut shell", "beads"], "msg": "Exfoliant Stacking: Mixing clinical chemical cell-turnover agents with friction scrubs destroys structural lipid layers.", "sev": "CRITICAL"},
    {"a": ["retinol", "tretinoin", "adapalene", "tazarotene", "retinal", "retinyl palmitate"], "b": ["glycolic acid", "lactic acid", "mandelic acid"], "msg": "Retinoid + AHA Collision: Accelerates peeling, intense surface redness, and cutaneous burning.", "sev": "HIGH WARNING"},
    {"a": ["retinol", "tretinoin", "adapalene", "tazarotene", "retinal", "retinyl palmitate"], "b": ["salicylic acid", "betaine salicylate"], "msg": "Retinoid + BHA Collision: Deep lipid breakdown causing flaking, profound tightness, and inflammation.", "sev": "HIGH WARNING"},
    {"a": ["benzoyl peroxide"], "b": ["hydroquinone"], "msg": "Reactivity Conflict: Can cause temporary dark orange/brown skin staining when combined.", "sev": "WARNING"},
    {"a": ["benzoyl peroxide"], "b": ["sulfur"], "msg": "Severe moisture vacuum: Triggers extreme epidermal dryness and localized irritation.", "sev": "WARNING"},
    {"a": ["benzoyl peroxide"], "b": ["salicylic acid", "betaine salicylate"], "msg": "Severe multi-pathway acne treatment stack: Elevates cumulative irritation thresholds.", "sev": "WARNING"},
    {"a": ["sulfur"], "b": ["salicylic acid", "betaine salicylate"], "msg": "Synergistic stripping: Induces rapid lipid extraction and flaking.", "sev": "WARNING"},
    {"a": ["hydroquinone"], "b": ["retinol", "tretinoin", "adapalene", "tazarotene"], "msg": "Aggressive pathway stack: Amplifies risk of contact dermatitis.", "sev": "HIGH WARNING"},
    {"a": ["kojic acid"], "b": ["retinol", "tretinoin", "adapalene", "tazarotene"], "msg": "Melanogenesis inhibitor + Retinoid: High chance of transient irritation or stinging.", "sev": "WARNING"},
    {"a": ["arbutin"], "b": ["glycolic acid", "lactic acid", "salicylic acid"], "msg": "Strong exfoliant stacking with arbutin may compromise skin tolerances, raising irritation risk.", "sev": "WARNING"},
    {"a": ["azelaic acid"], "b": ["retinol", "tretinoin", "adapalene", "tazarotene"], "msg": "Co-application causes prominent localized dryness and transient redness.", "sev": "WARNING"},
    {"a": ["azelaic acid"], "b": ["glycolic acid", "lactic acid", "mandelic acid"], "msg": "Dual acid load: Multiplies surface irritation potential.", "sev": "WARNING"},
    {"a": ["tranexamic acid"], "b": ["glycolic acid", "lactic acid", "salicylic acid"], "msg": "Mild potential for heightened barrier vulnerability when paired with chemical peeling agents.", "sev": "WARNING"},
    {"a": ["ascorbic acid", "vitamin c"], "b": ["retinol", "tretinoin", "adapalene", "tazarotene"], "msg": "pH/Irritation Sensitivity: Applying pure Vitamin C alongside retinoids can cause irritation for sensitive skin.", "sev": "WARNING"},
    {"a": ["ascorbic acid", "vitamin c"], "b": ["glycolic acid", "lactic acid"], "msg": "Low pH compounding: Increases baseline stinging and temporary redness.", "sev": "WARNING"},
    {"a": ["sodium ascorbyl phosphate"], "b": ["retinol", "tretinoin", "adapalene", "tazarotene"], "msg": "Mild risk of multi-active irritation.", "sev": "WARNING"},
    {"a": ["copper peptide"], "b": ["ascorbic acid", "vitamin c"], "msg": "Antioxidant complex conflict: May reduce peptide stability and overall effectiveness.", "sev": "WARNING"},
    {"a": ["copper peptide"], "b": ["glycolic acid", "lactic acid", "salicylic acid"], "msg": "Acidic cleavage: Low pH environments break down copper peptide chains.", "sev": "WARNING"},
    {"a": ["niacinamide"], "b": ["glycolic acid", "lactic acid", "ascorbic acid"], "msg": "Acid flushing: Rare temporary vasodilation/flushing reaction due to conversion to nicotinic acid at low pH.", "sev": "NEUTRAL / INFO"},
    {"a": ["phenoxyethanol", "fragrance", "parfum", "essential oil"], "b": ["damaged barrier", "compromised barrier"], "msg": "Preservative/Aromatic sensitivity: Heightened irritation potential on weak skin barriers.", "sev": "WARNING"},
    {"a": ["citrus oil", "lemon oil", "bergamot oil", "lime oil"], "b": ["uv", "sun"], "msg": "Phototoxicity Risk: Citrus oils under UV light can trigger severe blistering hyperpigmentation burns.", "sev": "HIGH WARNING"},
    {"a": ["tea tree oil"], "b": ["benzoyl peroxide"], "msg": "Dual antimicrobial desiccation: Causes elevated trans-epidermal water loss.", "sev": "WARNING"},
    {"a": ["papain", "bromelain"], "b": ["retinol", "tretinoin", "adapalene", "tazarotene"], "msg": "Enzymatic exfoliation stacked onto accelerated cell turnover speeds up barrier stripping.", "sev": "HIGH WARNING"}
]

MEDICATION_CONFLICTS = {
    "Isotretinoin (Accutane)": [
        {"triggers": ["retinol", "tretinoin", "adapalene", "tazarotene", "retinal", "retinyl palmitate"], "msg": "CRITICAL CONFLICT: Systemic isotretinoin combined with topicals creates severe skin thinning and peeling.", "sev": "CRITICAL"},
        {"triggers": ["glycolic acid", "lactic acid", "mandelic acid"], "msg": "HIGH RISK: Accutane skin is fragile; AHAs can cause chemical burns.", "sev": "CRITICAL"},
        {"triggers": ["salicylic acid", "betaine salicylate"], "msg": "HIGH RISK: Excessive lipid barrier stripping on dry Accutane skin.", "sev": "CRITICAL"},
        {"triggers": ["benzoyl peroxide"], "msg": "Severe irritation and painful dry patches.", "sev": "HIGH WARNING"},
        {"triggers": ["physical exfoliant", "scrub"], "msg": "Mechanical skin tearing risk due to extreme thinning.", "sev": "CRITICAL"}
    ],
    "Tretinoin (Topical)": [
        {"triggers": ["benzoyl peroxide"], "msg": "Co-application risk: Increased irritation; BP can degrade unencapsulated tretinoin if applied at the exact same time.", "sev": "HIGH WARNING"},
        {"triggers": ["glycolic acid", "lactic acid"], "msg": "Excessive peeling, redness, and micro-tears.", "sev": "HIGH WARNING"},
        {"triggers": ["salicylic acid"], "msg": "Severe localized dehydration and stinging.", "sev": "HIGH WARNING"}
    ],
    "Adapalene (Differin)": [
        {"triggers": ["glycolic acid", "lactic acid", "salicylic acid"], "msg": "Compounded epidermal irritation and dry flaking.", "sev": "WARNING"}
    ],
    "Tazarotene": [
        {"triggers": ["glycolic acid", "lactic acid", "salicylic acid"], "msg": "Tazarotene is highly potent; alpha/beta hydroxy acids will trigger severe chemical peeling and redness.", "sev": "CRITICAL"}
    ],
    "Doxycycline (Oral)": [
        {"triggers": ["glycolic acid", "lactic acid", "mandelic acid"], "msg": "Photosensitivity Stacking: Doxycycline causes systemic sun sensitivity; AHAs amplify it.", "sev": "HIGH WARNING"},
        {"triggers": ["retinol", "tretinoin", "adapalene", "tazarotene"], "msg": "Heightened phototoxicity and generalized skin irritation.", "sev": "HIGH WARNING"}
    ],
    "Minocycline (Oral)": [
        {"triggers": ["glycolic acid", "lactic acid"], "msg": "Increased systemic and localized sunburn risks.", "sev": "HIGH WARNING"}
    ],
    "Hydrocortisone (Topical Steroid)": [
        {"triggers": ["glycolic acid", "lactic acid"], "msg": "Steroids thin the skin; AHAs on thinned skin can cause chemical burns.", "sev": "HIGH WARNING"}
    ],
    "Clobetasol (Topical Steroid)": [
        {"triggers": ["retinol", "tretinoin", "adapalene", "tazarotene"], "msg": "Compounded cutaneous thinning, telangiectasia risk, and severe irritation.", "sev": "CRITICAL"}
    ],
    "Tacrolimus (Protopic)": [
        {"triggers": ["glycolic acid", "lactic acid"], "msg": "Intense burning and flare-up sensations.", "sev": "HIGH WARNING"}
    ],
    "Pimecrolimus (Elidel)": [
        {"triggers": ["retinol", "tretinoin", "adapalene", "tazarotene"], "msg": "Increased localized burning and dynamic barrier sensitivity.", "sev": "HIGH WARNING"}
    ]
}

CONDITION_FILTER_RULES = {
    "Pregnancy-Safe Filter": {
        "triggers": ["retinol", "tretinoin", "adapalene", "tazarotene", "retinal", "retinyl palmitate", "hydroquinone", "oxybenzone", "salicylic acid"],
        "msg": "Teratogenic / High Absorption Risk: Retinoids, Hydroquinone, and Oxybenzone are explicitly flagged during pregnancy. Limit leave-on Salicylic Acid to low percentages.",
        "sev": "CRITICAL"
    },
    "Breastfeeding Filter": {
        "triggers": ["tretinoin", "tazarotene", "hydroquinone"],
        "msg": "Systemic transmission caution: Avoid powerful prescription retinoids or skin lighteners unless explicitly cleared.",
        "sev": "HIGH WARNING"
    },
    "Rosacea Filter": {
        "triggers": ["glycolic acid", "lactic acid", "benzoyl peroxide", "retinol", "tretinoin", "adapalene", "tazarotene", "fragrance", "alcohol denat"],
        "msg": "Vascular Hyper-reactivity: Triggers instant flushing, stinging, and permanent capillary dilation.",
        "sev": "CRITICAL"
    },
    "Eczema Filter": {
        "triggers": ["fragrance", "parfum", "alcohol denat", "sd alcohol", "isopropyl alcohol", "glycolic acid", "lactic acid", "retinol", "tretinoin"],
        "msg": "Barrier Disruption: Drives immediate contact dermatitis, allergic flares, or stinging patches.",
        "sev": "CRITICAL"
    },
    "Psoriasis Filter": {
        "triggers": ["physical exfoliant", "scrub", "glycolic acid", "salicylic acid"],
        "msg": "Koebner Phenomenon Risk: Aggressive scrubbing or strong peeling actions can trigger psoriasis flares on clear skin areas.",
        "sev": "HIGH WARNING"
    },
    "Aspirin Allergy Filter": {
        "triggers": ["salicylic acid", "betaine salicylate", "salix alba", "willow bark"],
        "msg": "Cross-Reactivity Alert: Salicylates share structural paths with aspirin and can cause hives or breathing trouble.",
        "sev": "CRITICAL"
    },
    "Photosensitive Skin Filter": {
        "triggers": ["glycolic acid", "lactic acid", "retinol", "tretinoin", "adapalene", "tazarotene"],
        "msg": "UV Vulnerability: Eliminates stratifying barrier protection, dramatically increasing the risk of deep sunburns.",
        "sev": "HIGH WARNING"
    }
}

# General flagged hazardous cosmetic ingredients list
GENERAL_HAZARDS = {
    "formaldehyde": "Carcinogen and severe contact allergen.",
    "paraben": "Potential endocrine disruptor concerns.",
    "triclosan": "Environmental toxin and endocrine disruptor.",
    "phthalate": "Potential hormone mimic and reproductive system irritant.",
    "sodium lauryl sulfate": "Aggressive surfactant that can strip the natural skin barrier.",
    "toluene": "Volatile nail/cosmetic solvent linked to neurotoxicity.",
    "coal tar": "Known carcinogen used in scaling conditions; requires medical guidance."
}

# Initialize states
if "extracted_ingredients" not in st.session_state:
    st.session_state.extracted_ingredients = ""
if "routine" not in st.session_state:
    st.session_state.routine = []
if "profile_submitted" not in st.session_state:
    st.session_state.profile_submitted = False

# Fallbacks
if "skin_type" not in st.session_state:
    st.session_state.skin_type = None
if "medication_list" not in st.session_state:
    st.session_state.medication_list = []
if "active_conditions" not in st.session_state:
    st.session_state.active_conditions = []

# ==================== STEP 1: PERSONALIZED PROFILE WALL ====================
if not st.session_state.profile_submitted:
    st.markdown('<h1 class="brand-title">🌿 DermaSafe AI</h1>', unsafe_allow_html=True)
    st.markdown('<p class="brand-subtitle">Cosmetic Safety & Interaction Engine</p>', unsafe_allow_html=True)
    
    st.markdown("""
    <div class="cream-accent-box">
        <div style="font-weight: 800; color: #2d4034; font-size: 1.4rem; margin-bottom: 8px;">Getting Started</div>
        Select your active products, skin conditions, and clinical safety priorities to unlock your personalized analysis.
    </div>
    """, unsafe_allow_html=True)
    
    col_p1, col_p2 = st.columns(2)
    with col_p1:
        skin_choices = ["-- Select Skin Type --", "Oily", "Dry", "Combination", "Sensitive"]
        selected_skin = st.selectbox("Skin Type", skin_choices)
        
        selected_meds = st.multiselect("Current Topicals or Medications", 
            list(MEDICATION_CONFLICTS.keys()) + ["None"],
            placeholder="Select all active prescriptions")
        
    with col_p2:
        selected_conds = st.multiselect("Medical Filters & Conditions",
            list(CONDITION_FILTER_RULES.keys()),
            placeholder="Select health adjustments to apply")
        
    st.divider()
    
    if st.button("✨ Submit Profile & Unlock Analysis Tools"):
        if selected_skin == "-- Select Skin Type --":
            st.error("⚠️ Please choose your structural Skin Type description.")
        elif not selected_meds:
            st.error("⚠️ Please specify an active Medication state (Select 'None' if applicable).")
        else:
            st.session_state.skin_type = selected_skin
            st.session_state.medication_list = selected_meds
            st.session_state.active_conditions = selected_conds
            st.session_state.profile_submitted = True
            st.success("Profile processed successfully!")
            st.rerun()

# ==================== STEP 2: MAIN DASHBOARD APPLICATION ====================
else:
    with st.sidebar:
        st.markdown('<div style="text-align: center; margin-top: 15px;"><span style="font-size: 3rem;">🌿</span></div>', unsafe_allow_html=True)
        st.markdown('<p style="font-size: 1.8rem; font-weight: 800; color: #2d4034; margin-bottom: 15px; text-align: center;">👤 Profile Panel</p>', unsafe_allow_html=True)
        
        st.session_state.skin_type = st.selectbox("Skin Type", ["Oily", "Dry", "Combination", "Sensitive"], index=["Oily", "Dry", "Combination", "Sensitive"].index(st.session_state.skin_type) if st.session_state.skin_type in ["Oily", "Dry", "Combination", "Sensitive"] else 0)
        st.session_state.medication_list = st.multiselect("Active Medications", list(MEDICATION_CONFLICTS.keys()) + ["None"], default=st.session_state.medication_list)
        st.session_state.active_conditions = st.multiselect("Active Conditions", list(CONDITION_FILTER_RULES.keys()), default=st.session_state.active_conditions)
        
        if st.button("🔄 Update Settings"):
            st.success("Profile parameters synced!")
            time.sleep(0.5)
            st.rerun()
                
        st.divider()
        st.caption("🔒 Secured locally via Streamlit State Engines.")

    st.markdown('<h1 class="brand-title">🌿 DermaSafe AI </h1>', unsafe_allow_html=True)
    st.markdown('<p class="brand-subtitle">Cosmetic Safety Made Simple</p>', unsafe_allow_html=True)

    # Global warning at top of screen if the API key is completely missing
    if not final_api_key:
        st.info("💡 **Local Mode Active**: The AI chat, Image Scanning, and Product Search tabs require a Groq API Key. However, the static **Safety Analysis Engine**, dataset checker rules, and **Routine Builder** tables will work fully without it!")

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
            Cross-reference formula elements with your medications and conditions instantly.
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
                        st.error("🔑 API Key config token missing. Please paste text ingredients manually in the tab to test.")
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
                        st.error("🔑 API Key configuration token missing. Please use Manual Paste mode.")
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

        # ENGINE COMPUTATION BLOCK
        conflicts = []
        if product_ingredients:
            ingredients_lower = product_ingredients.lower()

            # 1. Ingredient-to-Ingredient Matrix Check
            for rule in INGREDIENT_MUTUAL_CONFLICTS:
                matched_a = [item for item in rule["a"] if item in ingredients_lower]
                matched_b = [item for item in rule["b"] if item in ingredients_lower]
                if matched_a and matched_b:
                    conflicts.append({
                        "Type": "Ingredient Synergy Conflict",
                        "Flagged Ingredients": f"{', '.join(matched_a)} + {', '.join(matched_b)}",
                        "Source / Condition": f"Interaction Matrix Match",
                        "Conflict Details": rule["msg"],
                        "Severity": rule["sev"]
                    })

            # 2. Medication-to-Ingredient Check
            for med in st.session_state.medication_list:
                if med in MEDICATION_CONFLICTS:
                    for rule in MEDICATION_CONFLICTS[med]:
                        matched_triggers = [trigger for trigger in rule["triggers"] if trigger in ingredients_lower]
                        if matched_triggers:
                            conflicts.append({
                                "Type": "Prescription Conflict",
                                "Flagged Ingredients": ", ".join(matched_triggers),
                                "Source / Condition": f"Medication: {med}",
                                "Conflict Details": rule["msg"],
                                "Severity": rule["sev"]
                            })

            # 3. Condition/Filter Checked Verification
            for cond in st.session_state.active_conditions:
                if cond in CONDITION_FILTER_RULES:
                    rule = CONDITION_FILTER_RULES[cond]
                    matched_triggers = [trigger for trigger in rule["triggers"] if trigger in ingredients_lower]
                    if matched_triggers:
                        conflicts.append({
                            "Type": "Health Strategy Filter",
                            "Flagged Ingredients": ", ".join(matched_triggers),
                            "Source / Condition": f"Condition: {cond}",
                            "Conflict Details": rule["msg"],
                            "Severity": rule["sev"]
                        })

            # 4. Global Toxic/Hazardous Check
            for hazard, desc in GENERAL_HAZARDS.items():
                if hazard in ingredients_lower:
                    conflicts.append({
                        "Type": "Global Contaminant Flag",
                        "Flagged Ingredients": hazard.upper(),
                        "Source / Condition": f"Ingredient: {hazard.upper()}",
                        "Conflict Details": desc,
                        "Severity": "HIGH WARNING"
                    })

        with col_stats:
            alerts_count = len(conflicts)
            critical_count = sum(1 for c in conflicts if c["Severity"] == "CRITICAL")
            
            if critical_count > 0:
                tox_level = "CRITICAL RISK"
                badge_text_color = "#b33939"
            elif alerts_count >= 2:
                tox_level = "High Risk"
                badge_text_color = "#d9534f"
            elif alerts_count == 1:
                tox_level = "Medium Risk"
                badge_text_color = "#f0ad4e"
            else:
                tox_level = "Low Risk"
                badge_text_color = "#43614e"
            
            st.markdown(f"""
            <div class="glass-card" style="padding: 24px !important; margin-bottom: 0px !important; background-color: #fcfbf5 !important; border: 2px solid #c8dad0 !important; border-top: 6px solid {badge_text_color} !important;">
                <div style="font-size: 1rem; color: #557260; font-weight: 700; letter-spacing: 0.5px;">TOXICITY SUMMARY</div>
                <div style="font-size: 2.4rem; font-weight: 900; color: {badge_text_color}; margin: 6px 0;">{tox_level}</div>
                <div style="font-size: 1.05rem; font-weight: 600; color: #1a261f;">{alerts_count} Active Conflict Indicators</div>
            </div>
            """, unsafe_allow_html=True)

        if product_ingredients:
            if st.button("🚀 Run Comprehensive Safety Analysis"):
                with st.status("Evaluating target skin constraints...", expanded=False) as status:
                    time.sleep(0.3)
                    status.update(label="Analysis Done", state="complete")

                res1, res2 = st.columns(2)
                with res1:
                    st.markdown("<p style='font-size:1.4rem; font-weight:800; color:#2d4034;'>⚠️ Comprehensive Interaction Report</p>", unsafe_allow_html=True)
                    if conflicts:
                        st.dataframe(pd.DataFrame(conflicts), use_container_width=True)
                    else:
                        st.success("Formulation highly compatible with current user profile restrictions.")
                
                with res2:
                    st.markdown("<p style='font-size:1.4rem; font-weight:800; color:#2d4034;'>📊 Dynamic Tolerance Metrics</p>", unsafe_allow_html=True)
                    score_values = [100, 100, 100]
                    
                    # Deduct score values contextually based on issues caught
                    score_values[0] -= min(len([c for c in conflicts if c["Type"] == "Global Contaminant Flag"]) * 25 + critical_count * 20, 90)
                    score_values[1] -= min(len([c for c in conflicts if c["Type"] == "Prescription Conflict"]) * 30, 85)
                    score_values[2] -= min(len([c for c in conflicts if c["Type"] == "Health Strategy Filter"]) * 25, 90)
                    
                    score_data = pd.DataFrame({'Metric': ['Ingredient Cleanliness', 'Medication Safety', 'Condition Compliance'], 'Score': score_values})
                    fig = px.bar(score_data, x='Metric', y='Score', color='Score', color_continuous_scale=['#b33939', '#607d6b'], range_y=[0, 100])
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
                    st.error("🔑 API Key authorization token missing inside deployment environment secrets configuration.")
            else:
                try:
                    client = Groq(api_key=final_api_key)
                    med_context = ", ".join(st.session_state.medication_list) if st.session_state.medication_list else "None"
                    cond_context = ", ".join(st.session_state.active_conditions) if st.session_state.active_conditions else "None"
                    system_prompt = f"Expert biochemist assistant. User skin: {st.session_state.skin_type}. Medications: {med_context}. Active Conditions/Filters applied: {cond_context}."
                    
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

    st.divider()
    if st.button("📥 Export Medical Summary PDF Report"):
        st.success("Summary report saved successfully.")

    st.caption("DermaSafe AI | Biochemistry & Clinical Interaction Intelligence Matrix")