import base64
import io
import json
import urllib.parse
from datetime import date, datetime, timedelta

import pandas as pd
import streamlit as st
from PIL import Image, ImageDraw
from streamlit_drawable_canvas import st_canvas

from database import (
    create_booking,
    fetch_all_appointments,
    init_db,
    update_appointment_session,
)

# -----------------------------------------------------------------------------
# PAGE CONFIG & PWA HEAD INJECTION
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Petite Paws Dental | In-Home Cosmetic Dog Teeth Cleaning",
    page_icon="🐾",
    layout="wide",
    initial_sidebar_state="collapsed",
)

init_db()

# -----------------------------------------------------------------------------
# BRAND DESIGN SYSTEM & CUSTOM CSS
# -----------------------------------------------------------------------------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fredoka:wght@500;600;700&family=Inter:wght@400;500;600;700&display=swap');

:root {
    --magenta: #E91E63;
    --magenta-dark: #C2185B;
    --blush: #FFF5F8;
    --sky: #0EA5E9;
    --sky-soft: #E0F2FE;
    --ink: #1E293B;
    --slate: #64748B;
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    color: var(--ink);
}

h1, h2, h3, .brand-title {
    font-family: 'Fredoka', sans-serif !important;
    letter-spacing: -0.01em;
}

/* Hide default Streamlit clutter for clean app feel */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header[data-testid="stHeader"] {background: transparent;}

/* Hero Banner */
.hero-card {
    background: linear-gradient(135deg, #FFF5F8 0%, #FFFFFF 55%, #E0F2FE 100%);
    border: 2px solid #FCE7F3;
    border-radius: 24px;
    padding: 2.2rem 2rem;
    box-shadow: 0 12px 32px rgba(233, 30, 99, 0.08);
    margin-bottom: 1.5rem;
}

.hero-badge {
    display: inline-block;
    background: #E91E63;
    color: #FFFFFF;
    font-weight: 700;
    font-size: 0.78rem;
    padding: 0.35rem 0.9rem;
    border-radius: 999px;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    margin-bottom: 0.85rem;
}

.hero-headline {
    font-family: 'Fredoka', sans-serif;
    font-size: clamp(1.9rem, 3.6vw, 2.85rem);
    font-weight: 700;
    line-height: 1.15;
    color: #1E293B;
    margin-bottom: 0.75rem;
}

.hero-headline span {
    color: #E91E63;
}

.hero-sub {
    font-size: 1.05rem;
    color: #475569;
    max-width: 680px;
    line-height: 1.6;
    margin-bottom: 1.25rem;
}

.trust-strip {
    display: flex;
    flex-wrap: wrap;
    gap: 0.6rem;
    margin-top: 0.75rem;
}

.trust-pill {
    background: #FFFFFF;
    border: 1.5px solid #BAE6FD;
    color: #0369A1;
    font-weight: 600;
    font-size: 0.82rem;
    padding: 0.4rem 0.85rem;
    border-radius: 999px;
    box-shadow: 0 2px 6px rgba(14, 165, 233, 0.08);
}

/* Feature & Package Cards */
.boutique-card {
    background: #FFFFFF;
    border: 1.5px solid #FBCFE8;
    border-radius: 20px;
    padding: 1.4rem;
    height: 100%;
    box-shadow: 0 6px 18px rgba(30, 41, 59, 0.04);
    transition: transform 0.15s ease, box-shadow 0.15s ease;
}

.boutique-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 10px 24px rgba(233, 30, 99, 0.10);
}

.price-tag {
    font-family: 'Fredoka', sans-serif;
    font-size: 1.85rem;
    font-weight: 700;
    color: #E91E63;
    margin: 0.35rem 0;
}

/* Route Cards in Admin */
.route-card {
    background: #FFF5F8;
    border-left: 6px solid #E91E63;
    border-radius: 16px;
    padding: 1.2rem 1.35rem;
    margin-bottom: 1rem;
}

.temp-badge {
    display: inline-block;
    background: #FFE4E6;
    color: #BE123C;
    font-size: 0.76rem;
    font-weight: 600;
    padding: 0.22rem 0.65rem;
    border-radius: 999px;
    margin-right: 0.35rem;
    margin-top: 0.25rem;
}

.sky-badge {
    display: inline-block;
    background: #E0F2FE;
    color: #0369A1;
    font-size: 0.76rem;
    font-weight: 600;
    padding: 0.22rem 0.65rem;
    border-radius: 999px;
    margin-right: 0.35rem;
}

