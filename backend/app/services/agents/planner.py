import logging
from app.services.agents.base import BaseAgent, AgentContext
from app.schemas.agent import AgentRequest, AgentResponse, PlannerClassification
from app.services.agents.registry import AgentRegistry
from app.core.llm import generate_structured_data

# Import all agents so they register themselves
import app.services.agents.study
import app.services.agents.attendance
import app.services.agents.assignment
import app.services.agents.career
import app.services.agents.general

logger = logging.getLogger(__name__)

class PlannerAgent(BaseAgent):
    """
    The main orchestrator.
    Receives all requests, determines multiple intents via Gemini, 
    routes to the correct specialized agents, and merges responses.
    """
    @property
    def name(self) -> str:
        return "planner_agent"
        
    @property
    def description(self) -> str:
        return "Central orchestrator that detects intent and routes requests to specialized agents."

    def _classify_intents(self, message: str) -> PlannerClassification:
        logger.info(f"[PlannerAgent] Classifying intent for message: '{message}'")
        
        prompt = f"""
        You are the Planner Agent for CampusCopilot.
        Analyze the user's message and determine the intents.
        Route to the appropriate agents from this list:
        - study_agent: exams, studying, learning, revision
        - attendance_agent: missing classes, attendance percentage
        - assignment_agent: homework, projects, deadlines
        - career_agent: resume, interview, placement, jobs
        - general_agent: greetings, unrelated chat
        
        A user message might have multiple intents (e.g. "I have an exam and low attendance").
        Route to multiple agents if needed.
        
        User Message: "{message}"
        """
        
        try:
            classification = generate_structured_data(prompt, PlannerClassification)
            # Ensure general_agent is used if empty
            if not classification.target_agents:
                classification.target_agents = ["general_agent"]
                classification.intents = ["general_conversation"]
            return classification
        except Exception as e:
            logger.error(f"[PlannerAgent] Classification failed: {e}")
            return PlannerClassification(intents=["general_conversation"], target_agents=["general_agent"])

    def process(self, request: AgentRequest, context: AgentContext) -> AgentResponse:
        self._log_processing("Orchestrating request")
        
        # 1. Intent Classification via LLM
        classification = self._classify_intents(request.message)
        logger.info(f"[PlannerAgent] Classification: {classification.model_dump()}")
        
        sub_responses = []
        
        # 2. Delegation to Specialized Agents
        for agent_name in classification.target_agents:
            target_agent = AgentRegistry.get_agent(agent_name)
            if not target_agent:
                logger.error(f"[PlannerAgent] Unknown agent '{agent_name}'.")
                continue
                
            logger.info(f"[PlannerAgent] Delegating to {target_agent.name}")
            try:
                response = target_agent.process(request, context)
                sub_responses.append(response)
            except Exception as e:
                logger.error(f"[PlannerAgent] Agent {agent_name} failed: {e}")
                sub_responses.append(AgentResponse(
                    agent_name=agent_name,
                    content=f"Sorry, {agent_name} encountered an error.",
                    confidence=0.0
                ))
                
        # 3. Merge Responses
        if len(sub_responses) == 1:
            # If only one agent responded, we can just return it, 
            # but wrapping it keeps the UI rendering consistent.
            content = sub_responses[0].content
        else:
            content = "Here is what I found for your requests:"
            
        return AgentResponse(
            agent_name=self.name,
            content=content,
            sub_responses=sub_responses
        )
