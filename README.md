# CampusCopilot

CampusCopilot is an AI Student Success Agent that helps students manage studies, assignments, attendance, exams, resumes, and placements.

## Multi-Agent Architecture

CampusCopilot uses a central orchestrator pattern to route user intents to specialized agents. This is built to integrate with Google's Agent Development Kit (ADK).

### Sequence Diagram

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant PlannerAgent
    participant AgentRegistry
    participant SpecializedAgent
    
    User->>Frontend: Send message ("I have a math assignment due")
    Frontend->>PlannerAgent: POST /api/chat { message: "..." }
    
    Note over PlannerAgent: Intent Classification & Routing
    PlannerAgent->>PlannerAgent: Detect intent = "assignment_management"
    PlannerAgent->>PlannerAgent: Determine target = "assignment_agent"
    
    PlannerAgent->>AgentRegistry: get_agent("assignment_agent")
    AgentRegistry-->>PlannerAgent: AssignmentAgent instance
    
    PlannerAgent->>SpecializedAgent: process(request, context)
    
    Note over SpecializedAgent: Execute domain-specific logic
    SpecializedAgent-->>PlannerAgent: AgentResponse(content, data)
    
    PlannerAgent-->>Frontend: AgentResponse(content, data)
    Frontend-->>User: Display response and data in UI
```

### Agent Responsibilities

- **Planner Agent**: The main orchestrator. Receives all incoming chat messages, performs structured intent classification, and delegates the task to the appropriate specialized agent via the Registry.
- **Study Agent**: Generates study plans, revision schedules, and answers study-related questions.
- **Attendance Agent**: Calculates attendance percentages, predicts shortages, and recommends recovery plans.
- **Assignment Agent**: Tracks assignments, prioritizes deadlines, and generates work schedules.
- **Career Agent**: Handles resume reviews, skill gap analysis, and placement preparation.
- **General Agent**: A fallback agent to handle casual conversation and greetings.

## Folder Structure

- `backend/app/api`: FastAPI routes (e.g., `/chat`, `/attendance`).
- `backend/app/core`: Configuration and database setup.
- `backend/app/schemas`: Pydantic models (e.g., `AgentRequest`, `AgentResponse`, `PlannerRouteResponse`).
- `backend/app/services/agents`:
  - `base.py`: Defines the `BaseAgent` abstract class and `AgentContext`.
  - `registry.py`: The `AgentRegistry` for dependency injection.
  - `planner.py`: The Orchestrator agent.
  - `study.py`, `attendance.py`, `assignment.py`, `career.py`: Specialized agents.
- `backend/app/mcp`: Placeholders for Future MCP integration.
- `frontend/src`: React application featuring a modern sidebar and chat interface.

## Getting Started

1. Clone the repository and navigate to the project root.
2. Copy `backend/.env.example` to `backend/.env` and add your secrets (e.g., `GEMINI_API_KEY`).
3. Run `docker-compose up --build`.
4. Access the frontend at `http://localhost:5173`.
5. Access the backend API docs at `http://localhost:8000/docs`.
"# Campus_Copilot" 