/* Primary Buttons */
div.stButton > button[kind="primary"] {
    background-color: #E91E63 !important;
    color: white !important;
    border-radius: 999px !important;
    font-weight: 700 !important;
    border: none !important;
    padding: 0.6rem 1.4rem !important;
    box-shadow: 0 6px 16px rgba(233, 30, 99, 0.25) !important;
}

div.stButton > button[kind="primary"]:hover {
    background-color: #C2185B !important;
}
</style>
""",
    unsafe_allow_html=True,
)

# -----------------------------------------------------------------------------
# SESSION STATE DEFAULTS
# -----------------------------------------------------------------------------
if "booking_step" not in st.session_state:
    st.session_state.booking_step = 1
if "booking_data" not in st.session_state:
    st.session_state.booking_data = {
        "dog_name": "",
        "breed": "",
        "weight_lbs": 14.0,
        "age_years": "3 yrs",
        "temperament_tags": ["Calm & Sweet"],
        "rabies_verified": True,
        "service_package": "The Fresh Pup Session (First-Time Cosmetic Cleaning)",
        "price": 165.0,
        "owner_name": "",
        "phone": "",
        "email": "",
        "address": "",
        "city_postal": "",
        "entry_notes": "",
        "scheduled_date": (date.today() + timedelta(days=2)).isoformat(),
        "arrival_window": "Morning (9:00 AM – 11:00 AM)",
        "photo_consent": True,
    }
if "booking_confirmed_id" not in st.session_state:
    st.session_state.booking_confirmed_id = None
if "admin_authenticated" not in st.session_state:
    st.session_state.admin_authenticated = False


# -----------------------------------------------------------------------------
# HELPER FUNCTIONS
# -----------------------------------------------------------------------------
PACKAGES = {
    "The Fresh Pup Session (First-Time Cosmetic Cleaning)": {
        "price": 165.00,
        "duration": "45–60 mins",
        "badge": "Most Popular",
        "desc": "Full cosmetic plaque & tartar removal, gentle enzymatic polish, breath refresh, and Before/After smile report.",
    },
    "3-Month Sparkle Maintenance": {
        "price": 125.00,
        "duration": "30–40 mins",
        "badge": "Returning Pups",
        "desc": "Upkeep cosmetic touch-up within 90–120 days to keep heavy tartar from rebuilding.",
    },
    "Multi-Pup Household Add-On": {
        "price": 135.00,
        "duration": "+40 mins",
        "badge": "Same Visit Discount",
        "desc": "Second small or medium pup at the same home address during the same visit.",
    },
}


def make_demo_smile_card(mode: str = "before") -> Image.Image:
    """Generates clean visual demo cards for the interactive Before/After slider."""
    w, h = 640, 360
    img = Image.new("RGB", (w, h), "#FFF5F8" if mode == "after" else "#FEF3C7")
    draw = ImageDraw.Draw(img)

    if mode == "before":
        draw.rectangle([0, 0, w, h], fill="#FEF9C3")
        draw.rounded_rectangle([40, 40, w - 40, h - 40], radius=28, fill="#FFFFFF", outline="#F59E0B", width=4)
        draw.text((75, 85), "BEFORE: Visible Tartar & Plaque Buildup", fill="#B45309")
        draw.text((75, 130), "Pup: Kiki • 7.5 lb Yorkshire Terrier", fill="#475569")
        draw.text((75, 175), "• Yellow/brown tartar along upper premolars", fill="#78350F")
        draw.text((75, 210), "• Noticeable 'doggy breath' odor", fill="#78350F")
        draw.text((75, 245), "• Owner wanted zero-anesthesia gentle care", fill="#78350F")
    else:
        draw.rectangle([0, 0, w, h], fill="#E0F2FE")
        draw.rounded_rectangle([40, 40, w - 40, h - 40], radius=28, fill="#FFFFFF", outline="#E91E63", width=4)
        draw.text((75, 85), "AFTER: Bright, Clean Cosmetic Smile ✨", fill="#E91E63")
        draw.text((75, 130), "Pup: Kiki • 45-Minute In-Home Session", fill="#0369A1")
        draw.text((75, 175), "✓ Surface tartar gently hand-scaled away", fill="#1E293B")
        draw.text((75, 210), "✓ Enzymatic polish & fresh breath", fill="#1E293B")
        draw.text((75, 245), "✓ Relaxed on mom's couch the entire time", fill="#1E293B")
    return img


def image_to_b64(uploaded_file) -> str:
    if not uploaded_file:
        return ""
    img = Image.open(uploaded_file).convert("RGB")
    img.thumbnail((900, 900))
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=85)
    return base64.b64encode(buf.getvalue()).decode("utf-8")


def b64_to_image(b64_str: str):
    if not b64_str:
        return None
    return Image.open(io.BytesIO(base64.b64decode(b64_str)))


def create_side_by_side_card(before_b64: str, after_b64: str, dog_name: str) -> bytes:
    """Combines Before & After photos into a shareable branded card."""
    b_img = b64_to_image(before_b64)
    a_img = b64_to_image(after_b64)
    if not b_img or not a_img:
        return b""

    target_h = 420
    b_ratio = target_h / b_img.height
    a_ratio = target_h / a_img.height
    b_resized = b_img.resize((int(b_img.width * b_ratio), target_h))
    a_resized = a_img.resize((int(a_img.width * a_ratio), target_h))

    pad = 24
    header_h = 74
    total_w = b_resized.width + a_resized.width + pad * 3
    total_h = target_h + header_h + pad * 2

    canvas = Image.new("RGB", (total_w, total_h), "#FFF5F8")
    draw = ImageDraw.Draw(canvas)
    draw.rectangle([0, 0, total_w, header_h], fill="#E91E63")
    draw.text(
        (pad, 24),
        f"PETITE PAWS DENTAL  |  {dog_name.upper()}'S SMILE TRANSFORMATION",
        fill="#FFFFFF",
    )

    canvas.paste(b_resized, (pad, header_h + pad))
    canvas.paste(a_resized, (b_resized.width + pad * 2, header_h + pad))

    out = io.BytesIO()
    canvas.save(out, format="JPEG", quality=90)
    return out.getvalue()


# -----------------------------------------------------------------------------
# TOP NAVIGATION BAR
# -----------------------------------------------------------------------------
nav_col1, nav_col2 = st.columns([3, 2])
with nav_col1:
    st.markdown(
        "<h2 style='margin:0; color:#E91E63;'>🐾 Petite Paws Dental</h2>"
        "<span style='color:#64748B; font-size:0.88rem;'>Mobile Anesthesia-Free Cosmetic Teeth Cleaning for Small & Medium Dogs</span>",
        unsafe_allow_html=True,
    )
with nav_col2:
    mode = st.radio(
        "Navigation",
        ["🐶 Book a Smile Session", "🚐 Founder Chairside & Route Portal"],
        horizontal=True,
        label_visibility="collapsed",
    )

st.markdown("---")

# =============================================================================
# VIEW 1: CLIENT MARKETING & 4-STEP BOOKING EXPERIENCE
# =============================================================================
if mode == "🐶 Book a Smile Session":
    # Hero Section
    st.markdown(
        """
        <div class="hero-card">
            <div class="hero-badge">✨ In-Home Mobile Service • Small & Medium Breeds</div>
            <div class="hero-headline">
                Sparkling Smiles, <span>Zero Anesthesia</span> — Right in the Comfort of Your Home.
            </div>
            <div class="hero-sub">
                Gentle, stress-free cosmetic plaque & tartar removal tailored for small and medium pups —
                performed by a specialist with <strong>20+ years of clinical human dental experience</strong> and hands-on small-dog grooming training.
            </div>
            <div class="trust-strip">
                <span class="trust-pill">🦷 20+ Yrs Human Dental Background</span>
                <span class="trust-pill">💤 100% Anesthesia-Free</span>
                <span class="trust-pill">🏡 Comfort of Your Home</span>
                <span class="trust-pill">🐩 Small & Medium Dogs (&lt; 45 lbs)</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Interactive Booking Engine (Front and Center for Mobile Conversion)
    st.markdown("### 📅 Book Your Pup's Smile Session in 60 Seconds")

    if st.session_state.booking_confirmed_id:
        b = st.session_state.booking_data
        st.balloons()
        st.success(
            f"🎉 **Booking Confirmed! (Reference #{st.session_state.booking_confirmed_id})**\n\n"
            f"We can't wait to meet **{b['dog_name']}** on **{b['scheduled_date']}** during the **{b['arrival_window']}** window at **{b['address']}**.\n\n"
            f"Your signed cosmetic consent waiver has been archived, and a text confirmation will be sent to **{b['phone']}**."
        )
        if st.button("Book Another Pup"):
            st.session_state.booking_confirmed_id = None
            st.session_state.booking_step = 1
            st.rerun()
    else:
        step = st.session_state.booking_step
        st.progress(step / 4, text=f"Step {step} of 4")

        step_labels = [
            "1. Pup Profile & Triage",
            "2. Service & Home Address",
            "3. Date & Arrival Window",
            "4. Digital Consent & Signature",
        ]
        cols_steps = st.columns(4)
        for idx, label in enumerate(step_labels, start=1):
            with cols_steps[idx - 1]:
                if idx == step:
                    st.markdown(f"**🩷 {label}**")
                elif idx < step:
                    st.markdown(f"✅ ~~{label}~~")
                else:
                    st.markdown(f"<span style='color:#94A3B8'>{label}</span>", unsafe_allow_html=True)

        st.markdown("")
        bdata = st.session_state.booking_data

        # ---------------- STEP 1: PUP PROFILE ----------------
        if step == 1:
            with st.container(border=True):
                st.subheader("Step 1: Tell Us About Your Pup")
                c1, c2 = st.columns(2)
                with c1:
                    dog_name = st.text_input("Pup's Name *", value=bdata["dog_name"], placeholder="e.g., Kiki")
                    breed = st.text_input("Breed *", value=bdata["breed"], placeholder="e.g., Yorkie, Cavapoo, Shih Tzu")
                with c2:
                    weight_lbs = st.number_input(
                        "Approximate Weight (lbs) *",
                        min_value=2.0,
                        max_value=120.0,
                        value=float(bdata["weight_lbs"]),
                        step=0.5,
                    )
                    age_years = st.text_input("Approximate Age", value=bdata["age_years"], placeholder="e.g., 4 yrs")

                if weight_lbs > 45.0:
                    st.warning(
                        "🐾 **Heads up:** Petite Paws Dental specializes in small-to-medium breeds (under ~45 lbs). "
                        "You can still submit your request, and we will confirm temperament suitability before your visit!"
                    )

                temperament_tags = st.multiselect(
                    "Temperament & Handling Notes (Select all that apply)",
                    [
                        "Calm & Sweet",
                        "Anxious / Shy",
                        "Wiggly",
                        "Senior Pup",
                        "Sensitive Mouth",
                        "First-Timer",
                    ],
                    default=bdata["temperament_tags"],
                )

                rabies_verified = st.checkbox(
                    "I confirm my dog is up to date on their Rabies vaccination (required for in-home handling) *",
                    value=bdata["rabies_verified"],
                )

                if st.button("Next: Choose Service & Address →", type="primary"):
                    if not dog_name.strip() or not breed.strip():
                        st.error("Please enter your pup's name and breed to continue.")
                    elif not rabies_verified:
                        st.error("Please confirm current Rabies vaccination status to proceed.")
                    else:
                        bdata.update(
                            {
                                "dog_name": dog_name.strip(),
                                "breed": breed.strip(),
                                "weight_lbs": weight_lbs,
                                "age_years": age_years.strip(),
                                "temperament_tags": temperament_tags,
                                "rabies_verified": rabies_verified,
                            }
                        )
                        st.session_state.booking_step = 2
                        st.rerun()

        # ---------------- STEP 2: SERVICE & ADDRESS ----------------
        elif step == 2:
            with st.container(border=True):
                st.subheader("Step 2: Select Package & Home Visit Details")
                pkg_names = list(PACKAGES.keys())
                selected_pkg = st.selectbox(
                    "Select Cosmetic Cleaning Package *",
                    pkg_names,
                    index=pkg_names.index(bdata["service_package"]),
                    format_func=lambda x: f"{x} — ${PACKAGES[x]['price']:.0f} ({PACKAGES[x]['duration']})",
                )
                st.info(f"**Included:** {PACKAGES[selected_pkg]['desc']}")

                c1, c2 = st.columns(2)
                with c1:
                    owner_name = st.text_input("Your Full Name *", value=bdata["owner_name"], placeholder="Jane Doe")
                    phone = st.text_input("Mobile Phone (for arrival texts) *", value=bdata["phone"], placeholder="519-555-0199")
                    email = st.text_input("Email Address", value=bdata["email"], placeholder="jane@example.com")
                with c2:
                    address = st.text_input("Street Address *", value=bdata["address"], placeholder="123 Maple St")
                    city_postal = st.text_input("City & Postal Code *", value=bdata["city_postal"], placeholder="Kitchener, ON N2H 3B4")
                    entry_notes = st.text_input(
                        "Parking / Entry Notes",
                        value=bdata["entry_notes"],
                        placeholder="e.g., Park in driveway, buzz #104",
                    )

                col_back, col_next = st.columns([1, 2])
                with col_back:
                    if st.button("← Back"):
                        st.session_state.booking_step = 1
                        st.rerun()
                with col_next:
                    if st.button("Next: Pick Date & Time →", type="primary"):
                        if not owner_name.strip() or not phone.strip() or not address.strip():
                            st.error("Please fill in your name, phone number, and street address.")
                        else:
                            bdata.update(
                                {
                                    "service_package": selected_pkg,
                                    "price": PACKAGES[selected_pkg]["price"],
                                    "owner_name": owner_name.strip(),
                                    "phone": phone.strip(),
                                    "email": email.strip(),
                                    "address": address.strip(),
                                    "city_postal": city_postal.strip(),
                                    "entry_notes": entry_notes.strip(),
                                }
                            )
                            st.session_state.booking_step = 3
                            st.rerun()

        # ---------------- STEP 3: DATE & ARRIVAL WINDOW ----------------
        elif step == 3:
            with st.container(border=True):
                st.subheader("Step 3: Choose Date & Arrival Window")
                c1, c2 = st.columns(2)
                with c1:
                    chosen_date = st.date_input(
                        "Preferred Visit Date *",
                        value=date.fromisoformat(bdata["scheduled_date"]),
                        min_value=date.today(),
                    )
                with c2:
                    windows = [
                        "Morning (9:00 AM – 11:00 AM)",
                        "Midday (12:00 PM – 2:00 PM)",
                        "Afternoon (3:00 PM – 5:00 PM)",
                    ]
                    chosen_window = st.selectbox(
                        "Arrival Window *",
                        windows,
                        index=windows.index(bdata["arrival_window"]) if bdata["arrival_window"] in windows else 0,
                    )

                st.caption("💡 Because we travel home-to-home, arrival windows give a 2-hour buffer and we text when we are 15 minutes away.")

                col_back, col_next = st.columns([1, 2])
                with col_back:
                    if st.button("← Back"):
                        st.session_state.booking_step = 2
                        st.rerun()
                with col_next:
                    if st.button("Next: Digital Waiver & Sign →", type="primary"):
                        bdata.update(
                            {
                                "scheduled_date": chosen_date.isoformat(),
                                "arrival_window": chosen_window,
                            }
                        )
                        st.session_state.booking_step = 4
                        st.rerun()

        # ---------------- STEP 4: DIGITAL WAIVER & SIGNATURE PAD ----------------
        elif step == 4:
            with st.container(border=True):
                st.subheader("Step 4: Cosmetic Oral Care Agreement & Signature")
                st.markdown(
                    f"""
                    **Booking Summary:** **{bdata['dog_name']}** ({bdata['breed']}, {bdata['weight_lbs']} lbs) •
                    **{bdata['service_package']}** (${bdata['price']:.2f}) •
                    **{bdata['scheduled_date']}** ({bdata['arrival_window']})
                    """
                )

                with st.expander("Read Full Cosmetic Teeth Cleaning Scope & Release (Ontario)", expanded=True):
                    st.markdown(
                        """
                        1. **Cosmetic Non-Veterinary Service:** I understand that **Petite Paws Dental** provides strictly cosmetic, anesthesia-free supragingival plaque/tartar removal and teeth brushing. This service is **not** a veterinary dental examination, does not diagnose oral disease, and does not replace regular veterinary care.
                        2. **Gentle Handling & Pup Comfort:** If my dog shows excessive stress, aggression, or signs of severe periodontal pain/loose teeth, the session will pause or stop immediately for my pet's safety, and a veterinary referral will be recommended.
                        3. **Payment Due Upon Completion:** Payment is collected in-home at the end of the session via e-Transfer, cash, or card.
                        """
                    )

                agree_waiver = st.checkbox(
                    "I have read and agree to the Cosmetic Teeth Cleaning Scope & Release above. *",
                    value=True,
                )
                photo_consent = st.checkbox(
                    "I consent to Before & After smile photos of my pup (shared with me and optionally featured anonymously on @petitepawsdental).",
                    value=bdata["photo_consent"],
                )

                st.markdown("**Sign Below Using Your Finger or Mouse:**")
                canvas_result = st_canvas(
                    fill_color="rgba(255, 245, 248, 0.0)",
                    stroke_width=3,
                    stroke_color="#1E293B",
                    background_color="#FFF5F8",
                    height=140,
                    width=520,
                    drawing_mode="freedraw",
                    key="waiver_signature_canvas",
                )

                col_back, col_submit = st.columns([1, 2])
                with col_back:
                    if st.button("← Back"):
                        st.session_state.booking_step = 3
                        st.rerun()
                with col_submit:
                    if st.button("✨ Accept & Confirm Booking", type="primary"):
                        if not agree_waiver:
                            st.error("Please check the agreement box to confirm your booking.")
                        else:
                            sig_b64 = ""
                            if canvas_result.image_data is not None:
                                sig_img = Image.fromarray(canvas_result.image_data.astype("uint8"), "RGBA")
                                buf = io.BytesIO()
                                sig_img.save(buf, format="PNG")
                                sig_b64 = base64.b64encode(buf.getvalue()).decode("utf-8")

                            bdata["photo_consent"] = photo_consent
                            bdata["waiver_signature_b64"] = sig_b64
                            appt_id = create_booking(bdata)
                            st.session_state.booking_confirmed_id = appt_id
                            st.rerun()

    st.markdown("---")

    # -------------------------------------------------------------------------
    # MARKETING AUTHORITY & BEFORE/AFTER SHOWCASE
    # -------------------------------------------------------------------------
    st.markdown("### ✨ Real Smile Transformations (Zero Anesthesia)")
    slider_pct = st.slider(
        "Slide to compare Before vs. After cosmetic tartar removal:",
        min_value=0,
        max_value=100,
        value=50,
        format="%d%% After",
    )
    col_ba1, col_ba2 = st.columns(2)
    with col_ba1:
        st.image(make_demo_smile_card("before"), caption="Before Session — Surface Tartar & Plaque", use_container_width=True)
    with col_ba2:
        st.image(make_demo_smile_card("after"), caption="After 45-Min Gentle Hand Scaling & Polish", use_container_width=True)

    st.markdown("### 🦷 Why 20+ Years of Human Dental Experience Matters")
    auth_c1, auth_c2, auth_c3 = st.columns(3)
    with auth_c1:
        st.markdown(
            """
            <div class="boutique-card">
                <h4>Precision Instrument Control</h4>
                <p style="color:#475569; font-size:0.93rem;">
                    Two decades of clinical human dental ergonomics mean ultra-gentle, controlled hand-scaling that protects delicate enamel and gumlines.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with auth_c2:
        st.markdown(
            """
            <div class="boutique-card">
                <h4>Hospital-Grade Sterilization</h4>
                <p style="color:#475569; font-size:0.93rem;">
                    Every instrument set is thoroughly disinfected and sealed in sterile pouches between each home visit — zero cross-contamination.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with auth_c3:
        st.markdown(
            """
            <div class="boutique-card">
                <h4>Small-Breed Calm & Patience</h4>
                <p style="color:#475569; font-size:0.93rem;">
                    Trained through hands-on small-dog grooming experience (and daily practice with Kiki, our own tiny Yorkie!), we work at your pup's pace.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("### 💎 Transparent Service Menu")
    p_cols = st.columns(3)
    for idx, (pkg_name, info) in enumerate(PACKAGES.items()):
        with p_cols[idx]:
            st.markdown(
                f"""
                <div class="boutique-card">
                    <span class="sky-badge">{info['badge']}</span>
                    <h4 style="margin-top:0.5rem;">{pkg_name}</h4>
                    <div class="price-tag">${info['price']:.0f}</div>
                    <div style="color:#64748B; font-size:0.84rem; margin-bottom:0.6rem;">⏱ {info['duration']} • In-Home Visit</div>
                    <p style="color:#334155; font-size:0.92rem;">{info['desc']}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("### ❓ Frequently Asked Questions")
    with st.expander("How do you keep wiggly or anxious small dogs calm without anesthesia?"):
        st.write(
            "Being in their own familiar living room eliminates 90% of clinic anxiety. We use gentle swaddling holds, "
            "frequent praise breaks, and slow, rhythmic hand-scaling techniques learned from 20+ years in clinical dentistry."
        )
    with st.expander("Is cosmetic teeth cleaning a replacement for a vet dental?"):
        st.write(
            "No — our service is strictly cosmetic oral hygiene (removing visible supragingival plaque and tartar and freshening breath). "
            "If we notice a loose tooth, deep gum pocket, or suspected infection, we will flag it immediately so you can follow up with your veterinarian."
        )


# =============================================================================
# VIEW 2: FOUNDER'S CHAIRSIDE & ROUTE ADMIN PORTAL
# =============================================================================
else:
    st.markdown("### 🚐 Founder Chairside & Route Dashboard")

    if not st.session_state.admin_authenticated:
        with st.container(border=True):
            st.info("🔒 Operator Access — Enter Founder PIN (Default demo PIN: `2026`)")
            pin_col1, pin_col2 = st.columns([2, 1])
            with pin_col1:
                pin_input = st.text_input("Operator PIN", type="password", placeholder="2026")
            with pin_col2:
                st.markdown("<br>", unsafe_allow_html=True)
                if st.button("Unlock Dashboard", type="primary"):
                    expected_pin = st.secrets.get("ADMIN_PIN", "2026") if hasattr(st, "secrets") else "2026"
                    if pin_input == str(expected_pin):
                        st.session_state.admin_authenticated = True
                        st.rerun()
                    else:
                        st.error("Incorrect PIN.")
    else:
        all_appts = fetch_all_appointments()
        today_str = date.today().isoformat()

        # Top KPI Metrics
        todays_appts = [a for a in all_appts if a["scheduled_date"] == today_str]
        upcoming_appts = [a for a in all_appts if a["scheduled_date"] >= today_str and a["status"] != "completed"]
        recall_due = [
            a
            for a in all_appts
            if a["status"] == "completed"
            and a.get("next_recall_date")
            and a["next_recall_date"] <= (date.today() + timedelta(days=14)).isoformat()
        ]
        total_revenue = sum(float(a.get("amount_paid") or 0) for a in all_appts)

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Today's Stops", len(todays_appts))
        m2.metric("Upcoming Bookings", len(upcoming_appts))
        m3.metric("Due for 3-Mo Recall", len(recall_due))
        m4.metric("Recorded Revenue", f"${total_revenue:,.2f}")

        tab_route, tab_chairside, tab_crm = st.tabs(
            ["🗺️ Route & Schedule", "🦷 Chairside Session & Photos", "📇 Client & Recall CRM"]
        )

        # ---------------- TAB 1: ROUTE & SCHEDULE ----------------
        with tab_route:
            st.subheader("Upcoming In-Home Visits")
            if not upcoming_appts:
                st.info("No upcoming appointments scheduled right now.")
            for appt in upcoming_appts:
                temps = json.loads(appt.get("temperament_tags") or "[]")
                temp_html = "".join([f"<span class='temp-badge'>{t}</span>" for t in temps])
                full_addr = f"{appt['address']}, {appt.get('city_postal', '')}".strip(", ")
                maps_url = f"https://www.google.com/maps/search/?api=1&query={urllib.parse.quote(full_addr)}"
                sms_body = urllib.parse.quote(
                    f"Hi {appt['owner_name']}! It's Petite Paws Dental — I'm on my way for {appt['dog_name']}'s cosmetic teeth cleaning and will be there in ~15 mins! 🐾"
                )
                sms_url = f"sms:{appt['phone']}?body={sms_body}"

                st.markdown(
                    f"""
                    <div class="route-card">
                        <div style="display:flex; justify-content:space-between; flex-wrap:wrap;">
                            <div>
                                <span class="sky-badge">📅 {appt['scheduled_date']} • {appt['arrival_window']}</span>
                                <h4 style="margin:0.4rem 0 0.2rem 0;">🐶 {appt['dog_name']} ({appt['breed']} • {appt['weight_lbs']} lbs)</h4>
                                <div style="font-size:0.9rem; color:#334155;">
                                    Owner: <strong>{appt['owner_name']}</strong> ({appt['phone']})<br>
                                    Address: <strong>{full_addr}</strong><br>
                                    Entry Notes: <em>{appt.get('entry_notes') or 'None'}</em>
                                </div>
                                <div>{temp_html}</div>
                            </div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                b_col1, b_col2, _ = st.columns([1, 1, 2])
                with b_col1:
                    st.link_button("📍 Open in Maps", maps_url, use_container_width=True)
                with b_col2:
                    st.link_button("💬 'On My Way' Text", sms_url, use_container_width=True)

        # ---------------- TAB 2: CHAIRSIDE MODE ----------------
        with tab_chairside:
            st.subheader("Active Session Log & Before/After Card Generator")
            if not all_appts:
                st.info("No appointments found.")
            else:
                appt_options = {
                    f"#{a['id']} — {a['dog_name']} ({a['owner_name']}) • {a['scheduled_date']} [{a['status']}]": a
                    for a in all_appts
                }
                selected_label = st.selectbox("Select Visit to Log / Update:", list(appt_options.keys()))
                active = appt_options[selected_label]

                c_photo1, c_photo2 = st.columns(2)
                with c_photo1:
                    before_upload = st.file_uploader(
                        "📸 Snap / Upload BEFORE Teeth Photo",
                        type=["jpg", "jpeg", "png"],
                        key=f"before_{active['id']}",
                    )
                    if active.get("before_photo_b64") and not before_upload:
                        st.image(b64_to_image(active["before_photo_b64"]), caption="Saved Before Photo", width=260)
                with c_photo2:
                    after_upload = st.file_uploader(
                        "✨ Snap / Upload AFTER Teeth Photo",
                        type=["jpg", "jpeg", "png"],
                        key=f"after_{active['id']}",
                    )
                    if active.get("after_photo_b64") and not after_upload:
                        st.image(b64_to_image(active["after_photo_b64"]), caption="Saved After Photo", width=260)

                existing_ctags = json.loads(active.get("clinical_tags") or "[]")
                clinical_tags = st.multiselect(
                    "Clinical Observations & Behavior Tags",
                    [
                        "Heavy Tartar",
                        "Mild Plaque",
                        "Sensitive Gumline",
                        "Vet Check Recommended for Loose Tooth",
                        "Great Behavior",
                        "Needed Short Breaks",
                    ],
                    default=[t for t in existing_ctags if t in [
                        "Heavy Tartar",
                        "Mild Plaque",
                        "Sensitive Gumline",
                        "Vet Check Recommended for Loose Tooth",
                        "Great Behavior",
                        "Needed Short Breaks",
                    ]],
                )

                session_notes = st.text_area(
                    "Session & Temperament Notes (Saved to Pup's Permanent Profile)",
                    value=active.get("session_notes") or "",
                    height=95,
                )

                pay_c1, pay_c2, pay_c3, pay_c4 = st.columns(4)
                with pay_c1:
                    status_val = st.selectbox(
                        "Visit Status",
                        ["confirmed", "completed", "cancelled"],
                        index=["confirmed", "completed", "cancelled"].index(active["status"]),
                    )
                with pay_c2:
                    amount_paid = st.number_input(
                        "Amount Collected ($)",
                        min_value=0.0,
                        value=float(active["amount_paid"] or active["price"]),
                        step=5.0,
                    )
                with pay_c3:
                    methods = ["e-Transfer", "Cash", "Card", "Pending"]
                    cur_method = active.get("payment_method") if active.get("payment_method") in methods else "e-Transfer"
                    payment_method = st.selectbox("Payment Method", methods, index=methods.index(cur_method))
                with pay_c4:
                    recall_months = st.selectbox("Next Recall Interval", ["3 Months (90 days)", "6 Months (180 days)"])
                    days_ahead = 90 if "3 Months" in recall_months else 180
                    next_recall = (date.today() + timedelta(days=days_ahead)).isoformat()

                if st.button("💾 Save Session & Update Pup Profile", type="primary"):
                    b_b64 = image_to_b64(before_upload) if before_upload else None
                    a_b64 = image_to_b64(after_upload) if after_upload else None
                    update_appointment_session(
                        appt_id=active["id"],
                        status=status_val,
                        clinical_tags=clinical_tags,
                        session_notes=session_notes,
                        amount_paid=amount_paid,
                        payment_method=payment_method,
                        next_recall_date=next_recall,
                        before_photo_b64=b_b64,
                        after_photo_b64=a_b64,
                    )
                    st.success(f"Saved session notes for {active['dog_name']}! Next recall set for {next_recall}.")
                    st.rerun()

                # Side-by-Side Branded Transformation Download
                final_b = image_to_b64(before_upload) if before_upload else active.get("before_photo_b64")
                final_a = image_to_b64(after_upload) if after_upload else active.get("after_photo_b64")
                if final_b and final_a:
                    card_bytes = create_side_by_side_card(final_b, final_a, active["dog_name"])
                    st.image(card_bytes, caption="Branded Before & After Card (Ready to Text to Owner)")
                    st.download_button(
                        "📲 Download Branded Before/After Card",
                        data=card_bytes,
                        file_name=f"{active['dog_name'].lower()}_smile_transformation.jpg",
                        mime="image/jpeg",
                    )

        # ---------------- TAB 3: CLIENT & RECALL CRM ----------------
        with tab_crm:
            st.subheader("Client Directory & 3-Month Recall Reminders")
            search_q = st.text_input("🔍 Search by pup name, owner, breed, or phone:", "")

            filtered = [
                a
                for a in all_appts
                if search_q.lower()
                in f"{a['dog_name']} {a['owner_name']} {a['breed']} {a['phone']}".lower()
            ]

            for a in filtered:
                with st.expander(
                    f"🐶 {a['dog_name']} ({a['breed']}, {a['weight_lbs']} lbs) — Owner: {a['owner_name']} | Next Recall: {a.get('next_recall_date', 'N/A')}"
                ):
                    st.write(f"**Phone:** {a['phone']} | **Email:** {a.get('email') or 'N/A'}")
                    st.write(f"**Address:** {a['address']}, {a.get('city_postal', '')}")
                    st.write(f"**Last Service:** {a['service_package']} on {a['scheduled_date']} (${a['amount_paid']:.2f} via {a.get('payment_method') or 'N/A'})")
                    st.write(f"**Notes:** {a.get('session_notes') or 'None'}")

                    recall_msg = urllib.parse.quote(
                        f"Hi {a['owner_name']}! 🐾 It's Petite Paws Dental — {a['dog_name']} is due for their 3-month sparkle maintenance teeth cleaning to keep plaque away! Would you like me to save a spot this week?"
                    )
                    st.link_button(
                        f"💬 Send Recall Reminder Text to {a['owner_name']}",
                        f"sms:{a['phone']}?body={recall_msg}",
                    )
