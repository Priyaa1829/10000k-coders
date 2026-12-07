import streamlit as st

st.title("Student Dashboard")


if not st.session_state.get("status", False):
    st.warning("pls login first")
    # st.switch_page(fe.py)
elif st.session_state.get("role") != "Student": # logfedin but not trainer
    st.warning("access denied")
else: # login + role ==Trainer aite
    st.markdown(
    f"<h2 style='white-space: nowrap;'>👋🏻 Welcome To Student_Dashboard {st.session_state['name']}</h2>",unsafe_allow_html=True)
    st.write("Role :-- ",st.session_state["role"])
    st.write("User_ID :-- ",st.session_state["id"])   
    st.divider()