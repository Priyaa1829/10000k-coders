import streamlit as st
import streamlit.components.v1 as components
from urllib.parse import urlparse, unquote
from supabase import create_client
import requests
import base64

st.title("Welcome to Task Dashboard")

SUPABASE_URL="https://bgifygubjcfiqzxosrxp.supabase.co"
SUPABASE_PUBLISHABLE_KEY="sb_publishable_R-a-QQwgCMN60AVXjdxdJw_DAbqm-Ag"

sup_obj = create_client(SUPABASE_URL,SUPABASE_PUBLISHABLE_KEY)


tab1,tab2,tab3=st.columns(3)
trainer_id=st.session_state["id"]


with tab1:
    tab1=st.button("Add Task")
    if tab1:
        @st.dialog("Add Task")
        def Add_Task():
         st.subheader("Add_Task")
         Task_Title=st.text_input("Task Title: ",placeholder= "Title")
         Task_Upload=st.file_uploader("Task Upload as a Pdf",type=["pdf"])
         btn=st.button("Add Task")
         if btn:
            trainer_id = st.session_state["id"]
            file_name="task/"+Task_Upload.name
            Task__=sup_obj.storage.from_("profiles").upload(file_name,Task_Upload.getvalue(),file_options={"content-type": "application/pdf","upsert": "true"})
            Task_Link=sup_obj.storage.from_("profiles").get_public_url(file_name)
            payload={
                "task_title":Task_Title,
                "task_type":Task_Upload.type,
                "task_size":Task_Upload.size,
                "task_link":Task_Link,
                "trainer_id":trainer_id
                }
                    
            res=requests.post("http://127.0.0.1:8000/Add_Task",json=payload)
            main_res=res.json()
            if res.status_code == 200:
                
                st.write(main_res)
                st.success("Added Task Successfully")
            else:
                st.error(res.text)

        Add_Task()

@st.dialog("Update Task", width="large")
def Update_task():

    matched_row = sup_obj.table("task").select("*").eq("trainer_id", st.session_state["id"]).execute()
    if matched_row.data:
        u_task_title = [row["task_title"] for row in matched_row.data]
        select_task_To_update = st.selectbox("Select a task to update", u_task_title)
        selected_task = next(row for row in matched_row.data if row["task_title"] == select_task_To_update)

        if st.button("Get Previous Task"):
            response = requests.get(f"http://127.0.0.1:8000/get_previous_task/{selected_task['task_id']}",params={"trainer_id": st.session_state["id"]})
            if response.status_code == 200:
                st.pdf(response.content, height=600)
            else:
                st.error(response.text)

        new_pdf = st.file_uploader("Upload New Task PDF", type=["pdf"])

        if st.button("Update Task PDF"):
            if new_pdf:
                response = requests.put(f"http://127.0.0.1:8000/update_task/{selected_task['task_id']}",params={"trainer_id": st.session_state["id"]},
                    files={"file":(new_pdf.name,new_pdf.getvalue(),"application/pdf")})
                if response.status_code == 200:
                    st.success("Task updated successfully!")
                else:
                    st.error(response.text)
            else:
                st.warning("Please upload a new task PDF")
    else:
        st.info("No previous task found.")

with tab2:
    if st.button("Update Task"):
        Update_task()

with tab3:
    tab3=st.button("Delete Task")
    if tab3:
        @st.dialog("Delete A Task")
        def Delete_Task():
         
         List_task=sup_obj.table("task").select("task_title").eq('trainer_id',trainer_id).execute()
         task_name = [row["task_title"] for row in List_task.data]
         Select_task_Delete = st.selectbox("Select task To Delete ",task_name)
         btn=st.button("Delete Task")
         if btn:
          res=requests.delete(f"http://127.0.0.1:8000/delete_Task/{Select_task_Delete}/{trainer_id}/")
          st.write(res.json())      
          st.success("Deleted Successfully")
          st.rerun()
        Delete_Task()


@st.dialog("View Task", width="large")
def view_task_dialog(pdf_url, task_title):

    st.subheader(task_title)

    response = requests.get(pdf_url)

    if response.status_code == 200:
        st.pdf(response.content, height=650)
    else:
        st.error("Unable to load PDF")
                    
st.subheader("My Uploaded Tasks")

trainer_id = st.session_state["id"]

res = requests.get(f"http://127.0.0.1:8000/get_trainer_Task/{trainer_id}")

if res.status_code == 200:

    task_data = res.json()

    if task_data:

        for task in task_data:

            with st.container(border=True):

                st.write("###", task["task_title"])

                if st.button("View task PDF",key=f"view_{task['task_id']}"):
                    view_task_dialog(task["task_link"],task["task_title"])

    else:
        st.info("No task uploaded yet.")

else:
    st.error(res.text)
