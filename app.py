import streamlit as st
import os
import json

# ==================================================
# PAGE CONFIG
# ==================================================
st.set_page_config(
    page_title="PHISH-X | Cyber × Quantum Security",
    page_icon="🛡️",
    layout="wide"
)

# ==================================================
# OPTIONAL OPENAI
# ==================================================
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except Exception:
    OPENAI_AVAILABLE = False

OPENAI_KEY = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=OPENAI_KEY) if OPENAI_AVAILABLE and OPENAI_KEY else None

# ==================================================
# SESSION STATE INITIALIZATION
# ==================================================
DEFAULT_ANALYSIS = {
    "severity": "Unknown",
    "confidence": 0,
    "attack_vectors": [],
    "red_flags": [],
    "psychology": [],
    "defense": []
}

defaults = {
    "theme": "dark",
    "ai_mode": "LLM (OpenAI)" if client else "Lite (Offline)",
    "target_profile": "Student",
    "difficulty": 1,
    "generated_email": "",
    "email_generated": False,
    "analysis_done": False,
    "analysis_result": DEFAULT_ANALYSIS.copy()
}

for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ==================================================
# UI HELPERS
# ==================================================
def severity_badge(severity):
    colors = {
        "High": "#EF4444",
        "Medium": "#F59E0B",
        "Low": "#22C55E",
        "Unknown": "#6B7280"
    }
    color = colors.get(severity, "#6B7280")

    st.markdown(
        f"""
        <div style="
            display:inline-block;
            padding:6px 14px;
            border-radius:999px;
            background:{color};
            color:white;
            font-weight:600;
            margin-bottom:10px;">
            {severity} Risk
        </div>
        """,
        unsafe_allow_html=True
    )


def apply_theme():
    dark = st.session_state.theme == "dark"
    bg = "#0B0F1A" if dark else "#F9FAFB"
    card = "#111827" if dark else "#FFFFFF"
    text = "#E5E7EB" if dark else "#111827"
    accent = "#7C3AED" if dark else "#4F46E5"

    st.markdown(
        f"""
        <style>
        html, body {{ background:{bg}; color:{text}; }}
        .card {{ background:{card}; padding:1.5rem; border-radius:14px; margin-bottom:1.5rem; }}
        .terminal {{ background:#020617; padding:1.2rem; border-radius:12px; font-family:monospace; color:#E5E7EB; }}
        .primary button {{
            background: linear-gradient(135deg, {accent}, #22D3EE);
            color:white; font-weight:600; border-radius:10px;
        }}
        </style>
        """,
        unsafe_allow_html=True
    )

apply_theme()

# ==================================================
# LITE MODE LOGIC
# ==================================================
def lite_generate_email(profile, difficulty):
    subjects = {
        1: "Verify your account",
        2: "Security Alert: Action Required",
        3: "Unusual Sign-in Attempt Detected"
    }
    tones = {
        1: "simple and obvious",
        2: "moderately convincing",
        3: "professional and subtle"
    }

    return (
        f"FROM: security@secure-alerts.io\n"
        f"SUBJECT: {subjects[difficulty]}\n\n"
        f"Dear {profile},\n\n"
        f"We detected activity that requires your attention. "
        f"This message is designed to appear {tones[difficulty]}.\n\n"
        f"Please review your account to ensure continued access.\n\n"
        f"Security Team"
    )


def lite_analyze_email(email_text, difficulty):
    email = email_text.lower()
    red_flags, psychology, defense, vectors = [], [], [], []
    risk = 0

    # -------------------------------
    # Keyword-based risk signals
    # -------------------------------
    if any(x in email for x in ["urgent", "immediately", "within 24"]):
        red_flags.append("Artificial urgency")
        psychology.append("Time pressure manipulation")
        vectors.append("Urgency")
        risk += 3

    if "verify" in email or "confirm" in email:
        red_flags.append("Credential verification request")
        psychology.append("Trust exploitation")
        vectors.append("Credential Harvesting")
        risk += 3

    if "suspension" in email or "limited access" in email:
        red_flags.append("Fear-based threat")
        psychology.append("Fear induction")
        vectors.append("Fear Coercion")
        risk += 2

    if "click" in email or "link" in email:
        red_flags.append("Unsafe link interaction")
        defense.append("Do not click links")
        vectors.append("Malicious Link")
        risk += 3

    # -------------------------------
    # Difficulty-based risk weighting
    # -------------------------------
    if difficulty == 3:        # Advanced
        risk += 3
    elif difficulty == 2:      # Intermediate
        risk += 1

    # -------------------------------
    # Final scoring
    # -------------------------------
    severity = "High" if risk >= 7 else "Medium" if risk >= 4 else "Low"
    confidence = max(20, min(100, int((risk / 10) * 100)))

    if severity == "High":
        defense += ["Do not interact", "Report immediately"]
    elif severity == "Medium":
        defense += ["Verify via official channel"]
    else:
        defense += ["Stay cautious"]

    defense.append("Use official apps or bookmarked sites")

    return {
        "severity": severity,
        "confidence": confidence,
        "attack_vectors": list(set(vectors)),
        "red_flags": red_flags,
        "psychology": psychology,
        "defense": list(dict.fromkeys(defense))
    }


