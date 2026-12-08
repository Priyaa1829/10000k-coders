import streamlit as st
from supabase import create_client
import requests

st.title("My_Students")

st.divider()

SUPABASE_URL="https://bgifygubjcfiqzxosrxp.supabase.co"
SUPABASE_PUBLISHABLE_KEY="sb_publishable_R-a-QQwgCMN60AVXjdxdJw_DAbqm-Ag"

sup_obj = create_client(SUPABASE_URL,SUPABASE_PUBLISHABLE_KEY)
trainer_res = sup_obj.table("users").select("name").eq("role","Trainer").execute()

trainer_names = [row["name"] for row in trainer_res.data]

# trainer_name=sup_obj.table("users").select('name').eq("id", st.session_state["id"]).eq("role","trainer_names").execute()
# assigned_trainer_name=trainer_name.data[0]["name"]




tab1,tab2,tab3=st.columns(3)

with tab1:
    tab1=st.button("Add")
    if tab1:
        st.session_state["show_update_dialog"] = False
        st.session_state.pop("student_data", None)

        @st.dialog("Add Students")
        def Add_Students():
           st.subheader("Student_Adding_Form")
           s_name=st.text_input("Enter Student Name: ",placeholder= "Name of the Student")
           s_course=st.selectbox("Select the course",['Gen AI','Python Full Stack','Java Full Stack','Agentic AI','System Design','MERN','Data Science'])
           s_trainer_name=st.selectbox(" Assigned Trainer_name",trainer_names)
           s_email=st.text_input("Enter Student Email: ",placeholder="Student email")
           s_resume=st.file_uploader("upload your resume")
           btn=st.button("Add Student")

           if btn:
            file_name="Student_Resumes/"+s_resume.name
            sup_obj.storage.from_("profiles").upload(file_name,s_resume.getvalue())
            s_resume=sup_obj.storage.from_("profiles").get_public_url(file_name)
            trainer_Res_DB=sub_obj.table("users").select("id").eq("name",s_trainer_name).execute()
            trainer_id = trainer_Res_DB.data[0]["id"]
            payload={
                "student_name" : s_name,
                "course" : s_course,
                "trainer_name" : s_trainer_name,
                "Student_email":s_email,
                "resume":s_resume,
                "trainer_id":trainer_id
            }
            
            res=requests.post("http://127.0.0.1:8000/Add_Students",json=payload)
            main_res=res.json()
            
            st.write(main_res)
            st.success("Added Student Successfully")
            st.rerun()

        Add_Students()

with tab2:
    tab2=st.button("update")
    if tab2:
         st.session_state.pop("student_data", None)
         st.session_state["show_update_dialog"] = True
   
    if st.session_state.get("show_update_dialog", False):
        @st.dialog("Update Student")
        def Update_student():
            matched_row=sup_obj.table("my_students").select('*').eq("trainer_name",st.session_state['name'] ).execute()
            student_names = [row["student_name"] for row in matched_row.data]
            select_student_update=st.selectbox("Select a student to update",student_names)
            button=st.button("Get Student Data")
            if button:
                
                matched_student=sup_obj.table("my_students").select('*').eq("student_name", select_student_update).eq("trainer_name", st.session_state["name"]).execute()
                
                if matched_student.data:
                   st.session_state["student_data"] = matched_student.data[0]
                #    st.rerun()
            
            if "student_data" in st.session_state:
                student_data = st.session_state["student_data"]
                u_s_name=st.text_input("update name of the Student ",placeholder="Enter name:",value=student_data.get("student_name"))
                u_s_course=st.text_input("Course to update ",placeholder="Course to update:",value=student_data.get("course"))

                u_s_trainer_name=st.selectbox("Select A trainer name",trainer_names)
                if student_data.get("resume"):
                    st.image(student_data["resume"], caption="Current Resume", width=200)
                else:
                   st.info("No previous resume found")
                u_s_resume = st.file_uploader("Upload updated resume",type=["pdf"])
                btn=st.button("Update New Data")
                if btn:
                    if u_s_resume is not None:
                        file_name="trainer_profiles/"+u_s_resume.name
                        sup_obj.storage.from_("profiles").upload(file_name,u_s_resume.getvalue())
                        resumes=sup_obj.storage.from_("profiles").get_public_url(file_name)
                    payload={
                        "student_name": u_s_name,
                        "course":u_s_course,
                        "trainer_name":u_s_trainer_name,
                        "resume": resumes if u_s_resume is not None else profile.get("resumes")
                    }
                    student_id = student_data["id"]
                    logged_trainer_name=student_data["trainer_name"]
                    # trainer_id=sub_obj.table("users").select("id").eq("name",logged_trainer_name).execute
                    # trainer_id = trainer_res.data[0]["id"]
                    res=requests.put(f"http://127.0.0.1:8000/update_student_data/{student_id}/{logged_trainer_name}", json=payload)
                    if res.status_code == 200:
                      st.success("Profile Updated Successfully")
                      del st.session_state["student_data"]
                      st.session_state["show_update_dialog"] = False
                      st.rerun()
        Update_student()

with tab3:
    tab3=st.button("delete")

    if tab3:
        st.session_state["show_update_dialog"] = False
        st.session_state.pop("student_data", None)
        @st.dialog("Delete Student")

        def Delete_Student():
            student_names = sup_obj.table("my_students").select("student_name").eq("trainer_name",st.session_state['name'] ).execute()
            student_ids = sup_obj.table("my_students").select("id").execute()
            student_names = [row["student_name"] for row in student_names.data]
            st.subheader("Student_Delete_Form")
            
            if not student_names:
             st.warning("No students assigned")
             return
            students=st.selectbox("Select A student to delete",student_names)
            btn=st.button("Delete")
            if btn:
                res=requests.delete(f"http://127.0.0.1:8000/delete_student_name/{students}")
                st.write(res.json())
                st.success("Deleted successfully")
                st.rerun()
        Delete_Student()


matched_profile_row = sup_obj.table("my_students").select("*").eq("trainer_name", st.session_state["name"]).execute()
st.dataframe(matched_profile_row.data)