import streamlit as st

SUPABASE_URL="https://bgifygubjcfiqzxosrxp.supabase.co"
SUPABASE_PUBLISHABLE_KEY="sb_publishable_R-a-QQwgCMN60AVXjdxdJw_DAbqm-Ag"

sup_obj = create_client(SUPABASE_URL,SUPABASE_PUBLISHABLE_KEY)

image_url=st.file_uploader("Upload Profile Image",type=["jpg","jpeg","png"])
if image_url:
    st.image(image_url,width=200)
    st.write(image_url.name)

button=st.button("Upload Profile Image")

if button:
    file_name="trainer_profile_pics/"+image_url.name
    sup_obj.storage.from_("profiles").upload(file_name,image_url.getvalue())
    img_url=sup_obj.storage.from_("profiles").get_public_url(file_name)

    st.write("Image uploaded successfully")
