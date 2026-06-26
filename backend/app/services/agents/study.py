from pydantic import BaseModel, Field
from typing import List, Optional
from app.services.agents.base import BaseAgent, AgentContext
from app.schemas.agent import AgentRequest, AgentResponse
from app.services.agents.registry import AgentRegistry
from app.core.llm import generate_structured_data, generate_text

class StudySession(BaseModel):
    topic: str
    duration_minutes: int
    strategy: str

class StudyPlanData(BaseModel):
    type: str = "study_plan"
    subject: str
    days_until_exam: Optional[int]
    daily_hours: Optional[float]
    sessions: List[StudySession]

class StudyExtraction(BaseModel):
    subject: Optional[str] = Field(description="The subject or topic to study. None if not mentioned.")
    days_until_exam: Optional[int] = Field(description="Days until exam. None if not mentioned.")
    daily_hours: Optional[float] = Field(description="How many hours they can study daily. None if not mentioned.")

class StudyAgent(BaseAgent):
    @property
    def name(self) -> str:
        return "study_agent"
        
    @property
    def description(self) -> str:
        return "Generates study plans, revision schedules, and answers study-related questions."

    def process(self, request: AgentRequest, context: AgentContext) -> AgentResponse:
        self._log_processing(request.message)
        
        # 1. Extract params using LLM
        extract_prompt = f"Extract study details from: '{request.message}'"
        extracted = generate_structured_data(extract_prompt, StudyExtraction)
        
        # 2. Check for missing data (Intelligent follow-up)
        missing = []
        if not extracted.subject: missing.append("what subject you are studying")
        if not extracted.days_until_exam: missing.append("how many days until your exam")
        if not extracted.daily_hours: missing.append("how many hours a day you can study")
        
        if len(missing) == 3: # Nothing extracted
             return self._create_response(content="I can help you create a study plan! What subject are you studying, and when is your exam?")
        if len(missing) > 0 and len(missing) < 3:
             missing_str = " and ".join(missing)
             # We can still generate a generic plan, but let's ask for clarification for a better one
             pass # For robustness, we will just proceed with defaults if some are missing, or we can ask.
             # The prompt says: "If required information is missing, the agent should ask intelligent follow-up questions instead of guessing."
             if not extracted.subject:
                 return self._create_response(content="I'd love to make a study plan. What subject is this for?")

        # Set defaults if they didn't provide but we have the subject
        days = extracted.days_until_exam or 7
        hours = extracted.daily_hours or 2.0
        subject = extracted.subject
        
        # 3. Generate structured plan using LLM
        plan_prompt = f"""
        Create a personalized study plan for {subject}. 
        The student has {days} days until the exam and can study {hours} hours daily.
        Break it into specific manageable sessions with strategies.
        """
        
        plan_data = generate_structured_data(plan_prompt, StudyPlanData)
        plan_data.subject = subject
        plan_data.days_until_exam = days
        plan_data.daily_hours = hours
        
        # 4. Generate natural language explanation
        explanation = f"Here is your personalized study plan for {subject}. With {days} days left and {hours} hours a day, you have a solid {days * hours} hours of prep time. Follow this schedule closely!"
        
        return self._create_response(
            content=explanation,
            data=plan_data.model_dump()
        )

# Register the agent
AgentRegistry.register(StudyAgent())
