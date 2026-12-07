import streamlit as st
import requests

st.title("Streamlit App")

t1,t2=st.tabs(["Login","Register"])
# st.button()
with t1:
    with st.form("LoginForm"):
        name=st.text_input("",placeholder="Enter Name")
        email=st.text_input("",placeholder="Enter Email")
        password=st.text_input("",type="password",placeholder="Enter password")
        role=st.selectbox("",["Trainer","Student"])
        login_btn=st.form_submit_button("Login")

        if login_btn:
            payload={
                "name": name,
                "email":email,
                "password":password,
                "role":role
            }
            res_from_be=requests.post("http://127.0.0.1:8000/login",json=payload)

            main_res=res_from_be.json()

            st.write(main_res)

            if main_res.get("message") == "login successful":

               if main_res["role"] == "Trainer":


                st.session_state["status"]=True
                st.session_state["name"]=main_res["name"]
                st.session_state["id"]=main_res["id"]
                st.session_state["role"]=main_res["role"]
                
                st.switch_page("pages/Trainer_dashboard.py")
                
               elif main_res["role"] == "Student":
                st.session_state["status"]=True
                st.session_state["name"]=main_res["name"]
                st.session_state["id"]=main_res["id"]
                st.session_state["role"]=main_res["role"]
                st.switch_page("pages/Student_dashboard.py")
                
            else:
                st.switch_page("pages/Invalid_dashboard.py")
                      


with t2:
    with st.form("RegisterForm"):

        name = st.text_input("", placeholder="Enter name")
        email = st.text_input("", placeholder="Enter email")

        password = st.text_input(
            "", placeholder="Enter password", type="password"
        )

        c_password = st.text_input(
            "", placeholder="Re-enter password", type="password"
        )

        role = st.selectbox("", ["Trainer", "Student"])

        profile_image = st.file_uploader(
            "Upload Profile Image",
            type=["jpg", "jpeg", "png"]
        )

        reg_btn = st.form_submit_button("Register")

        if reg_btn:

            payload = {
                "name": name,
                "email": email,
                "password": password,
                "role": role
            }

            if password == c_password:

                if profile_image is not None:

                    files = {
                        "profile_image": (
                            profile_image.name,
                            profile_image.getvalue(),
                            profile_image.type
                        )
                    }

                    res_from_be = requests.post(
                        "http://127.0.0.1:8000/registration",
                        data=payload,
                        files=files
                    )

                    if res_from_be.status_code == 200:

                        main_res = res_from_be.json()

                        st.success(main_res["message"])

                    else:
                        st.error(res_from_be.text)

                else:
                    st.error("Please upload profile image")

            else:
                st.error("Passwords do not match")
