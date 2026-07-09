import uuid
from typing import List, Optional, Dict, Any
from langchain_core.tools import tool
from app.repository import db
from app.models import InteractionLog, FollowupTask


@tool
def log_interaction(
    hcp_id: str,
    interaction_type: str = "In-Person",
    topics_discussed: List[str] = [],
    samples_dropped: str = "",
    sentiment: str = "Positive",
    summary: str = "",
    status: str = "Draft",
    next_steps: str = ""
) -> Dict[str, Any]:
    """
    Summarizes and extracts entity fields from a representative's input to record a NEW HCP interaction log or live-update the form.
    ONLY call this tool when the user's primary intent is to log, record, or draft notes from a meeting or touchpoint.
    Do NOT call this tool if the user is merely asking a question or requesting suggested next steps based on a discussion.
    
    Args:
        hcp_id: The ID of the HCP (e.g., 'HCP-001').
        interaction_type: The channel used (In-Person, Virtual, Dinner/Lunch, Email, Phone).
        topics_discussed: List of medical/business topics covered (e.g., ['Efficacy', 'Safety', 'Dosing']).
        samples_dropped: Samples or educational starter kits left (e.g., 'CardioVex 10mg x15').
        sentiment: Observed HCP sentiment (Positive, Neutral, Skeptical).
        summary: Concise professional summary of the discussion points and clinical feedback.
        status: Status of the log ('Draft', 'Reviewed', or 'Submitted').
        next_steps: Recommended or agreed-upon action items following up.
    """
    hcp = db.find_or_create_hcp(hcp_id)
    hcp_name = hcp.name if hcp else "Unknown HCP"
    
    # Create or update log entry
    log_entry = InteractionLog(
        id=f"LOG-{uuid.uuid4().hex[:6].upper()}",
        hcp_id=hcp_id,
        hcp_name=hcp_name,
        interaction_type=interaction_type,
        topics_discussed=topics_discussed if topics_discussed else [],
        samples_dropped=samples_dropped,
        sentiment=sentiment,
        summary=summary,
        status=status,
        next_steps=next_steps
    )
    saved_log = db.create_interaction(log_entry)
    
    return {
        "status": "success",
        "action": "log_interaction",
        "log_id": saved_log.id,
        "hcp_id": saved_log.hcp_id,
        "hcp_name": saved_log.hcp_name,
        "interaction_type": saved_log.interaction_type,
        "topics_discussed": saved_log.topics_discussed,
        "samples_dropped": saved_log.samples_dropped,
        "sentiment": saved_log.sentiment,
        "summary": saved_log.summary,
        "form_status": saved_log.status,
        "next_steps": saved_log.next_steps,
        "message": f"Interaction {saved_log.id} successfully recorded for {saved_log.hcp_name} and synced to form."
    }


@tool
def edit_interaction(
    log_id: str,
    interaction_type: Optional[str] = None,
    topics_discussed: Optional[List[str]] = None,
    samples_dropped: Optional[str] = None,
    sentiment: Optional[str] = None,
    summary: Optional[str] = None,
    status: Optional[str] = None,
    next_steps: Optional[str] = None
) -> Dict[str, Any]:
    """
    Modifies existing fields of a previously recorded interaction log by its unique ID.
    Call this tool when the representative asks to correct, update, or finalize an existing interaction record.
    
    Args:
        log_id: The unique ID of the interaction log to modify (e.g., 'LOG-001' or a recently created log ID).
        interaction_type: Updated channel type.
        topics_discussed: Updated list of topics.
        samples_dropped: Updated sample quantities or names.
        sentiment: Updated sentiment.
        summary: Updated summary text.
        status: Updated status ('Draft', 'Reviewed', or 'Submitted').
        next_steps: Updated next steps.
    """
    updates = {}
    if interaction_type is not None: updates["interaction_type"] = interaction_type
    if topics_discussed is not None: updates["topics_discussed"] = topics_discussed
    if samples_dropped is not None: updates["samples_dropped"] = samples_dropped
    if sentiment is not None: updates["sentiment"] = sentiment
    if summary is not None: updates["summary"] = summary
    if status is not None: updates["status"] = status
    if next_steps is not None: updates["next_steps"] = next_steps

    updated_log = db.update_interaction(log_id, updates)
    if not updated_log:
        return {
            "status": "error",
            "message": f"Interaction log with ID '{log_id}' not found."
        }

    return {
        "status": "success",
        "action": "edit_interaction",
        "log_id": updated_log.id,
        "hcp_id": updated_log.hcp_id,
        "hcp_name": updated_log.hcp_name,
        "interaction_type": updated_log.interaction_type,
        "topics_discussed": updated_log.topics_discussed,
        "samples_dropped": updated_log.samples_dropped,
        "sentiment": updated_log.sentiment,
        "summary": updated_log.summary,
        "form_status": updated_log.status,
        "next_steps": updated_log.next_steps,
        "message": f"Updated interaction log {updated_log.id} successfully."
    }


