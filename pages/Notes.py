import streamlit as st
import streamlit.components.v1 as components
from urllib.parse import urlparse, unquote
from supabase import create_client

import requests
import base64

st.title("Welcome to Notes Dashboard")

SUPABASE_URL="https://bgifygubjcfiqzxosrxp.supabase.co"
SUPABASE_PUBLISHABLE_KEY="sb_publishable_R-a-QQwgCMN60AVXjdxdJw_DAbqm-Ag"

sup_obj = create_client(SUPABASE_URL,SUPABASE_PUBLISHABLE_KEY)


tab1,tab2,tab3=st.columns(3)
trainer_id=st.session_state["id"]



with tab1:
    tab1=st.button("Add Notes")
    if tab1:
        @st.dialog("Add Notes")
        def Add_Notes():
         st.subheader("Add_Notes")
         Notes_Title=st.text_input("Notes Title: ",placeholder= "Title")
         Notes_Upload=st.file_uploader("Upload Notes",type=["pdf"])
         btn=st.button("Add Notes")
         if btn:
            trainer_id = st.session_state["id"]
            file_name="Notes/"+Notes_Upload.name
            Notes=sup_obj.storage.from_("profiles").upload(file_name,Notes_Upload.getvalue(),file_options={"content-type": "application/pdf","upsert": "true"})
            Notes_Link=sup_obj.storage.from_("profiles").get_public_url(file_name)
            payload={
                "notes_title":Notes_Title,
                "notes_type":Notes_Upload.type,
                "notes_size":Notes_Upload.size,
                "notes_link":Notes_Link,
                "trainer_id":trainer_id
                }
                    
            res=requests.post("http://127.0.0.1:8000/Add_Notes",json=payload)
            main_res=res.json()
            if res.status_code == 200:
                
                st.write(main_res)
                st.success("Added Notes Successfully")
            else:
                st.error(res.text)

        Add_Notes()
@st.dialog("Update Notes", width="large")
def Update_notes():

    matched_row = sup_obj.table("notes").select("*").eq("trainer_id", st.session_state["id"]).execute()
    if matched_row.data:
        Notes_Titles = [row["notes_title"] for row in matched_row.data]
        select_Notes_To_update = st.selectbox("Select a Notes to update", Notes_Titles)
        selected_note = next(row for row in matched_row.data if row["notes_title"] == select_Notes_To_update)

        if st.button("Get Previous Notes"):
            response = requests.get(f"http://127.0.0.1:8000/get_previous_notes/{selected_note['notes_id']}",params={"trainer_id": st.session_state["id"]})
            if response.status_code == 200:
                st.pdf(response.content, height=600)
            else:
                st.error(response.text)

        new_pdf = st.file_uploader("Upload New PDF", type=["pdf"])

        if st.button("Update PDF"):
            if new_pdf:
                response = requests.put(f"http://127.0.0.1:8000/update_notes/{selected_note['notes_id']}",params={"trainer_id": st.session_state["id"]},
                    files={"file":(new_pdf.name,new_pdf.getvalue(),"application/pdf")})
                if response.status_code == 200:
                    st.success("Notes updated successfully!")
                else:
                    st.error(response.text)
            else:
                st.warning("Please upload a new PDF")
    else:
        st.info("No previous notes found.")

with tab2:
    if st.button("Update Notes"):
        Update_notes()

with tab3:
    tab3=st.button("Delete Notes")
    if tab3:
        @st.dialog("Delete A Notes")
        def Delete_Notes():
         
         List_Notes=sup_obj.table("notes").select("notes_title").eq('trainer_id',trainer_id).execute()
         Notes_name = [row["notes_title"] for row in List_Notes.data]
         Select_Notes_Delete = st.selectbox("Select Notes To Delete ",Notes_name)
         btn=st.button("Delete Notes")
         if btn:
          res=requests.delete(f"http://127.0.0.1:8000/delete_Notes/{Select_Notes_Delete}/{trainer_id}")
          st.write(res.json())      
          st.success("Deleted Successfully")

        Delete_Notes()


@st.dialog("View Notes", width="large")
def view_notes_dialog(pdf_url, notes_title):

    st.subheader(notes_title)

    response = requests.get(pdf_url)

    if response.status_code == 200:
        st.pdf(response.content, height=650)
    else:
        st.error("Unable to load PDF")
                    
st.subheader("My Uploaded Notes")

trainer_id = st.session_state["id"]

res = requests.get(f"http://127.0.0.1:8000/get_trainer_notes/{trainer_id}")

if res.status_code == 200:

    notes_data = res.json()

    if notes_data:

        for note in notes_data:

            with st.container(border=True):

                st.write("###", note["notes_title"])

                if st.button("View PDF",key=f"view_{note['notes_id']}"):
                    view_notes_dialog(note["notes_link"],note["notes_title"])

    else:
        st.info("No notes uploaded yet.")

else:
    st.error(res.text)
