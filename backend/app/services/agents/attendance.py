from pydantic import BaseModel, Field
from typing import Optional
import math
from app.services.agents.base import BaseAgent, AgentContext
from app.schemas.agent import AgentRequest, AgentResponse
from app.services.agents.registry import AgentRegistry
from app.core.llm import generate_structured_data

class AttendanceExtraction(BaseModel):
    total_classes: Optional[int] = Field(description="Total number of classes held so far")
    classes_attended: Optional[int] = Field(description="Number of classes the student has attended")
    current_percentage: Optional[float] = Field(description="Current attendance percentage if explicitly stated")

class AttendanceAgent(BaseAgent):
    @property
    def name(self) -> str:
        return "attendance_agent"
        
    @property
    def description(self) -> str:
        return "Calculates attendance percentage, predicts shortages, and recommends recovery plans using deterministic math."

    def process(self, request: AgentRequest, context: AgentContext) -> AgentResponse:
        self._log_processing(request.message)
        
        # 1. Extract params using LLM
        extract_prompt = f"Extract attendance data from the following message: '{request.message}'. Look for total classes held, classes attended, or current percentage."
        extracted = generate_structured_data(extract_prompt, AttendanceExtraction)
        
        total = extracted.total_classes
        attended = extracted.classes_attended
        percent = extracted.current_percentage
        
        # 2. Check for missing data intelligently
        if total is None and attended is None and percent is None:
            return self._create_response(content="I can calculate your attendance shortage. Could you tell me how many classes you've attended out of the total held, or your current percentage?")
            
        if percent is not None and (total is None or attended is None):
            # We have percentage, but need total to do exact math. We can assume 100 for theoretical math.
            if total is None: total = 100
            attended = int((percent / 100.0) * total)
            
        if attended is not None and total is None:
            return self._create_response(content=f"You've attended {attended} classes, but how many total classes have been held so far?")

        # 3. Deterministic Math (No LLM Guessing)
        current_perc = (attended / total) * 100 if total > 0 else 100.0
        target_perc = 75.0
        
        classes_needed = 0
        can_miss = 0
        
        if current_perc < target_perc:
            # Formula: (attended + x) / (total + x) = 0.75
            # attended + x = 0.75 * total + 0.75 * x
            # 0.25 * x = 0.75 * total - attended
            # x = (0.75 * total - attended) / 0.25
            classes_needed = math.ceil((0.75 * total - attended) / 0.25)
            if classes_needed < 0: classes_needed = 0
        else:
            # Formula: attended / (total + y) = 0.75
            # total + y = attended / 0.75
            # y = (attended / 0.75) - total
            can_miss = math.floor((attended / 0.75) - total)
            if can_miss < 0: can_miss = 0

        # 4. Format Output
        data = {
            "type": "attendance",
            "current_percentage": round(current_perc, 2),
            "total_classes": total,
            "classes_attended": attended,
            "classes_needed": classes_needed,
            "can_miss": can_miss,
            "status": "shortage" if current_perc < target_perc else "safe"
        }
        
        if current_perc < target_perc:
            content = f"Your current attendance is {current_perc:.1f}%. You are below the 75% threshold. You need to attend the next {classes_needed} consecutive classes to recover."
        else:
            content = f"Your attendance is healthy at {current_perc:.1f}%. You can safely miss {can_miss} classes and stay above 75%."
            
        return self._create_response(content=content, data=data)

# Register the agent
AgentRegistry.register(AttendanceAgent())
