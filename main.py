from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from logic.auth import auth_router
from db import init_db  
from logic.resource import router as resource_router
from logic.boarding import router as boarding_router

app = FastAPI(title="FastAPI App ")


origins = [
    "http://localhost:8080", 
    "http://localhost:5173", 
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"], 
    allow_headers=["*"], 
)

app.include_router(auth_router)
app.include_router(resource_router,prefix="/resources", tags=["Resources"])
app.include_router(boarding_router, prefix="/boarding", tags=["Boarding"])


@app.on_event("startup")
async def on_startup():
    await init_db() 


@app.get("/")
def health_check():
    return {"status": "ok"}