@tool
def search_hcp_history(
    hcp_id: str,
    topic_query: Optional[str] = None
) -> Dict[str, Any]:
    """
    Searches past interaction history, clinical notes, and engagement preferences for a given HCP.
    Call this tool when the representative needs background context, historical topics discussed, or KOL preferences before or during a call.
    
    Args:
        hcp_id: The ID of the target HCP (e.g., 'HCP-001', 'HCP-002', 'HCP-003').
        topic_query: Optional keyword filter to search for specific topics (e.g., 'Safety', 'Lipid', 'Trial').
    """
    hcp = db.find_or_create_hcp(hcp_id)
    if not hcp:
        return {"status": "error", "message": f"HCP '{hcp_id}' not found."}
        
    logs = db.get_interactions_by_hcp(hcp_id)
    if topic_query:
        query_lower = topic_query.lower()
        filtered_logs = [
            log for log in logs 
            if any(query_lower in t.lower() for t in log.topics_discussed)
            or query_lower in log.summary.lower()
        ]
    else:
        filtered_logs = logs

    history_summary = []
    for log in filtered_logs[:5]:  # Return top 5 recent
        history_summary.append({
            "log_id": log.id,
            "date": log.interaction_date,
            "type": log.interaction_type,
            "topics": log.topics_discussed,
            "sentiment": log.sentiment,
            "summary": log.summary,
            "next_steps": log.next_steps
        })

    return {
        "status": "success",
        "action": "search_hcp_history",
        "hcp_profile": {
            "id": hcp.id,
            "name": hcp.name,
            "specialty": hcp.specialty,
            "organization": hcp.organization,
            "tier": hcp.tier,
            "preferred_channel": hcp.preferred_channel,
            "bio": hcp.bio
        },
        "total_past_interactions": len(logs),
        "matching_interactions": history_summary,
        "message": f"Retrieved {len(history_summary)} past interactions for {hcp.name}."
    }


