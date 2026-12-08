import streamlit as st

st.title("Trainer Dashboard")

if not st.session_state.get("status", False): # login avvakaptey
    st.warning("pls login first")
    # st.switch_page(fe.py)
elif st.session_state.get("role") != "Trainer": # logfedin but not trainer
    st.warning("acces denied")
else: # login + role ==Trainer aite
    st.markdown(
    f"<h2 style='white-space: nowrap;'>👋🏻 Welcome To Trainer_Dashboard {st.session_state['name']}</h2>",unsafe_allow_html=True)
    st.write("Role :-- ",st.session_state["role"])
    st.write("User_ID :-- ",st.session_state["id"])   
    st.divider()
    cl1,cl2=st.columns(2)

    with cl1:
        t_p_btn=st.button("Trainer_Profile")
        if t_p_btn:
            st.switch_page("pages/trainer_profile.py")
        
    with cl2:
        my_s=st.button("My_Students") 
        if   my_s:
            st.switch_page("pages/my_students.py")

    cl3,cl4=st.columns(2)

    with cl3:
        btn=st.button("Notes")
        if btn:
            st.switch_page("pages/Notes.py")

    with cl4:
        btn=st.button("Tasks")   
        if btn:
            st.switch_page("pages/task.py")