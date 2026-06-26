import os
import json
from google import genai
from google.genai import types
from app.core.config import settings

def get_gemini_client():
    api_key = settings.GEMINI_API_KEY
    if not api_key:
        raise ValueError("GEMINI_API_KEY is not set in environment variables.")
    return genai.Client(api_key=api_key)

def generate_structured_data(prompt: str, schema_class, model: str = "gemini-2.5-pro"):
    """
    Calls Gemini API and enforces a Pydantic schema response.
    """
    client = get_gemini_client()
    
    response = client.models.generate_content(
        model=model,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=schema_class,
            temperature=0.2,
        ),
    )
    
    # Parse the returned JSON string into the Pydantic model
    # Gemini returns raw JSON text that matches the schema
    result_dict = json.loads(response.text)
    return schema_class(**result_dict)

def generate_text(prompt: str, model: str = "gemini-2.5-pro") -> str:
    """
    Standard text generation call.
    """
    client = get_gemini_client()
    response = client.models.generate_content(
        model=model,
        contents=prompt,
    )
    return response.text
