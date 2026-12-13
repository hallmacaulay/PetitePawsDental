import base64
import io
import json
import urllib.parse
from datetime import date, timedelta

import streamlit as st
from PIL import Image, ImageDraw
from streamlit_drawable_canvas import st_canvas

from database import (
    create_booking,
    fetch_all_appointments,
    init_db,
    update_appointment_session,
)

st.set_page_config(
    page_title="Petite Paws Dental | In-Home Cosmetic Dog Teeth Cleaning",
    page_icon="🐾",
    layout="wide",
    initial_sidebar_state="collapsed",
)

init_db()

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fredoka:wght@500;600;700&family=Inter:wght@400;500;600;700&display=swap');

:root {
    --magenta: #E91E63;
    --magenta-dark: #BE185D;
    --blush: #FFF5F8;
    --canvas-bg: #FFF9FB;
    --sky: #0EA5E9;
    --sky-soft: #E0F2FE;
    --ink: #1E293B;
    --slate: #475569;
}

html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
    background-color: #FFF9FB !important;
    color: #1E293B !important;
    font-family: 'Inter', sans-serif;
}

#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header[data-testid="stHeader"] {display: none !important;}
[data-testid="stToolbar"] {display: none !important;}

.block-container {
    padding-top: 1.1rem !important;
    padding-bottom: 3rem !important;
    max-width: 960px !important;
}

h1, h2, h3, h4, .brand-title {
    font-family: 'Fredoka', sans-serif !important;
    letter-spacing: -0.01em;
    color: #1E293B !important;
}

.brand-header {
    background: #FFFFFF;
    border: 1.5px solid #FCE7F3;
    border-radius: 20px;
    padding: 0.9rem 1.2rem;
    margin-bottom: 0.9rem;
    box-shadow: 0 4px 16px rgba(233, 30, 99, 0.06);
}

.brand-logo-text {
    font-family: 'Fredoka', sans-serif;
    font-size: 1.45rem;
    font-weight: 700;
    color: #E91E63;
    line-height: 1.1;
}

.brand-sub-text {
    font-size: 0.8rem;
    color: #64748B;
    font-weight: 500;
}

.hero-card {
    background: linear-gradient(145deg, #FFF0F5 0%, #FFFFFF 55%, #E0F2FE 100%);
    border: 2px solid #FBCFE8;
    border-radius: 24px;
    padding: 1.65rem 1.45rem;
    box-shadow: 0 10px 28px rgba(233, 30, 99, 0.08);
    margin-bottom: 1.25rem;
}

.hero-badge {
    display: inline-block;
    background: #E91E63;
    color: #FFFFFF !important;
    font-weight: 700;
    font-size: 0.72rem;
    padding: 0.32rem 0.85rem;
    border-radius: 999px;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin-bottom: 0.7rem;
}

.hero-headline {
    font-family: 'Fredoka', sans-serif;
    font-size: clamp(1.65rem, 4.5vw, 2.55rem);
    font-weight: 700;
    line-height: 1.16;
    color: #1E293B !important;
    margin-bottom: 0.65rem;
}

.hero-headline span {
    color: #E91E63 !important;
}

.hero-sub {
    font-size: 0.96rem;
    color: #334155 !important;
    line-height: 1.55;
    margin-bottom: 1rem;
}

.trust-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(195px, 1fr));
    gap: 0.5rem;
}

.trust-pill {
    background: #FFFFFF;
    border: 1.5px solid #BAE6FD;
    color: #0369A1 !important;
    font-weight: 600;
    font-size: 0.78rem;
    padding: 0.42rem 0.75rem;
    border-radius: 12px;
    text-align: center;
    box-shadow: 0 2px 5px rgba(14, 165, 233, 0.06);
}

.boutique-card {
    background: #FFFFFF !important;
    border: 1.5px solid #FBCFE8;
    border-radius: 20px;
    padding: 1.3rem 1.35rem;
    margin-bottom: 0.85rem;
    box-shadow: 0 6px 18px rgba(30, 41, 59, 0.05);
}

