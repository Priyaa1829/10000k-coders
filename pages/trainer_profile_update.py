
import streamlit as st
import requests
from supabase import create_client  


SUPABASE_URL="https://bgifygubjcfiqzxosrxp.supabase.co"
SUPABASE_PUBLISHABLE_KEY="sb_publishable_R-a-QQwgCMN60AVXjdxdJw_DAbqm-Ag"

sup_obj = create_client(SUPABASE_URL,SUPABASE_PUBLISHABLE_KEY)


st.title("Update Profile Page")


st.write("Trainer ID:", st.session_state["id"])

@st.dialog("UpdateProfile")
def update_profile_form():
   profile_data=requests.get(f"http://127.0.0.1:8000/Trainer_dashboard/{st.session_state['id']}")
   profile = profile_data.json()["data"][0]
   st.subheader("Update Trainer Profile Form")
   spec=st.text_input("Specialization",placeholder="Enter Specialization",value=profile.get("trainer_specialization"))
   exp=st.number_input("Experience",min_value=0, value=int(profile.get("trainer_experience") or 0))
   l_url=st.text_input("LinkedIn_URL",placeholder="Enter Linked url",value=profile.get("trainer_linked_url"))
   if profile.get("image_url"):
    st.image(profile["image_url"], caption="Current Profile Image", width=200)
   else:
    st.info("No previous profile image found")
   update_img_url = st.file_uploader("Upload New Profile Image",type=["jpg", "jpeg", "png"])
   bt=st.button("Update")

   if bt:
      if update_img_url is not None:
               file_name="trainer_profiles/"+update_img_url.name
               sup_obj.storage.from_("profiles").upload(file_name,update_img_url.getvalue())
               img_url=sup_obj.storage.from_("profiles").get_public_url(file_name)
               
      payload={
      "trainer_specialization": spec,
      "trainer_experience": str(int(exp)),
      "trainer_linked_url": l_url,
      "trainer_id": st.session_state["id"],
      "image_url": img_url if update_img_url is not None else profile.get("image_url")
      }
      res=requests.put(f"http://127.0.0.1:8000/update_profile/{st.session_state['id']}", json=payload)
      st.write(res.json())
      st.success("Profile Updated Successfully")
      st.rerun()
      st.error(res.text)


update_profile_form()

trainer_id = st.session_state["id"]
profile_res = requests.get(
    f"http://127.0.0.1:8000/Trainer_dashboard/{trainer_id}"
)

profile = profile_res.json()["data"][0]

st.write("Specialization:", profile.get("trainer_specialization"))
st.write("Experience:", profile.get("trainer_experience"))
st.write("LinkedIn:", profile.get("trainer_linked_url"))

if profile.get("image_url"):
   st.image(profile["image_url"], width=200)

st.success("Profile Updated Successfully")