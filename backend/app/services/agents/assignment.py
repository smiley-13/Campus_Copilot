from pydantic import BaseModel, Field
from typing import Optional
from app.services.agents.base import BaseAgent, AgentContext
from app.schemas.agent import AgentRequest, AgentResponse
from app.services.agents.registry import AgentRegistry
from app.core.llm import generate_structured_data

class AssignmentExtraction(BaseModel):
    title: Optional[str] = Field(description="The title or subject of the assignment")
    due_in_days: Optional[int] = Field(description="Number of days until it is due")
    estimated_hours: Optional[float] = Field(description="Estimated hours of effort required")
    importance_1_to_5: Optional[int] = Field(description="Importance score from 1 to 5")

class AssignmentAgent(BaseAgent):
    @property
    def name(self) -> str:
        return "assignment_agent"
        
    @property
    def description(self) -> str:
        return "Tracks assignments, prioritizes deadlines, and calculates urgency scores deterministically."

    def process(self, request: AgentRequest, context: AgentContext) -> AgentResponse:
        self._log_processing(request.message)
        
        # 1. Extract params using LLM
        extract_prompt = f"Extract assignment details from: '{request.message}'"
        extracted = generate_structured_data(extract_prompt, AssignmentExtraction)
        
        # 2. Check missing fields
        missing = []
        if not extracted.title: missing.append("what the assignment is")
        if extracted.due_in_days is None: missing.append("when it is due")
        
        if missing:
            missing_str = " and ".join(missing)
            return self._create_response(content=f"I can help schedule that. Please tell me {missing_str}.")
            
        # Defaults for optional fields
        hours = extracted.estimated_hours or 2.0
        importance = extracted.importance_1_to_5 or 3
        days = extracted.due_in_days if extracted.due_in_days > 0 else 0.1 # avoid div by zero
        
        # 3. Deterministic Priority Math
        # Priority Score = (Importance * Effort) / (Days until due)
        priority_score = (importance * hours) / days
        
        if priority_score > 10 or days < 2:
            urgency = "High"
        elif priority_score > 3:
            urgency = "Medium"
        else:
            urgency = "Low"
            
        daily_breakdown = round(hours / max(1, math.floor(days)), 1)
        
        data = {
            "type": "assignment",
            "title": extracted.title,
            "due_in_days": extracted.due_in_days,
            "estimated_hours": hours,
            "importance": importance,
            "priority_score": round(priority_score, 2),
            "urgency": urgency,
            "daily_hours_needed": daily_breakdown
        }
        
        content = f"Your assignment '{extracted.title}' has been categorized as {urgency} urgency. You should dedicate about {daily_breakdown} hours per day to finish it on time."
        
        return self._create_response(content=content, data=data)

# Register the agent
import math
AgentRegistry.register(AssignmentAgent())
