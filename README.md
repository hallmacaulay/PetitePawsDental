# 🐾 Petite Paws Dental (`petitepawsdental`)

Mobile-first web application for **Petite Paws Dental** — an anesthesia-free, in-home cosmetic teeth cleaning service tailored to small and medium dogs, backed by **20+ years of clinical human dental experience**.

## Features Included
1. **High-Converting Client Landing & Booking Wizard:**
   - Brand-matched hot magenta (`#E91E63`), crisp white, and sky-blue UI.
   - 4-step frictionless booking flow: Pup Profile & Weight/Rabies Triage → Package & Home Address → Date & Arrival Window → Ontario Cosmetic Scope Waiver + Touch Signature Pad.
   - Interactive Before/After smile showcase and authority breakdown.
2. **Founder's Chairside & Route Portal:**
   - Protected by Operator PIN (`2026` default, configurable via `.streamlit/secrets.toml`).
   - **Today's Route:** One-tap Google/Apple Maps navigation and pre-filled *"On My Way"* SMS links.
   - **Chairside Mode:** Snap/upload Before & After photos to auto-generate a branded side-by-side transformation card ready to text to the dog owner, record clinical/behavior notes, track payments (`e-Transfer`, `Cash`, `Card`), and set 3- or 6-month recalls.
   - **Client & Recall CRM:** Searchable pup profiles with one-tap recall reminder texts.
3. **Zero-Config Persistence + Production Supabase Schema:**
   - Works immediately out of the box on Streamlit Community Cloud using local SQLite (`database.py`) pre-seeded with demo records.
   - Includes `sql/supabase_schema.sql` for scaling to Supabase PostgreSQL + Storage buckets.

## Quick Deploy to GitHub & Streamlit Community Cloud
1. Push all files in this repository to a GitHub repository (e.g., `petitepawsdental`).
2. Go to [share.streamlit.io](https://share.streamlit.io), connect your GitHub repo, and select `app.py` as the main file.
3. *(Optional)* In Streamlit Cloud **App Settings → Secrets**, set your custom operator PIN:
   ```toml
   ADMIN_PIN = "your-secret-pin"
   ```
