
import streamlit as st
from supabase import create_client
import requests


SUPABASE_URL="https://bgifygubjcfiqzxosrxp.supabase.co"
SUPABASE_PUBLISHABLE_KEY="sb_publishable_R-a-QQwgCMN60AVXjdxdJw_DAbqm-Ag"

sup_obj = create_client(SUPABASE_URL,SUPABASE_PUBLISHABLE_KEY)

st.title("Trainer_profile")


matched_profile_row = sup_obj.table("trainer_profiles0").select("*").eq("trainer_id", st.session_state["id"]).execute()

if len(matched_profile_row.data) == 0:
    st.write("no profile found for this trainer")
    cl1=st.columns(1)
    if cl1:
        @st.dialog("TrainerProfile")
        def CreateProfile():
            st.subheader("Trainer_Profile_Form")

    spec=st.text_input("Specialization",placeholder="Enter Specialization")
    exp=st.number_input("Experience")
    l_url=st.text_input("LinkedIn_URL",placeholder="Enter Linked url")
    image_url=st.file_uploader("Upload Profile Image",type=["jpg","jpeg","png"])
    btn=st.button("Create")

    if btn:
        file_name="trainer_profiles/"+image_url.name
        sup_obj.storage.from_("profiles").upload(file_name,image_url.getvalue())
        img_url=sup_obj.storage.from_("profiles").get_public_url(file_name)
        payload={
            "trainer_specialization": spec,
            "trainer_experience": str(int(exp)),
            "trainer_linked_url": l_url,
            "trainer_id": st.session_state["id"],
            "image_url": img_url
        }
        res=requests.post("http://127.0.0.1:8000/trainer_profiles_create",json=payload)
        st.write("Status:", res.status_code)
        st.write("Response:", res.text)
        st.write(res)
        main_res=res.json()

        st.write(main_res)
        st.rerun()
        st.success("Profile Created Successfully")
else:
    st.write(matched_profile_row.data[0])
    st.success("profile already created")
    
cl2,cl3=st.columns(2)
with cl2:
    u_p_btn=st.button("UpdateProfile")
    if u_p_btn:
        st.switch_page("pages/trainer_profile_update.py")
        


with cl3:
    d_p_btn=st.button("DeleteProfile")
    if d_p_btn:
        loggedin_trainer_id=st.session_state["id"]
        res=requests.delete(f"http://127.0.0.1:8000/delete_trainer/{loggedin_trainer_id}")
        st.write(res.json())
        st.rerun()

# @st.dialog("TrainerProfile")
# def CreateProfile():
#     st.subheader("Trainer_Profile_Form")

#     spec=st.text_input("Specialization",placeholder="Enter Specialization")
#     exp=st.number_input("Experience")
#     l_url=st.text_input("LinkedIn_URL",placeholder="Enter Linked url")
#     image_url=st.file_uploader("Upload Profile Image",type=["jpg","jpeg","png"])
#     btn=st.button("Create")

#     if btn:
#         file_name="trainer_profiles/"+image_url.name
#         sup_obj.storage.from_("profiles").upload(file_name,image_url.getvalue())
#         img_url=sup_obj.storage.from_("profiles").get_public_url(file_name)
#         payload={
#             "trainer_specialization": spec,
#             "trainer_experience": str(int(exp)),
#             "trainer_linked_url": l_url,
#             "trainer_id": st.session_state["id"],
#             "image_url": img_url
#         }
#         res=requests.post("http://127.0.0.1:8000/trainer_profiles_create",json=payload)
#         st.write("Status:", res.status_code)
#         st.write("Response:", res.text)
#         st.write(res)
#         main_res=res.json()

#         st.write(main_res)
#         st.rerun()
#         st.success("Profile Created Successfully")







# with cl1:
#     c_p_btn=st.button("CreateProfile")
#     if c_p_btn:
#         CreateProfile()

# with cl2:
#     u_p_btn=st.button("UpdateProfile")
#     if u_p_btn:
#         pass 

# with cl3:
#     d_p_btn=st.button("DeleteProfile")
#     if d_p_btn:
#         loggedin_trainer_id=st.session_state["id"]
#         res=requests.delete(f"http://127.0.0.1:8000/delete_trainer/{loggedin_trainer_id}")
#         st.write(res.json())      
#         st.rerun()
#         st.success("Profile Deleted Successfully")