from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
from bson import ObjectId
from .db import db
from .security import get_current_user_id

router = APIRouter(prefix="/tasks", tags=["tasks"])

class TaskIn(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    description: Optional[str] = ""
    due_date: Optional[str] = None
    is_done: bool = False

def to_task_out(doc) -> dict:
    return {
        "id": str(doc["_id"]),
        "title": doc["title"],
        "description": doc.get("description", ""),
        "due_date": doc.get("due_date"),
        "is_done": doc.get("is_done", False)
    }

@router.get("")
async def list_tasks(user_id: str = Depends(get_current_user_id)):
    cursor = db.tasks.find({"owner_id": user_id})
    return [to_task_out(d) async for d in cursor]

@router.post("")
async def create_task(body: TaskIn, user_id: str = Depends(get_current_user_id)):
    doc = body.model_dump()
    doc["owner_id"] = user_id
    res = await db.tasks.insert_one(doc)
    doc["_id"] = res.inserted_id
    return to_task_out(doc)

@router.put("/{task_id}")
async def update_task(task_id: str, body: TaskIn, user_id: str = Depends(get_current_user_id)):
    q = {"_id": ObjectId(task_id), "owner_id": user_id}
    upd = {"$set": body.model_dump()}
    result = await db.tasks.update_one(q, upd)
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Task not found")
    doc = await db.tasks.find_one(q)
    return to_task_out(doc)

@router.delete("/{task_id}")
async def delete_task(task_id: str, user_id: str = Depends(get_current_user_id)):
    result = await db.tasks.delete_one({"_id": ObjectId(task_id), "owner_id": user_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Task not found")
    return {"deleted": True}
