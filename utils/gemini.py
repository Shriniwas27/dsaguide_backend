import google.generativeai as genai
import json
from pydantic import TypeAdapter, ValidationError
from typing import List
from models.problem import Problem
from db import settings 


genai.configure(api_key=settings.GEMINI_API_KEY)

def generate_problems(qas: List[dict]) -> List[Problem]:
    """
    Generates a list of learning problems based on user's Q&As using the Gemini API.
    """
    
    model = genai.GenerativeModel('gemini-1.5-flash-latest')


    prompt_parts = [
        "Based on the following questions and answers about a user's skill level, goals, and available time, "
        "generate a comprehensive, personalized learning roadmap. Create as many practice problems as you think would be best for the student, considering their timeframe and goals.",
        "\n--- User's Input ---"
    ]
    for i, qa in enumerate(qas, 1):
        prompt_parts.append(f"Q{i}: {qa['question']}\nA{i}: {qa['answer']}")
    
    prompt_parts.append("\n--- Instructions ---")
    prompt_parts.append(
        "Please provide the output as a single, valid JSON array of objects. "
        "Each object in the array must contain the following keys: "
        "'title' (string), 'description' (string), 'difficulty' (string, e.g., 'Easy', 'Medium', 'Hard'), "
        "'topic' (string, e.g., 'Arrays', 'Graphs'), and 'platform' (string, e.g., 'LeetCode', 'Codeforces')."
        "\nDo not include any text or formatting outside of the JSON array. The number of problems should be appropriate for the user's provided details."
    )
    
    prompt = "\n".join(prompt_parts)

 
    try:
        response = model.generate_content(prompt)
        
     
        json_text = response.text.strip().replace('```json', '').replace('```', '').strip()
        
       
        problem_adapter = TypeAdapter(List[Problem])
        validated_problems = problem_adapter.validate_json(json_text)
        
        return validated_problems

    except (ValueError, json.JSONDecodeError, ValidationError) as e:
        print(f"Error parsing Gemini response: {e}")
        return []
    except Exception as e:
        print(f"An unexpected error occurred with the Gemini API: {e}")
        return []