.boutique-card-featured {
    background: linear-gradient(180deg, #FFF5F8 0%, #FFFFFF 100%) !important;
    border: 2.5px solid #E91E63;
    border-radius: 20px;
    padding: 1.35rem 1.4rem;
    margin-bottom: 0.85rem;
    box-shadow: 0 10px 24px rgba(233, 30, 99, 0.12);
}

.card-title-dark {
    font-family: 'Fredoka', sans-serif !important;
    font-size: 1.22rem !important;
    font-weight: 700 !important;
    color: #1E293B !important;
    margin: 0.45rem 0 0.35rem 0 !important;
    line-height: 1.25 !important;
}

.card-body-dark {
    color: #334155 !important;
    font-size: 0.92rem !important;
    line-height: 1.5 !important;
    margin: 0 !important;
}

.price-tag {
    font-family: 'Fredoka', sans-serif;
    font-size: 1.9rem;
    font-weight: 700;
    color: #E91E63 !important;
    margin: 0.2rem 0;
}

.popular-badge {
    display: inline-block;
    background: #E91E63;
    color: #FFFFFF !important;
    font-size: 0.72rem;
    font-weight: 700;
    padding: 0.24rem 0.7rem;
    border-radius: 999px;
    text-transform: uppercase;
    letter-spacing: 0.04em;
}

.sky-badge {
    display: inline-block;
    background: #E0F2FE;
    color: #0369A1 !important;
    font-size: 0.74rem;
    font-weight: 700;
    padding: 0.24rem 0.7rem;
    border-radius: 999px;
}

.route-card {
    background: #FFFFFF;
    border: 1.5px solid #FBCFE8;
    border-left: 6px solid #E91E63;
    border-radius: 16px;
    padding: 1.15rem 1.25rem;
    margin-bottom: 0.9rem;
    box-shadow: 0 4px 14px rgba(30, 41, 59, 0.04);
}

.temp-badge {
    display: inline-block;
    background: #FFE4E6;
    color: #BE123C !important;
    font-size: 0.75rem;
    font-weight: 600;
    padding: 0.22rem 0.65rem;
    border-radius: 999px;
    margin-right: 0.35rem;
    margin-top: 0.3rem;
}

[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #FFFFFF !important;
    border-color: #FBCFE8 !important;
    border-radius: 20px !important;
}

label, .stMarkdown p {
    color: #1E293B !important;
}

input, textarea, select, [data-baseweb="input"], [data-baseweb="select"] > div {
    background-color: #FFF9FB !important;
    color: #1E293B !important;
    border-color: #F9A8D4 !important;
    border-radius: 12px !important;
}

div.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #E91E63 0%, #DB2777 100%) !important;
    color: #FFFFFF !important;
    border-radius: 999px !important;
    font-weight: 700 !important;
    font-size: 1rem !important;
    border: none !important;
    padding: 0.65rem 1.5rem !important;
    width: 100%;
    box-shadow: 0 6px 18px rgba(233, 30, 99, 0.28) !important;
}

