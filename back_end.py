
import streamlit as st
from fastapi import HTTPException
from fastapi.responses import Response
from fastapi import FastAPI, UploadFile, File, Form
from supabase import create_client
from urllib.parse import urlparse, unquote
import uuid

fastapi_obj = FastAPI()

SUPABASE_URL="https://bgifygubjcfiqzxosrxp.supabase.co"
SUPABASE_PUBLISHABLE_KEY="sb_publishable_R-a-QQwgCMN60AVXjdxdJw_DAbqm-Ag"

sup_obj = create_client(SUPABASE_URL,SUPABASE_PUBLISHABLE_KEY)



@fastapi_obj.delete("/delete_Task/{Select_task_Delete}/{trainer_id}")
def delete_task__(Select_task_Delete : str,trainer_id:str):
    res=sup_obj.table("task").select("*").eq("task_title",Select_task_Delete).eq("trainer_id",trainer_id).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="Notes not found")
    
    selected_task = res.data[0]
    
    pdf_url = selected_task["task_link"]
    
    pdf_path = unquote(urlparse(pdf_url).path.split("/public/profiles/")[-1])

    
    try:
        sup_obj.storage.from_("profiles").remove([pdf_path])

        sup_obj.table("task").delete().eq("task_id", selected_task["task_id"]).eq("trainer_id", trainer_id).execute()
    
        return {
                "message": "Task and Pdf deleted successfully"
            }
    
    except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    

@fastapi_obj.get("/get_trainer_Task/{trainer_id}")
def get_trainer_task(trainer_id: str):

    res = sup_obj.table("task").select("*").eq("trainer_id", trainer_id).execute()
    return res.data

@fastapi_obj.put("/update_task/{task_id}")
def update_task(task_id: str,trainer_id: str,file: UploadFile = File(...)):
    res = sup_obj.table("task").select("*").eq("task_id", task_id).eq("trainer_id", trainer_id).execute()

    if not res.data:
        raise HTTPException(status_code=404, detail="Notes not found")

    selected_note = res.data[0]

    pdf_url = selected_note["task_link"]

    old_pdf_path = unquote(urlparse(pdf_url).path.split("/public/profiles/")[-1])
    pdf_path = "task/" + str(uuid.uuid4()) + "_" + file.filename

    pdf_bytes = file.file.read()

    if not pdf_bytes.startswith(b"%PDF"):
        raise HTTPException(status_code=400, detail="Invalid PDF file")

    try:
        sup_obj.storage.from_("profiles").upload(pdf_path,pdf_bytes,file_options={"content-type": "application/pdf","upsert":"true"})
        new_url = sup_obj.storage.from_("profiles").get_public_url(pdf_path)
        sup_obj.table("task").update({"task_link": new_url,"task_size": len(pdf_bytes),"task_type": "application/pdf"}).eq("task_id", task_id).eq("trainer_id", trainer_id).execute()
        sup_obj.storage.from_("profiles").remove([old_pdf_path])
        return {
            "message": "Task updated successfully"
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@fastapi_obj.get("/get_previous_task/{task_id}")
def get_previous_task(task_id:str,trainer_id:str):
    res=sup_obj.table("task").select("*").eq("task_id",task_id).eq("trainer_id",trainer_id).execute()

    if not res.data:
        raise HTTPException(status_code=404, detail="Notes not found")
    selected_note = res.data[0]
    pdf_url = selected_note["task_link"]
    pdf_path = unquote(urlparse(pdf_url).path.split("/public/profiles/")[-1])

    try:
        pdf_bytes = sup_obj.storage.from_("profiles").download(pdf_path)

        return Response(content=pdf_bytes,media_type="application/pdf",headers={"Content-Disposition": "inline"})

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))











@fastapi_obj.post("/Add_Task")
def Add_Task(data:dict):
    res=sup_obj.table("task").insert(data).execute()

    return{
        "msg":"Added Successfully"
    }


@fastapi_obj.get("/get_trainer_notes/{trainer_id}")
def get_trainer_notes(trainer_id: str):

    res = sup_obj.table("notes").select("*").eq("trainer_id", trainer_id).execute()
    return res.data

