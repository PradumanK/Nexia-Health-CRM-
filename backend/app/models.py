from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class HCPProfile(BaseModel):
    id: str = Field(..., description="Unique HCP identifier, e.g., 'HCP-001'")
    name: str = Field(..., description="Full name with title, e.g., 'Dr. Sarah Jenkins'")
    specialty: str = Field(..., description="Medical specialty, e.g., 'Cardiology'")
    organization: str = Field(..., description="Hospital or clinic name, e.g., 'Mayo Clinic'")
    tier: str = Field("Tier 1", description="Key opinion leader tier, e.g., 'Tier 1' or 'Tier 2'")
    preferred_channel: str = Field("In-Person", description="Preferred engagement channel")
    contact_info: str = Field(..., description="Email or phone contact")
    bio: str = Field(..., description="Brief background notes and research interests")
    avatar_color: str = Field("#00f2fe", description="Hex color accent for UI avatar")


class FollowupTask(BaseModel):
    id: str = Field(..., description="Unique task identifier")
    hcp_id: str = Field(..., description="Associated HCP identifier")
    hcp_name: Optional[str] = Field(None, description="HCP Name for UI display")
    due_date: str = Field(..., description="Scheduled due date (YYYY-MM-DD or descriptive)")
    action_item: str = Field(..., description="Specific follow-up action or deliverable")
    assigned_rep: str = Field("Field Rep", description="Representative assigned to the task")
    status: str = Field("Pending", description="Task status: Pending or Completed")
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat())


class InteractionLog(BaseModel):
    id: str = Field(..., description="Unique interaction log ID, e.g., 'LOG-101'")
    hcp_id: str = Field(..., description="HCP identifier being interacted with")
    hcp_name: Optional[str] = Field(None, description="Cached HCP name for display")
    interaction_date: str = Field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d"), description="Date of interaction")
    interaction_type: str = Field("In-Person", description="Type: In-Person, Virtual, Dinner/Lunch, Email, Phone")
    topics_discussed: List[str] = Field(default_factory=list, description="List of topics discussed, e.g., ['Efficacy', 'Safety']")
    samples_dropped: str = Field("", description="Samples left with the HCP, e.g., 'CardioVex 10mg x15'")
    sentiment: str = Field("Positive", description="Observed sentiment: Positive, Neutral, or Skeptical")
    summary: str = Field("", description="Detailed summary notes of the interaction")
    status: str = Field("Draft", description="Current workflow status: Draft, Reviewed, or Submitted")
    next_steps: str = Field("", description="Actionable next steps identified during the interaction")
    followup_scheduled: bool = Field(False, description="Whether a follow-up task was scheduled")
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.now().isoformat())


class FormState(BaseModel):
    """Represents the live-syncing state of the structured form on the frontend."""
    log_id: Optional[str] = None
    hcp_id: str = ""
    interaction_date: str = ""
    interaction_type: str = "In-Person"
    topics_discussed: List[str] = []
    samples_dropped: str = ""
    sentiment: str = "Positive"
    summary: str = ""
    status: str = "Draft"
    next_steps: str = ""


class ChatMessage(BaseModel):
    id: str
    role: str = Field(..., description="Role: 'user', 'assistant', or 'system_tool'")
    content: str
    timestamp: str = Field(default_factory=lambda: datetime.now().strftime("%H:%M"))
    tool_calls: Optional[List[Dict[str, Any]]] = None


class ChatRequest(BaseModel):
    hcp_id: str = Field(..., description="Target HCP profile ID")
    message: str = Field(..., description="User prompt or voice transcript")
    current_form_state: Optional[FormState] = None
    chat_history: Optional[List[ChatMessage]] = None


class ChatResponse(BaseModel):
    response_message: str = Field(..., description="AI assistant conversational reply")
    updated_form_state: FormState = Field(..., description="Live updated form data extracted by LangGraph tools")
    tool_executions: List[Dict[str, Any]] = Field(default_factory=list, description="Audit log of LangGraph tools invoked during the step")


class InteractionCreateRequest(BaseModel):
    hcp_id: str
    interaction_date: str
    interaction_type: str
    topics_discussed: List[str] = []
    samples_dropped: str = ""
    sentiment: str = "Positive"
    summary: str = ""
    status: str = "Submitted"
    next_steps: str = ""


class InteractionUpdateRequest(BaseModel):
    interaction_date: Optional[str] = None
    interaction_type: Optional[str] = None
    topics_discussed: Optional[List[str]] = None
    samples_dropped: Optional[str] = None
    sentiment: Optional[str] = None
    summary: Optional[str] = None
    status: Optional[str] = None
    next_steps: Optional[str] = None
