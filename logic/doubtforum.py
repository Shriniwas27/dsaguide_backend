from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

from models.question import Question
from models.answer import Answer
from utils.jwt_util import verify_jwt

router = APIRouter()

# ------------------------
# Question Routes
# ------------------------

# --- Input schema for posting a question ---
class QuestionCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)

@router.post("/questions/", tags=["Questions"], response_model=dict)
async def post_question(
    question: QuestionCreate,
    current_user: str = Depends(verify_jwt)
):
    try:
        # Create Question document
        question_doc = Question(
            title=question.title,
            user_id=current_user,
            created_at=datetime.utcnow()
        )
        await question_doc.insert()
        return {"msg": "Question posted successfully", "question_id": str(question_doc.id)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ------------------------
# Answer Routes
# ------------------------

# --- Input schema for posting an answer ---
class AnswerCreate(BaseModel):
    question_id: str
    content: str = Field(..., min_length=1)

@router.post("/answers/", tags=["Answers"], response_model=dict)
async def post_answer(
    answer: AnswerCreate,
    current_user: str = Depends(verify_jwt)
):
    
    question = await Question.get(answer.question_id)
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")

    
    answer_doc = Answer(
        content=answer.content,
        question_id=answer.question_id,
        user_id=current_user,
        created_at=datetime.utcnow()
    )
    await answer_doc.insert()

    return {"msg": "Answer posted successfully", "answer_id": str(answer_doc.id)}