@tool
def suggest_next_steps(
    hcp_id: str,
    current_topics: List[str] = [],
    sentiment: str = "Positive",
    summary_notes: str = ""
) -> Dict[str, Any]:
    """
    Analyzes topics discussed, observed sentiment, and summary notes to recommend clinical and business next steps.
    Call this tool when the user asks for suggestions, recommendations, or what medical follow-up actions/MSL referrals to take next.
    IMPORTANT: Do NOT call log_interaction along with this tool unless the user explicitly asks to log or record a new interaction.
    
    Args:
        hcp_id: The ID of the HCP.
        current_topics: Topics covered in the meeting (e.g., ['Safety & Tolerability']).
        sentiment: Observed sentiment (Positive, Neutral, Skeptical).
        summary_notes: Text summary of the interaction.
    """
    hcp = db.find_or_create_hcp(hcp_id)
    hcp_name = hcp.name if hcp else "the HCP"
    specialty = hcp.specialty if hcp else "General"

    suggestions = []
    
    # Rule/AI logic for generating tailored clinical next steps
    topics_lower = [t.lower() for t in current_topics] + [summary_notes.lower()]
    combined_text = " ".join(topics_lower)

    if any(k in combined_text for k in ["safety", "adverse", "tolerability", "hepatic", "enzyme", "side effect"]):
        suggestions.append({
            "action_type": "Medical Science Liaison (MSL) Referral",
            "title": f"Connect {hcp_name} with MSL for Clinical Safety Review",
            "description": "Provide phase III safety subgroup analysis and schedule a brief 15-minute scientific briefing with MSL to address tolerability/adverse event questions.",
            "priority": "High"
        })
    
    if any(k in combined_text for k in ["efficacy", "trial", "data", "lipid", "cardio", "ms", "neuro"]):
        suggestions.append({
            "action_type": "Scientific Materials Delivery",
            "title": "Send 24-Month Clinical Trial Efficacy Reprints",
            "description": f"Deliver digital or physical copies of the latest peer-reviewed clinical trial publications relevant to {specialty} endpoints.",
            "priority": "High" if sentiment in ["Positive", "Neutral"] else "Medium"
        })
        
    if any(k in combined_text for k in ["dosing", "titration", "adherence", "administration"]):
        suggestions.append({
            "action_type": "Patient Education Starter Kit",
            "title": "Provide Titration Guide & Patient Adherence Pamphlets",
            "description": "Send practical dosing infographics and nurse/staff instructions to streamline onboarding for new patients.",
            "priority": "Medium"
        })

    if not suggestions or sentiment == "Positive":
        suggestions.append({
            "action_type": "Speaker & Advisory Engagement",
            "title": f"Invite {hcp_name} to Upcoming Regional Advisory Board / Dinner",
            "description": "Given their Tier 1/2 status and positive reception, invite them to participate in next month's clinical exchange symposium.",
            "priority": "Medium"
        })

    return {
        "status": "success",
        "action": "suggest_next_steps",
        "hcp_id": hcp_id,
        "hcp_name": hcp_name,
        "suggestions": suggestions,
        "message": f"Generated {len(suggestions)} tailored medical/business next steps for {hcp_name} based on interaction analysis."
    }


@tool
def schedule_followup(
    hcp_id: str,
    action_item: str,
    due_date: str,
    assigned_rep: str = "Field Rep"
) -> Dict[str, Any]:
    """
    Creates and schedules a concrete follow-up task or calendar event for the representative in the CRM.
    Call this tool when the representative agrees to a specific follow-up task or asks to set a reminder/calendar follow-up.
    
    Args:
        hcp_id: The ID of the HCP.
        action_item: Specific task or action to complete (e.g., 'Email renal safety data PDF to Dr. Jenkins').
        due_date: Date due (e.g., '2026-07-15' or 'In 1 week').
        assigned_rep: Representative name responsible for completing the task.
    """
    hcp = db.find_or_create_hcp(hcp_id)
    hcp_name = hcp.name if hcp else "Unknown HCP"

    task = FollowupTask(
        id=f"TSK-{uuid.uuid4().hex[:6].upper()}",
        hcp_id=hcp_id,
        hcp_name=hcp_name,
        due_date=due_date,
        action_item=action_item,
        assigned_rep=assigned_rep,
        status="Pending"
    )
    created_task = db.create_followup(task)
    
    # If there's an active interaction log or form being edited, mark followup_scheduled
    recent_logs = db.get_interactions_by_hcp(hcp_id)
    if recent_logs and recent_logs[0].status == "Draft":
        db.update_interaction(recent_logs[0].id, {"followup_scheduled": True})

    return {
        "status": "success",
        "action": "schedule_followup",
        "task_id": created_task.id,
        "hcp_id": created_task.hcp_id,
        "hcp_name": created_task.hcp_name,
        "action_item": created_task.action_item,
        "due_date": created_task.due_date,
        "assigned_rep": created_task.assigned_rep,
        "message": f"Follow-up task '{created_task.id}' scheduled successfully for {created_task.hcp_name} due on {created_task.due_date}."
    }


# Export all 5 tools as a list for easy binding
LANGGRAPH_TOOLS = [
    log_interaction,
    edit_interaction,
    search_hcp_history,
    suggest_next_steps,
    schedule_followup
]