@fastapi_obj.put("/update_notes/{notes_id}")
def update_notes(notes_id: str,trainer_id: str,file: UploadFile = File(...)):
    res = sup_obj.table("notes").select("*").eq("notes_id", notes_id).eq("trainer_id", trainer_id).execute()

    if not res.data:
        raise HTTPException(status_code=404, detail="Notes not found")

    selected_note = res.data[0]

    pdf_url = selected_note["notes_link"]

    old_pdf_path = unquote(urlparse(pdf_url).path.split("/public/profiles/")[-1])
    pdf_path = "task/" + str(uuid.uuid4()) + "_" + file.filename

    pdf_bytes = file.file.read()

    if not pdf_bytes.startswith(b"%PDF"):
        raise HTTPException(status_code=400, detail="Invalid PDF file")

    try:
        sup_obj.storage.from_("profiles").update(pdf_path,pdf_bytes,file_options={"content-type": "application/pdf"})
        new_url = sup_obj.storage.from_("profiles").get_public_url(pdf_path)
        sup_obj.table("notes").update({"notes_link":new_url,"notes_size": len(pdf_bytes),"notes_type": "application/pdf"}).eq("notes_id", notes_id).eq("trainer_id", trainer_id).execute()

        return {
            "message": "Notes updated successfully"
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@fastapi_obj.get("/get_previous_notes/{notes_id}")
def get_previous_notes(notes_id:str,trainer_id:str):
    res=sup_obj.table("notes").select("*").eq("notes_id",notes_id).eq("trainer_id",trainer_id).execute()

    if not res.data:
        raise HTTPException(status_code=404, detail="Notes not found")
    selected_note = res.data[0]
    pdf_url = selected_note["notes_link"]
    pdf_path = unquote(urlparse(pdf_url).path.split("/public/profiles/")[-1])

    try:
        pdf_bytes = sup_obj.storage.from_("profiles").download(pdf_path)

        return Response(content=pdf_bytes,media_type="application/pdf",headers={"Content-Disposition": "inline"})

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@fastapi_obj.delete("/delete_Notes/{Select_Notes_Delete}/{trainer_id}")
def delete_student__(Select_Notes_Delete : str,trainer_id:str):
    res=sup_obj.table("notes").delete().eq("notes_title",Select_Notes_Delete).eq("trainer_id",trainer_id).execute()
    if not res.data:
            raise HTTPException(status_code=404, detail="Notes not found")
        
    selected_notes = res.data[0]
        
    pdf_url = selected_notes["notes_link"]
        
    pdf_path = unquote(urlparse(pdf_url).path.split("/public/profiles/")[-1])
    
        
    try:
            sup_obj.storage.from_("profiles").remove([pdf_path])
    
            sup_obj.table("notes").delete().eq("notes_id", selected_task["notes_id"]).eq("trainer_id", trainer_id).execute()
        
            return {
                    "message": "Task and Pdf deleted successfully"
                }
        
    except Exception as e:
                raise HTTPException(status_code=500, detail=str(e))
        
    

@fastapi_obj.post("/Add_Notes")
def Add_Notes(incoming_notes_data:dict):
    res=sup_obj.table("notes").insert(incoming_notes_data).execute()
    
    return{
        "Message":"Added Successfully"
    }


@fastapi_obj.put("/update_student_data/{id}/{logged_trainer_name}")
def update_profile(id:str,logged_trainer_name:str,data:dict):
    res=sup_obj.table("my_students").update(data).eq("id", id).eq("trainer_name", logged_trainer_name).execute()
    if res.data:
        return {"msg": "Student updated successfully"}
    return{
        "msg":"student updated successfully....."
    }

@fastapi_obj.delete("/delete_student_name/{Delete_students}")
def delete_student__(Delete_students : str):
    res=sup_obj.table("my_students").delete().eq("student_name",Delete_students).execute()
    return{
        "message":"deleted Successfully"
    }
    

@fastapi_obj.post("/Add_Students")
def my_students(incoming_data_from_My_students : dict):
    res=sup_obj.table("my_students").insert(incoming_data_from_My_students).execute()
    return{
        "message":"Added Successfully"
    }

@fastapi_obj.get("/Trainer_dashboard/{id}")
def trainer_dashboard(id: str):

    res = sup_obj.table("trainer_profiles0").select("*").eq("trainer_id", id).execute()

    return{
        "message": "success",
        "data": res.data
    }


    if not res.data:
        return {"message": "Profile not found"}

    return res.data[0]


@fastapi_obj.put("/update_profile/{id}")
def update_profile(id :str,data: dict):
    sup_obj.table("trainer_profiles0").update(data).eq("trainer_id", id).execute()
    

@fastapi_obj.delete("/delete_trainer/{loggedin_trainer_id}")
def delete_trainer__(loggedin_trainer_id : str):
    sup_obj.table("users").delete().eq("id",loggedin_trainer_id).execute()
    return {
        "msg":"trainer deleted successfully....."
    }

@fastapi_obj.post("/trainer_profiles_create")
def create_profile(incoming_data_from_create_profile_dailog_box:dict):
    res_from_trainer_profiles_table=sup_obj.table("trainer_profiles0").insert(incoming_data_from_create_profile_dailog_box).execute()
    print(res_from_trainer_profiles_table)
    main_res=res_from_trainer_profiles_table.data[0]
    return {
        "spec":main_res["trainer_specialization"],
        "exp":main_res["trainer_experience"],
        "url":main_res["trainer_linked_url"],
        "img":main_res["image_url"]
    }


@fastapi_obj.post("/login")
def login__(incoming_data_from_login_form: dict):

    matched_row_from_table = (
        sup_obj.table("users")
        .select("*")
        .eq("name", incoming_data_from_login_form["name"])
        .eq("email", incoming_data_from_login_form["email"])
        .eq("password", incoming_data_from_login_form["password"])
        .eq("role", incoming_data_from_login_form["role"])
        .execute()
    )

    print(matched_row_from_table, "matched row")

    list__ = matched_row_from_table.data

    if list__:
        return {
            "message": "login successful",
            "id": list__[0]["id"],
            "name": list__[0]["name"],
            "role": list__[0]["role"],
            "email": list__[0]["email"]
        }

    else:
        return {
            "message": "Invalid email or password"
        }



@fastapi_obj.post("/registration")
def reg__(
    name: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    role: str = Form(...),
    profile_image: UploadFile = File(...)
):

    
    image_data = profile_image.file.read()
    extension = profile_image.filename.split(".")[-1]
    image_name = f"{uuid.uuid4()}.{extension}"

    
    sup_obj.storage.from_("profiles").upload(
        image_name,
        image_data,
        file_options={
            "content-type": profile_image.content_type
        }
    )

   
    image_url = sup_obj.storage.from_(
        "profiles"
    ).get_public_url(image_name)

    
    res_from_table = sup_obj.table("users").insert({
        "name": name,
        "email": email,
        "password": password,
        "role": role,
        "profile_image": image_url
    }).execute()

    print(res_from_table, "registration response")

    if res_from_table.data:
        return {
            "message": "successfully registered",
            "profile_image": image_url
        }

    else:
        return {
            "message": "Registration failed"
        }
