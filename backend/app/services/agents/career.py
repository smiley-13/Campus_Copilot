from pydantic import BaseModel, Field
from typing import List, Optional
from app.services.agents.base import BaseAgent, AgentContext
from app.schemas.agent import AgentRequest, AgentResponse
from app.services.agents.registry import AgentRegistry
from app.core.llm import generate_structured_data

class CareerRoadmapStep(BaseModel):
    step: str
    description: str

class CareerData(BaseModel):
    type: str = "career"
    focus_area: str = Field(description="The main focus area (e.g. Resume, Interview, General Career)")
    skill_gaps: List[str] = Field(description="Identified skills to improve")
    roadmap: List[CareerRoadmapStep] = Field(description="Steps to achieve the goal")
    recommended_resources: List[str] = Field(description="Recommended tools or books")

class CareerExtraction(BaseModel):
    goal: Optional[str] = Field(description="The user's career goal (e.g. software engineer, data scientist)")
    current_skills: Optional[List[str]] = Field(description="Skills the user already has")

class CareerAgent(BaseAgent):
    @property
    def name(self) -> str:
        return "career_agent"
        
    @property
    def description(self) -> str:
        return "Provides structured resume feedback, skill gap analysis, and placement roadmaps using Gemini."

    def process(self, request: AgentRequest, context: AgentContext) -> AgentResponse:
        self._log_processing(request.message)
        
        # 1. Extraction for intelligent follow-up
        extract_prompt = f"Extract career details: '{request.message}'"
        extracted = generate_structured_data(extract_prompt, CareerExtraction)
        
        if not extracted.goal:
            return self._create_response(content="I'd love to help you prep for placements! What specific role or field are you aiming for (e.g., Software Engineering, Data Science)?")
            
        # 2. Structured LLM Generation
        plan_prompt = f"""
        Act as a top-tier Career Coach. The student's goal is: {extracted.goal}.
        Their current skills are: {", ".join(extracted.current_skills) if extracted.current_skills else "Unknown"}.
        Analyze their skill gaps, provide a placement roadmap, and recommend resources.
        Format exactly as the schema requires.
        """
        
        career_data = generate_structured_data(plan_prompt, CareerData)
        
        content = f"Here is your personalized career roadmap for {extracted.goal}. Focus on closing your skill gaps in {', '.join(career_data.skill_gaps)}."
        
        return self._create_response(content=content, data=career_data.model_dump())

# Register the agent
AgentRegistry.register(CareerAgent())