div.stButton > button[kind="primary"]:hover {
    background: #BE185D !important;
}
</style>
""",
    unsafe_allow_html=True,
)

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
        "arrival_window": "Morning (9:00 AM - 11:00 AM)",
        "photo_consent": True,
    }
if "booking_confirmed_id" not in st.session_state:
    st.session_state.booking_confirmed_id = None
if "admin_authenticated" not in st.session_state:
    st.session_state.admin_authenticated = False

PACKAGES = {
    "The Fresh Pup Session (First-Time Cosmetic Cleaning)": {
        "price": 165.00,
        "duration": "45-60 mins",
        "badge": "Most Popular",
        "featured": True,
        "desc": "Full cosmetic plaque & tartar removal, gentle enzymatic polish, breath refresh, and Before/After smile report.",
    },
    "3-Month Sparkle Maintenance": {
        "price": 125.00,
        "duration": "30-40 mins",
        "badge": "Returning Pups",
        "featured": False,
        "desc": "Upkeep cosmetic touch-up within 90-120 days to keep heavy tartar from rebuilding.",
    },
    "Multi-Pup Household Add-On": {
        "price": 135.00,
        "duration": "+40 mins",
        "badge": "Same Visit Discount",
        "featured": False,
        "desc": "Second small or medium pup at the same home address during the same visit.",
    },
}


def make_visual_tooth_comparison() -> Image.Image:
    w, h = 920, 380
    img = Image.new("RGB", (w, h), "#FFFFFF")
    draw = ImageDraw.Draw(img)

    draw.rectangle([0, 0, w // 2, h], fill="#FEF9C3")
    draw.rectangle([w // 2, 0, w, h], fill="#E0F2FE")
    draw.line([(w // 2, 0), (w // 2, h)], fill="#E91E63", width=5)

    bx, by = w // 4, 175
    draw.rounded_rectangle([bx - 65, by - 75, bx + 65, by + 55], radius=45, fill="#FFFBEB", outline="#D97706", width=4)
    draw.ellipse([bx - 55, by + 10, bx - 10, by + 85], fill="#FFFBEB", outline="#D97706", width=4)
    draw.ellipse([bx + 10, by + 10, bx + 55, by + 85], fill="#FFFBEB", outline="#D97706", width=4)
    draw.pieslice([bx - 62, by - 72, bx + 62, by - 10], start=180, end=360, fill="#D97706")
    draw.ellipse([bx - 42, by - 45, bx + 38, by - 18], fill="#B45309")
    draw.ellipse([bx - 24, by - 5, bx - 14, by + 5], fill="#78350F")
    draw.ellipse([bx + 14, by - 5, bx + 24, by + 5], fill="#78350F")
    draw.arc([bx - 16, by + 12, bx + 16, by + 28], start=190, end=350, fill="#78350F", width=3)

    draw.rounded_rectangle([40, 24, w // 2 - 40, 64], radius=20, fill="#D97706")
    draw.text((135, 37), "BEFORE: Tartar & Plaque", fill="#FFFFFF")
    draw.text((75, 295), "Yellow buildup & 'doggy breath'", fill="#78350F")
    draw.text((95, 322), "Kiki - 7.5 lb Yorkie", fill="#92400E")

    ax, ay = (w * 3) // 4, 175
    draw.rounded_rectangle([ax - 65, ay - 75, ax + 65, ay + 55], radius=45, fill="#FFFFFF", outline="#E91E63", width=4)
    draw.ellipse([ax - 55, ay + 10, ax - 10, ay + 85], fill="#FFFFFF", outline="#E91E63", width=4)
    draw.ellipse([ax + 10, ay + 10, ax + 55, ay + 85], fill="#FFFFFF", outline="#E91E63", width=4)
    draw.arc([ax - 28, ay - 12, ax - 10, ay + 4], start=180, end=360, fill="#1E293B", width=3)
    draw.arc([ax + 10, ay - 12, ax + 28, ay + 4], start=180, end=360, fill="#1E293B", width=3)
    draw.arc([ax - 20, ay + 4, ax + 20, ay + 28], start=10, end=170, fill="#E91E63", width=4)
    for sx, sy in [(ax - 88, ay - 55), (ax + 88, ay - 45), (ax + 78, ay + 40)]:
        draw.line([(sx - 10, sy), (sx + 10, sy)], fill="#0EA5E9", width=3)
        draw.line([(sx, sy - 10), (sx, sy + 10)], fill="#0EA5E9", width=3)

    draw.rounded_rectangle([w // 2 + 40, 24, w - 40, 64], radius=20, fill="#E91E63")
    draw.text((w // 2 + 125, 37), "AFTER: Sparkling Clean", fill="#FFFFFF")
    draw.text((w // 2 + 80, 295), "Gently hand-scaled & polished", fill="#0369A1")
    draw.text((w // 2 + 85, 322), "45-Min Session - Zero Anesthesia", fill="#1E293B")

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


st.markdown(
    """
    <div class="brand-header">
        <div class="brand-logo-text">🐾 Petite Paws Dental</div>
        <div class="brand-sub-text">In-Home Anesthesia-Free Cosmetic Teeth Cleaning • Small & Medium Dogs</div>
    </div>
    """,
    unsafe_allow_html=True,
)

mode = st.segmented_control(
    "Select View",
    ["🐶 Book a Smile Session", "🚐 Founder Route & Chairside"],
    default="🐶 Book a Smile Session",
    label_visibility="collapsed",
)
if not mode:
    mode = "🐶 Book a Smile Session"


if mode == "🐶 Book a Smile Session":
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
            <div class="trust-grid">
                <div class="trust-pill">🦷 20+ Yrs Dental Background</div>
                <div class="trust-pill">💤 100% Anesthesia-Free</div>
                <div class="trust-pill">🏡 Comfort of Your Home</div>
                <div class="trust-pill">🐩 Small & Medium (&lt; 45 lbs)</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("### 📅 Book Your Pup's Smile Session in 60 Seconds")

    if st.session_state.booking_confirmed_id:
        b = st.session_state.booking_data
        st.balloons()
        st.success(
            f"Booking Confirmed! Reference #{st.session_state.booking_confirmed_id} for {b['dog_name']} "
            f"on {b['scheduled_date']} ({b['arrival_window']}) at {b['address']}. "
            f"Signed waiver saved and confirmation text queued for {b['phone']}."
        )
        if st.button("Book Another Pup", type="primary"):
            st.session_state.booking_confirmed_id = None
            st.session_state.booking_step = 1
            st.rerun()
    else:
        step = st.session_state.booking_step
        step_titles = {
            1: "Step 1 of 4 • Pup Profile & Triage",
            2: "Step 2 of 4 • Package & Home Address",
            3: "Step 3 of 4 • Date & Arrival Window",
            4: "Step 4 of 4 • Digital Consent & Signature",
        }
        st.progress(step / 4, text=step_titles[step])
        bdata = st.session_state.booking_data

        if step == 1:
            with st.container(border=True):
                st.markdown("<div class='card-title-dark'>Tell Us About Your Pup</div>", unsafe_allow_html=True)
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
                        "Petite Paws Dental specializes in small-to-medium breeds (under ~45 lbs). "
                        "We will confirm temperament suitability before your visit."
                    )

                temperament_tags = st.multiselect(
                    "Temperament & Handling Notes",
                    ["Calm & Sweet", "Anxious / Shy", "Wiggly", "Senior Pup", "Sensitive Mouth", "First-Timer"],
                    default=bdata["temperament_tags"],
                )

                rabies_verified = st.checkbox(
                    "I confirm my dog is up to date on their Rabies vaccination (required for in-home handling) *",
                    value=bdata["rabies_verified"],
                )

                if st.button("Next: Choose Service & Address ->", type="primary"):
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

        elif step == 2:
            with st.container(border=True):
                st.markdown("<div class='card-title-dark'>Select Package & Home Visit Details</div>", unsafe_allow_html=True)
                pkg_names = list(PACKAGES.keys())
                selected_pkg = st.selectbox(
                    "Select Cosmetic Cleaning Package *",
                    pkg_names,
                    index=pkg_names.index(bdata["service_package"]),
                    format_func=lambda x: f"{x} — ${PACKAGES[x]['price']:.0f} ({PACKAGES[x]['duration']})",
                )
                st.info(f"Included: {PACKAGES[selected_pkg]['desc']}")

                c1, c2 = st.columns(2)
                with c1:
                    owner_name = st.text_input("Your Full Name *", value=bdata["owner_name"], placeholder="Jane Doe")
                    phone = st.text_input("Mobile Phone *", value=bdata["phone"], placeholder="519-555-0199")
                    email = st.text_input("Email Address", value=bdata["email"], placeholder="jane@example.com")
                with c2:
                    address = st.text_input("Street Address *", value=bdata["address"], placeholder="123 Maple St")
                    city_postal = st.text_input("City & Postal Code *", value=bdata["city_postal"], placeholder="Kitchener, ON N2H 3B4")
                    entry_notes = st.text_input("Parking / Entry Notes", value=bdata["entry_notes"], placeholder="e.g., Park in driveway")

                col_back, col_next = st.columns([1, 2])
                with col_back:
                    if st.button("<- Back"):
                        st.session_state.booking_step = 1
                        st.rerun()
                with col_next:
                    if st.button("Next: Pick Date & Time ->", type="primary"):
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

        elif step == 3:
            with st.container(border=True):
                st.markdown("<div class='card-title-dark'>Choose Date & Arrival Window</div>", unsafe_allow_html=True)
                c1, c2 = st.columns(2)
                with c1:
                    chosen_date = st.date_input(
                        "Preferred Visit Date *",
                        value=date.fromisoformat(bdata["scheduled_date"]),
                        min_value=date.today(),
                    )
                with c2:
                    windows = [
                        "Morning (9:00 AM - 11:00 AM)",
                        "Midday (12:00 PM - 2:00 PM)",
                        "Afternoon (3:00 PM - 5:00 PM)",
                    ]
                    chosen_window = st.selectbox(
                        "Arrival Window *",
                        windows,
                        index=windows.index(bdata["arrival_window"]) if bdata["arrival_window"] in windows else 0,
                    )

                st.caption("Arrival windows give a 2-hour route buffer, and we text you 15 minutes before arrival.")

                col_back, col_next = st.columns([1, 2])
                with col_back:
                    if st.button("<- Back"):
                        st.session_state.booking_step = 2
                        st.rerun()
                with col_next:
                    if st.button("Next: Digital Waiver & Sign ->", type="primary"):
                        bdata.update(
                            {
                                "scheduled_date": chosen_date.isoformat(),
                                "arrival_window": chosen_window,
                            }
                        )
                        st.session_state.booking_step = 4
                        st.rerun()

        elif step == 4:
            with st.container(border=True):
                st.markdown("<div class='card-title-dark'>Cosmetic Oral Care Agreement & Signature</div>", unsafe_allow_html=True)
                st.markdown(
                    f"**Summary:** {bdata['dog_name']} ({bdata['breed']}, {bdata['weight_lbs']} lbs) • "
                    f"{bdata['service_package']} (${bdata['price']:.2f}) • {bdata['scheduled_date']}"
                )

                with st.expander("Read Cosmetic Teeth Cleaning Scope & Release (Ontario)", expanded=True):
                    st.write(
                        "1. Cosmetic Non-Veterinary Service: Petite Paws Dental provides strictly cosmetic, anesthesia-free supragingival plaque/tartar removal and teeth brushing. This is not a veterinary dental exam or diagnosis and does not replace veterinary care."
                    )
                    st.write(
                        "2. Gentle Handling: If your dog shows severe stress, aggression, or signs of loose teeth/pain, the session pauses immediately and a veterinary check is recommended."
                    )
                    st.write(
                        "3. Payment: Collected at the end of the in-home visit via e-Transfer, cash, or card."
                    )

                agree_waiver = st.checkbox("I agree to the Cosmetic Teeth Cleaning Scope & Release above. *", value=True)
                photo_consent = st.checkbox(
                    "I consent to Before & After smile photos of my pup.",
                    value=bdata["photo_consent"],
                )

                st.markdown("**Sign Below:**")
                canvas_result = st_canvas(
                    fill_color="rgba(255, 245, 248, 0.0)",
                    stroke_width=3,
                    stroke_color="#1E293B",
                    background_color="#FFF5F8",
                    height=135,
                    width=350,
                    drawing_mode="freedraw",
                    key="waiver_signature_canvas",
                )

                col_back, col_submit = st.columns([1, 2])
                with col_back:
                    if st.button("<- Back"):
                        st.session_state.booking_step = 3
                        st.rerun()
                with col_submit:
                    if st.button("Accept & Confirm Booking", type="primary"):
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

    st.markdown("")
    st.markdown("### ✨ Real Smile Transformations (Zero Anesthesia)")
    st.image(
        make_visual_tooth_comparison(),
        caption="Visible plaque & tartar gently removed in-home with zero anesthesia.",
        width="stretch",
    )

    st.markdown("### 🦷 Why 20+ Years of Human Dental Experience Matters")
    auth_c1, auth_c2, auth_c3 = st.columns(3)
    with auth_c1:
        st.markdown(
            """
            <div class="boutique-card">
                <span class="sky-badge">Clinical Ergonomics</span>
                <div class="card-title-dark">Precision Instrument Control</div>
                <p class="card-body-dark">
                    Two decades of clinical human dental experience mean ultra-gentle, controlled hand-scaling that protects delicate enamel and gumlines.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with auth_c2:
        st.markdown(
            """
            <div class="boutique-card">
                <span class="sky-badge">Infection Control</span>
                <div class="card-title-dark">Hospital-Grade Sterilization</div>
                <p class="card-body-dark">
                    Every instrument set is thoroughly disinfected and sealed in sterile pouches between each home visit.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with auth_c3:
        st.markdown(
            """
            <div class="boutique-card">
                <span class="sky-badge">Small-Breed Specialist</span>
                <div class="card-title-dark">Small-Breed Calm & Patience</div>
                <p class="card-body-dark">
                    Hands-on small-dog grooming training and daily care with Kiki, our tiny Yorkie, keep anxious pups relaxed.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("### 💎 Transparent Service Menu")
    p_cols = st.columns(3)
    for idx, (pkg_name, info) in enumerate(PACKAGES.items()):
        card_cls = "boutique-card-featured" if info["featured"] else "boutique-card"
        badge_cls = "popular-badge" if info["featured"] else "sky-badge"
        with p_cols[idx]:
            st.markdown(
                f"""
                <div class="{card_cls}">
                    <span class="{badge_cls}">{info['badge']}</span>
                    <div class="card-title-dark">{pkg_name}</div>
                    <div class="price-tag">${info['price']:.0f}</div>
                    <div style="color:#475569; font-size:0.84rem; font-weight:600; margin-bottom:0.55rem;">{info['duration']} • In-Home Visit</div>
                    <p class="card-body-dark">{info['desc']}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("### ❓ Frequently Asked Questions")
    with st.expander("How do you keep wiggly or anxious small dogs calm without anesthesia?"):
        st.write(
            "Being in their own familiar living room eliminates clinic anxiety. We use gentle holds, praise breaks, and slow hand-scaling."
        )
    with st.expander("Is cosmetic teeth cleaning a replacement for a vet dental?"):
        st.write(
            "No. Cosmetic cleaning removes visible surface plaque and tartar only; any loose teeth or gum concerns are flagged for your vet."
        )

else:
    st.markdown("### 🚐 Founder Chairside & Route Dashboard")

    if not st.session_state.admin_authenticated:
        with st.container(border=True):
            st.info("Operator Access — Enter Founder PIN (Default demo PIN: 2026)")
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
                    f"Hi {appt['owner_name']}! It's Petite Paws Dental - I'm on my way for {appt['dog_name']}'s cosmetic teeth cleaning in ~15 mins!"
                )
                sms_url = f"sms:{appt['phone']}?body={sms_body}"

                st.markdown(
                    f"""
                    <div class="route-card">
                        <span class="sky-badge">{appt['scheduled_date']} • {appt['arrival_window']}</span>
                        <div class="card-title-dark">{appt['dog_name']} ({appt['breed']} • {appt['weight_lbs']} lbs)</div>
                        <div class="card-body-dark">
                            Owner: <strong>{appt['owner_name']}</strong> ({appt['phone']})<br>
                            Address: <strong>{full_addr}</strong><br>
                            Entry Notes: <em>{appt.get('entry_notes') or 'None'}</em>
                        </div>
                        <div>{temp_html}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                b_col1, b_col2 = st.columns(2)
                with b_col1:
                    st.link_button("Open in Maps", maps_url, width="stretch")
                with b_col2:
                    st.link_button("'On My Way' Text", sms_url, width="stretch")

        with tab_chairside:
            st.subheader("Active Session Log & Before/After Card Generator")
            if not all_appts:
                st.info("No appointments found.")
            else:
                appt_options = {
                    f"#{a['id']} - {a['dog_name']} ({a['owner_name']}) • {a['scheduled_date']} [{a['status']}]": a
                    for a in all_appts
                }
                selected_label = st.selectbox("Select Visit to Log / Update:", list(appt_options.keys()))
                active = appt_options[selected_label]

                c_photo1, c_photo2 = st.columns(2)
                with c_photo1:
                    before_upload = st.file_uploader(
                        "Snap / Upload BEFORE Teeth Photo",
                        type=["jpg", "jpeg", "png"],
                        key=f"before_{active['id']}",
                    )
                    if active.get("before_photo_b64") and not before_upload:
                        st.image(b64_to_image(active["before_photo_b64"]), caption="Saved Before Photo", width=260)
                with c_photo2:
                    after_upload = st.file_uploader(
                        "Snap / Upload AFTER Teeth Photo",
                        type=["jpg", "jpeg", "png"],
                        key=f"after_{active['id']}",
                    )
                    if active.get("after_photo_b64") and not after_upload:
                        st.image(b64_to_image(active["after_photo_b64"]), caption="Saved After Photo", width=260)

                existing_ctags = json.loads(active.get("clinical_tags") or "[]")
                allowed_tags = [
                    "Heavy Tartar",
                    "Mild Plaque",
                    "Sensitive Gumline",
                    "Vet Check Recommended for Loose Tooth",
                    "Great Behavior",
                    "Needed Short Breaks",
                ]
                clinical_tags = st.multiselect(
                    "Clinical Observations & Behavior Tags",
                    allowed_tags,
                    default=[t for t in existing_ctags if t in allowed_tags],
                )

                session_notes = st.text_area(
                    "Session & Temperament Notes",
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

                if st.button("Save Session & Update Pup Profile", type="primary"):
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
                    st.success(f"Saved session notes for {active['dog_name']}. Next recall: {next_recall}.")
                    st.rerun()

                final_b = image_to_b64(before_upload) if before_upload else active.get("before_photo_b64")
                final_a = image_to_b64(after_upload) if after_upload else active.get("after_photo_b64")
                if final_b and final_a:
                    card_bytes = create_side_by_side_card(final_b, final_a, active["dog_name"])
                    st.image(card_bytes, caption="Branded Before & After Card")
                    st.download_button(
                        "Download Branded Before/After Card",
                        data=card_bytes,
                        file_name=f"{active['dog_name'].lower()}_smile_transformation.jpg",
                        mime="image/jpeg",
                    )

        with tab_crm:
            st.subheader("Client Directory & 3-Month Recall Reminders")
            search_q = st.text_input("Search by pup name, owner, breed, or phone:", "")

            filtered = [
                a
                for a in all_appts
                if search_q.lower()
                in f"{a['dog_name']} {a['owner_name']} {a['breed']} {a['phone']}".lower()
            ]

            for a in filtered:
                with st.expander(
                    f"{a['dog_name']} ({a['breed']}, {a['weight_lbs']} lbs) — Owner: {a['owner_name']} | Recall: {a.get('next_recall_date', 'N/A')}"
                ):
                    st.write(f"Phone: {a['phone']} | Email: {a.get('email') or 'N/A'}")
                    st.write(f"Address: {a['address']}, {a.get('city_postal', '')}")
                    st.write(f"Last Service: {a['service_package']} on {a['scheduled_date']} (${a['amount_paid']:.2f} via {a.get('payment_method') or 'N/A'})")
                    st.write(f"Notes: {a.get('session_notes') or 'None'}")

                    recall_msg = urllib.parse.quote(
                        f"Hi {a['owner_name']}! It's Petite Paws Dental - {a['dog_name']} is due for their 3-month sparkle maintenance teeth cleaning. Want me to save a spot this week?"
                    )
                    st.link_button(
                        f"Send Recall Reminder Text to {a['owner_name']}",
                        f"sms:{a['phone']}?body={recall_msg}",
                    )
