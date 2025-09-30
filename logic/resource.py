from fastapi import APIRouter, Depends, HTTPException
from typing import List
from datetime import datetime
from models.resource import Resource, ResourceURL
from utils.jwt_util import verify_jwt
from pydantic import BaseModel, Field

router = APIRouter()

# --- Input schemas ---
class ResourceCreate(BaseModel):
    title: str = Field(..., min_length=1)
    description: str = None
    resource_urls: List[ResourceURL] = []

class ResourceUpdate(BaseModel):
    title: str = None
    description: str = None
    resource_urls: List[ResourceURL] = None

# ------------------------
# Add Resource
# ------------------------
@router.post("/add", response_model=dict)
async def add_resource(resource: ResourceCreate, current_user: str = Depends(verify_jwt)):
    resource_doc = Resource(
        title=resource.title,
        description=resource.description,
        resource_urls=resource.resource_urls,
        created_at=datetime.utcnow()
    )
    await resource_doc.insert()
    return {"msg": "Resource added successfully", "resource_id": str(resource_doc.id)}

# ------------------------
# List Resources
# ------------------------
@router.get("/get", response_model=List[Resource])
async def list_resources():
    resources = await Resource.find_all().to_list()
    return resources

# ------------------------
# Update Resource
# ------------------------
@router.put("/{resource_id}", response_model=dict)
async def update_resource(resource_id: str, resource: ResourceUpdate, current_user: str = Depends(verify_jwt)):
    resource_doc = await Resource.get(resource_id)
    if not resource_doc:
        raise HTTPException(status_code=404, detail="Resource not found")

    if resource.title is not None:
        resource_doc.title = resource.title
    if resource.description is not None:
        resource_doc.description = resource.description
    if resource.resource_urls is not None:
        resource_doc.resource_urls = resource.resource_urls

    await resource_doc.save()
    return {"msg": "Resource updated successfully"}

# ------------------------
# Delete Resource
# ------------------------
@router.delete("/{resource_id}", response_model=dict)
async def delete_resource(resource_id: str, current_user: str = Depends(verify_jwt)):
    resource_doc = await Resource.get(resource_id)
    if not resource_doc:
        raise HTTPException(status_code=404, detail="Resource not found")

    await resource_doc.delete()
    return {"msg": "Resource deleted successfully"}
