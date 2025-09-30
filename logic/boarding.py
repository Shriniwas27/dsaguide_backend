from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from models.problem import Problem  
from utils.jwt_util import verify_jwt  
from utils.gemini import generate_problems  

router = APIRouter(prefix="/roadmap", tags=["Roadmap"])

# --- Pydantic Schemas ---

class QuestionAnswer(BaseModel):
    question: str = Field(..., min_length=1)
    answer: str = Field(..., min_length=1)

class ProblemRoadmapRequest(BaseModel):
    qas: List[QuestionAnswer]

class GeneratedProblem(BaseModel):
    title: str
    description: Optional[str] = None
    difficulty: Optional[str] = None
    topic: Optional[str] = None
    platform: Optional[str] = None

# --- API Routes ---

@router.post("/", response_model=List[GeneratedProblem], status_code=201)
async def generate_problem_roadmap(
    request: ProblemRoadmapRequest,
    current_user_id: str = Depends(verify_jwt) 
):
    """
    Generates a new problem roadmap based on user answers, saves it, and returns it.
    """
    
    qas_list = [{"question": qa.question, "answer": qa.answer} for qa in request.qas]

    
    try:
        generated = generate_problems(qas_list)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating roadmap: {str(e)}")

    
    problem_docs = []
    for prob_data in generated:
        problem_doc = Problem(
            title=prob_data.title,
            description=prob_data.description,
            difficulty=prob_data.difficulty,
            topic=prob_data.topic,
            platform=prob_data.platform,
            user_id=current_user_id,
            created_at=datetime.utcnow()
        )
        await problem_doc.insert()
        problem_docs.append(problem_doc)

    
    return [GeneratedProblem(**p.dict()) for p in problem_docs]


@router.get("/", response_model=List[GeneratedProblem])
async def get_user_roadmap(current_user_id: str = Depends(verify_jwt)):
    """
    Fetches the existing problem roadmap for the authenticated user.
    """
    
    user_problems = await Problem.find(Problem.user_id == current_user_id).to_list()

    if not user_problems:
      
        return []

    return [GeneratedProblem(**p.dict()) for p in user_problems]