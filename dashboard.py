"""VitalSync Dashboard

This script provides two dashboards:

- **Streamlit Web Dashboard** (recommended): run with `streamlit run dashboard.py`
- **CLI Dashboard** (fallback): run with `python dashboard.py --cli`

"""

import sys
from typing import List

from models import ActivitySession, UserProfile
from engine import VitalSyncEngine


def run_cli_dashboard():
    """Classic terminal dashboard (fallback)."""

    print("===== VitalSync Panel =====")

    def prompt_until_valid(prompt, cast, validator=None, error_msg=None):
        while True:
            try:
                value = cast(input(prompt))
                if validator and not validator(value):
                    raise ValueError()
                return value
            except Exception:
                print(error_msg or "Geçersiz değer, lütfen tekrar deneyin.")

    name = input("İsim: ").strip()
    age = prompt_until_valid("Yaş: ", int, lambda v: 1 <= v <= 120, "Yaş 1-120 arasında olmalıdır.")
    weight = prompt_until_valid("Kilo (kg): ", float, lambda v: v > 0, "Kilo pozitif olmalıdır.")
    height = prompt_until_valid("Boy (cm): ", float, lambda v: v > 0, "Boy pozitif olmalıdır.")

    user = UserProfile(name, age, weight, height)

    sessions: List[ActivitySession] = []
    while True:
        print("\n--- Yeni Egzersiz Oturumu ---")
        activity = input("Aktivite adı (boş bırakmak çıkış): ").strip()
        if not activity:
            break
        duration = prompt_until_valid("Süre (dk): ", int, lambda v: v > 0, "Süre pozitif olmalıdır.")
        met = prompt_until_valid("MET değeri: ", float, lambda v: 1 <= v <= 20, "MET 1-20 arasında olmalıdır.")
        sessions.append(ActivitySession(activity, duration, met))

    steps = prompt_until_valid("Adım sayısı: ", int, lambda v: v >= 0, "Adım sayısı negatif olamaz.")

    engine = VitalSyncEngine(user)
    engine.sessions = sessions
    engine.step_tracker.steps = steps

    calories = engine.total_calories()
    intensity = engine.met_calculator.classify_intensity(engine.average_met() if sessions else 0)
    advice = engine.recovery_advice()

    print("\n===== RAPOR =====")
    print(f"Kullanıcı: {user.name}")
    print(f"Toplam Oturum: {len(sessions)}")
    for i, s in enumerate(sessions, start=1):
        print(f"  {i}. {s.activity_name} - {s.duration_minutes} dk, MET={s.met_value}")
    print(f"Adımlar: {steps}")
    print(f"Toplam Kalori: {calories:.2f} kcal")
    print(f"Ortalama MET: {engine.average_met():.2f}")
    print(f"Yoğunluk: {intensity}")
    print(f"Öneri: {advice}")


def run_streamlit_dashboard():
    """Streamlit dashboard. Requires `streamlit` package."""

    try:
        import streamlit as st
    except ImportError as e:
        raise ImportError(
            "Streamlit is not installed. Run `pip install streamlit` or use the CLI mode with `python dashboard.py --cli`."
        ) from e

    st.set_page_config(page_title="VitalSync Dashboard", page_icon="💓", layout="wide")

    st.title("VitalSync Dashboard")
    st.write("Kişisel sağlık ve egzersiz performansınızı takip edin.")

    with st.sidebar.form(key="profile_form"):
        st.subheader("Kullanıcı Profili")
        name = st.text_input("İsim", value="")
        age = st.number_input("Yaş", min_value=1, max_value=120, value=30)
        weight = st.number_input("Kilo (kg)", min_value=1.0, max_value=500.0, value=70.0, step=0.5)
        height = st.number_input("Boy (cm)", min_value=50.0, max_value=250.0, value=170.0, step=0.5)
        daily_step_goal = st.number_input(
            "Günlük adım hedefi", min_value=1000, max_value=50000, value=10000, step=500
        )
        steps = st.number_input("Bugünkü adımlar", min_value=0, max_value=200000, value=0, step=100)
        st.form_submit_button("Kaydet")

    if "sessions" not in st.session_state:
        st.session_state.sessions = []

    with st.expander("Egzersiz Oturumu Ekle", expanded=True):
        activity = st.text_input("Aktivite Adı", key="activity_name")
        duration = st.number_input("Süre (dk)", min_value=1, max_value=300, value=30, key="duration")
        met = st.number_input("MET Değeri", min_value=1.0, max_value=20.0, value=4.0, step=0.1, key="met")
        if st.button("Ekle"):
            try:
                session = ActivitySession(activity, duration, met)
                st.session_state.sessions.append(session)
                st.success("Oturum eklendi.")
            except ValueError as exc:
                st.error(str(exc))

    st.subheader("Egzersiz Oturumları")
    if st.session_state.sessions:
        import pandas as pd

        records = []
        for s in st.session_state.sessions:
            records.append(
                {
                    "Aktivite": s.activity_name,
                    "Süre (dk)": s.duration_minutes,
                    "MET": s.met_value,
                }
            )

        df = pd.DataFrame(records)
        st.table(df)

        if st.button("Tümünü Temizle"):
            st.session_state.sessions = []
    else:
        st.info("Henüz egzersiz oturumu eklenmedi.")

    if st.button("Raporu Güncelle"):
        try:
            user = UserProfile(name, age, weight, height, daily_step_goal=daily_step_goal)
            engine = VitalSyncEngine(user)
            engine.sessions = st.session_state.sessions
            engine.step_tracker.steps = steps

            calories = engine.total_calories()
            average_met = engine.average_met()
            intensity = engine.met_calculator.classify_intensity(average_met)
            advice = engine.recovery_advice()

            st.metric("Toplam Kalori", f"{calories:.1f} kcal")
            st.metric("Ortalama MET", f"{average_met:.2f}")
            st.metric("Öneri", advice)

            st.subheader("Adım Takibi")
            goal_progress = min(steps / daily_step_goal, 1.0) if daily_step_goal else 0
            st.progress(goal_progress)
            st.write(f"{steps} / {daily_step_goal} adım")

            if st.session_state.sessions:
                calories_by_session = [
                    engine.calorie_calculator.calculate(s.met_value, user.weight, s.duration_minutes)
                    for s in st.session_state.sessions
                ]
                df["Kalori (kcal)"] = [round(c, 1) for c in calories_by_session]
                st.subheader("Kalori Dağılımı")
                st.bar_chart(df.set_index("Aktivite")["Kalori (kcal)"])

        except Exception as exc:
            st.error(str(exc))


if __name__ == "__main__":
    if "--cli" in sys.argv:
        run_cli_dashboard()
    else:
        # Prefer Streamlit if available; fall back to CLI if not.
        try:
            run_streamlit_dashboard()
        except ImportError:
            print("Streamlit yüklü değil. CLI moduna geçiliyor (python dashboard.py --cli).\n")
            run_cli_dashboard()