# ==================================================
# LLM MODE LOGIC
# ==================================================
def llm_generate_email(profile):
    prompt = f"""
Generate a realistic phishing email for training.
Target profile: {profile}
No real companies. Use subtle manipulation.
"""
    res = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7
    )
    return res.choices[0].message.content.strip()


def llm_analyze_email(email):
    prompt = f"""
Analyze this email and return JSON with:
severity, confidence, red_flags, psychology, defense.
Email:
{email}
"""
    res = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.4
    )
    data = json.loads(res.choices[0].message.content)
    return {**DEFAULT_ANALYSIS, **data}

# ==================================================
# HEADER
# ==================================================
c1, c2, c3 = st.columns([0.7, 0.15, 0.15])
with c1:
    st.markdown("<h1>PHISH-X</h1><p>Cybersecurity Awareness Simulator</p>", unsafe_allow_html=True)
with c2:
    st.markdown(f"**Mode:** `{st.session_state.ai_mode}`")
with c3:
    if st.button("🌙 / ☀️"):
        st.session_state.theme = "light" if st.session_state.theme == "dark" else "dark"
        st.rerun()

st.markdown("---")

# ==================================================
# CONTROLS
# ==================================================
difficulty_label = st.select_slider(
    "Phishing Difficulty",
    options=["Beginner", "Intermediate", "Advanced"],
    value=["Beginner", "Intermediate", "Advanced"][st.session_state.difficulty - 1]
)

difficulty_map = {"Beginner": 1, "Intermediate": 2, "Advanced": 3}
st.session_state.difficulty = difficulty_map[difficulty_label]

profiles = ["Student", "Corporate Employee", "Bank Customer"]
st.session_state.target_profile = st.radio(
    "Target Profile",
    profiles,
    index=profiles.index(st.session_state.target_profile),
    horizontal=True
)

# ==================================================
# SIMULATION
# ==================================================
st.markdown("<div class='primary'>", unsafe_allow_html=True)
simulate = st.button("SIMULATE PHISHING ATTACK", use_container_width=True)
st.markdown("</div>", unsafe_allow_html=True)

if simulate:
    st.session_state.analysis_done = False
    st.session_state.analysis_result = DEFAULT_ANALYSIS.copy()

    if client:
        st.session_state.generated_email = llm_generate_email(st.session_state.target_profile)
    else:
        st.session_state.generated_email = lite_generate_email(
            st.session_state.target_profile,
            st.session_state.difficulty
        )

    st.session_state.email_generated = True

# ==================================================
# EMAIL DISPLAY
# ==================================================
if st.session_state.email_generated:
    st.markdown("<div class='card'><h3>Generated Phishing Email</h3></div>", unsafe_allow_html=True)
    st.markdown(
        f"<div class='terminal'>{st.session_state.generated_email.replace(chr(10), '<br>')}</div>",
        unsafe_allow_html=True
    )

    st.markdown("<div class='primary'>", unsafe_allow_html=True)
    analyze = st.button("ANALYZE EMAIL", use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

    if analyze:
        if client:
            st.session_state.analysis_result = llm_analyze_email(
            st.session_state.generated_email
        )
    else:
        st.session_state.analysis_result = lite_analyze_email(
            st.session_state.generated_email,
            st.session_state.difficulty
        )

    st.session_state.analysis_done = True


# ==================================================
# ANALYSIS DISPLAY
# ==================================================
if st.session_state.analysis_done:
    a = st.session_state.analysis_result
    severity = a.get("severity", "Unknown")
    confidence = a.get("confidence", 0)

    severity_badge(severity)

    st.markdown(f"### 🔍 Detection Confidence: **{confidence}%**")
    st.progress(confidence / 100)
    st.caption("Model confidence based on detected risk patterns")

    st.markdown("### ⏱️ Attack Timeline (If User Clicks)")
    timeline = (
        ["Credentials stolen", "Account hijacked", "Data misuse"]
        if severity == "High"
        else ["Suspicious redirect", "User notices issue"]
        if severity == "Medium"
        else ["No major impact"]
    )

    for i, step in enumerate(timeline, 1):
        st.markdown(
            f"""
            <div class="card">
                <strong>Step {i}:</strong> {step}
            </div>
            """,
            unsafe_allow_html=True
        )

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("### 🔴 Red Flags")
        for x in a.get("red_flags", []):
            st.markdown(f"- {x}")

    with c2:
        st.markdown("### 🧠 Psychology Used")
        for x in a.get("psychology", []):
            st.markdown(f"- {x}")

    with c3:
        st.markdown("### 🛡 Defensive Actions")
        for x in a.get("defense", []):
            st.markdown(f"- {x}")

    if a.get("psychology"):
        st.info(
            f"Why this works: attackers exploit **{a['psychology'][0].lower()}** to bypass rational judgment."
        )

# ==================================================
# DISCLAIMER
# ==================================================
st.markdown(
    """
    <hr>
    <small style="color:gray;">
    ⚠️ This is a cybersecurity awareness simulator. All emails are fictional and generated for training purposes only.
    </small>
    """,
    unsafe_allow_html=True
)
