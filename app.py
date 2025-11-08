# -*- coding: utf-8 -*-
import streamlit as st
import requests
import firebase_admin
from firebase_admin import credentials, auth, firestore
from datetime import datetime

if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'db' not in st.session_state:
    st.session_state.db = None

def init_firebase():
    if not firebase_admin._apps:
        cred = credentials.Certificate("chatbot_tour_key.json")
        firebase_admin.initialize_app(cred)
    if not st.session_state.db:
        st.session_state.db = firestore.client()

def login(email, password, is_signup=False):
    init_firebase()
    try:
        if is_signup:
            auth.create_user(email=email, password=password)
            st.success("Đăng ký thành công!")
        else:
            user = auth.get_user_by_email(email)
            st.session_state.user_id = user.uid
            st.session_state.logged_in = True
            st.rerun()
    except Exception as e:
        st.error(str(e)[:50])

def generate_plan(origin, dest, dates, interests, pace, url):
    if not url or not url.startswith("http"):
        return "Lỗi: URL không hợp lệ"

    prompt = f"""Tạo lịch trình {dates} từ {origin} đến {dest}. Tốc độ: {pace}. Sở thích: {interests}.
Tiếng Việt có dấu. Chia theo ngày, mỗi ngày có Sáng/Chiều/Tối với giờ cụ thể.

Ngày 1:
Sáng: - 7h00: Khởi hành
Chiều: - 13h00: Ăn trưa
Tối: - 18h00: Ăn tối"""

    try:
        res = requests.post(f"{url}/api/generate",
                           json={"model": "mistral", "prompt": prompt, "stream": False,
                                 "options": {"num_predict": 600}},
                           timeout=90)
        return res.json()['response'] if res.status_code == 200 else f"Lỗi {res.status_code}"
    except:
        return "Lỗi kết nối. Chạy lại Cell 3."

st.title("Travel Planner")

if not st.session_state.logged_in:
    email = st.text_input("Email")
    password = st.text_input("Password", type="password")
    col1, col2 = st.columns(2)
    if col1.button("Login"):
        login(email, password)
    if col2.button("Sign Up"):
        login(email, password, True)
else:
    init_firebase()

    if st.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()

    tab1, tab2 = st.tabs(["Plan Trip", "History"])

    with tab1:
        try:
            url = open('ollama_url.txt').read().strip()
        except:
            url = ""

        url = st.text_input("Ollama URL:", url)

        if url:
            st.divider()
            origin = st.text_input("Origin City:", "Hà Nội")
            dest = st.text_input("Destination City:", "Đà Nẵng")
            dates = st.text_input("Dates:", "2 days")
            interests = st.multiselect("Interests:", ["Food", "Museums", "Nature", "Nightlife"], ["Food"])
            pace = st.radio("Pace:", ["Relaxed", "Normal", "Tight"])

            if st.button("Generate"):
                if dest:
                    interests_str = ", ".join(interests) if interests else "General"
                    with st.spinner("Creating..."):
                        result = generate_plan(origin, dest, dates, interests_str, pace, url)
                    st.divider()
                    st.markdown(result)

                    if not result.startswith("Lỗi"):
                        try:
                            st.session_state.db.collection('trips').add({
                                'user': st.session_state.user_id,
                                'origin': origin,
                                'destination': dest,
                                'dates': dates,
                                'interests': interests_str,
                                'pace': pace,
                                'query': f"{origin} → {dest} | {dates} | {interests_str} | {pace}",
                                'plan': result,
                                'created_at': datetime.now().isoformat()
                            })
                            st.success("Saved")
                        except:
                            pass

    with tab2:
        st.subheader("Trip History")
        try:
            trips = st.session_state.db.collection('trips').where('user', '==', st.session_state.user_id).stream()
            trips_list = [dict(trip.to_dict(), id=trip.id) for trip in trips]
            trips_list.sort(key=lambda x: x.get('created_at', ''), reverse=True)

            if trips_list:
                st.write(f"Total: {len(trips_list)} trips")
                st.divider()
                for idx, data in enumerate(trips_list, 1):
                    with st.expander(f"Trip {idx}: {data.get('query', 'N/A')}", expanded=(idx==1)):
                        st.markdown(f"**From:** {data.get('origin')} | **To:** {data.get('destination')} | **Duration:** {data.get('dates')} | **Interests:** {data.get('interests')} | **Pace:** {data.get('pace')}")
                        st.divider()
                        st.markdown(data.get('plan', ''))
                        if st.button("Delete", key=f"del_{data['id']}"):
                            st.session_state.db.collection('trips').document(data['id']).delete()
                            st.rerun()
            else:
                st.info("No trips yet")
        except Exception as e:
            st.error(str(e)[:100])
