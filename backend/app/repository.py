import uuid
import json
from datetime import datetime
from typing import List, Optional, Dict, Any

from app.models import HCPProfile, InteractionLog, FollowupTask
from app.database import SessionLocal, HCPORM, InteractionLogORM, FollowupTaskORM, init_db


class SQLRepository:
    """
    SQLAlchemy-backed repository supporting MySQL (and SQLite fallback).
    Manages CRUD operations and auto-seeds initial demo records when tables are empty.
    """
    def __init__(self):
        init_db()
        self._seed_demo_data_if_empty()

    def _seed_demo_data_if_empty(self):
        session = SessionLocal()
        try:
            count = session.query(HCPORM).count()
            if count > 0:
                return  # Already seeded

            print("[Repository] Database tables empty. Seeding initial HCPs and Interaction Logs...")
            hcp_list = [
                HCPORM(
                    id="HCP-001",
                    name="Dr. Sarah Jenkins",
                    specialty="Cardiology",
                    organization="Mayo Clinic",
                    tier="Tier 1 (Key Opinion Leader)",
                    preferred_channel="In-Person / Lunch",
                    contact_info="s.jenkins@mayoclinic.org | +1 (507) 555-0192",
                    bio="Leading interventional cardiologist focusing on acute coronary syndrome and lipid management. Primary investigator for CardioVex phase III trials.",
                    avatar_color="#00f2fe"
                ),
                HCPORM(
                    id="HCP-002",
                    name="Dr. Marcus Vance",
                    specialty="Oncology",
                    organization="Johns Hopkins Medicine",
                    tier="Tier 1 (National Speaker)",
                    preferred_channel="Virtual / Email",
                    contact_info="mvance@jhmi.edu | +1 (410) 555-0144",
                    bio="Senior thoracic oncologist specializing in targeted immunotherapies and kinase inhibitors. Highly data-driven and analytical regarding dosing adverse events.",
                    avatar_color="#4facfe"
                ),
                HCPORM(
                    id="HCP-003",
                    name="Dr. Elena Rostova",
                    specialty="Neurology",
                    organization="UCSF Medical Center",
                    tier="Tier 2 (Regional Influencer)",
                    preferred_channel="Dinner Meetings",
                    contact_info="elena.rostova@ucsf.edu | +1 (415) 555-0188",
                    bio="Associate Professor of Neurology specializing in neurodegenerative disorders and multiple sclerosis therapeutics. Active speaker on patient adherence.",
                    avatar_color="#a8ff78"
                )
            ]
            session.add_all(hcp_list)

            log_list = [
                InteractionLogORM(
                    id="LOG-001",
                    hcp_id="HCP-001",
                    hcp_name="Dr. Sarah Jenkins",
                    interaction_date="2026-06-20",
                    interaction_type="In-Person",
                    topics_discussed_json=json.dumps(["Efficacy", "Clinical Trial Data", "Lipid Guidelines"]),
                    samples_dropped="CardioVex 10mg x10",
                    sentiment="Positive",
                    summary="Discussed the 24-month lipid lowering efficacy data from the CardioVex trial. Dr. Jenkins noted strong efficacy in her high-risk cardiovascular patients and requested further data on renal safety profiles.",
                    status="Submitted",
                    next_steps="Provide renal safety subgroup analysis document before next advisory board."
                ),
                InteractionLogORM(
                    id="LOG-002",
                    hcp_id="HCP-001",
                    hcp_name="Dr. Sarah Jenkins",
                    interaction_date="2026-06-05",
                    interaction_type="Virtual",
                    topics_discussed_json=json.dumps(["Dosing & Administration", "Patient Adherence"]),
                    samples_dropped="",
                    sentiment="Positive",
                    summary="Virtual touchpoint regarding titration schedules for elderly patients. Dr. Jenkins confirmed that twice-daily dosing has shown excellent patient compliance.",
                    status="Submitted",
                    next_steps="Send patient education pamphlets on titration."
                ),
                InteractionLogORM(
                    id="LOG-003",
                    hcp_id="HCP-002",
                    hcp_name="Dr. Marcus Vance",
                    interaction_date="2026-06-18",
                    interaction_type="Virtual",
                    topics_discussed_json=json.dumps(["Safety & Tolerability", "Adverse Event Management"]),
                    samples_dropped="",
                    sentiment="Neutral",
                    summary="Reviewed recent phase IIb safety reports. Dr. Vance expressed mild skepticism regarding Grade 2 liver enzyme elevations observed in 3% of patients and asked for hepatic monitoring recommendations.",
                    status="Submitted",
                    next_steps="Schedule follow-up call with Medical Science Liaison (MSL) Dr. Robert Chen regarding hepatic safety data."
                ),
                InteractionLogORM(
                    id="LOG-004",
                    hcp_id="HCP-003",
                    hcp_name="Dr. Elena Rostova",
                    interaction_date="2026-06-12",
                    interaction_type="Dinner/Lunch",
                    topics_discussed_json=json.dumps(["Efficacy", "Dosing & Administration"]),
                    samples_dropped="NeuroPulse 50mg x20",
                    sentiment="Positive",
                    summary="Dinner discussion on first-line MS relapse rates. Dr. Rostova was impressed by the sustained neuro-protection endpoints and accepted 20 starter packs.",
                    status="Submitted",
                    next_steps="Check in on starter pack utilization in 4 weeks."
                )
            ]
            session.add_all(log_list)
            session.commit()
            print("[Repository] Database seeding completed.")
        except Exception as e:
            session.rollback()
            print(f"[ERROR] Error during database seeding: {e}")
        finally:
            session.close()

    # --- Helper to convert ORM to Pydantic ---
    def _to_hcp_pydantic(self, row: HCPORM) -> HCPProfile:
        return HCPProfile(
            id=row.id,
            name=row.name,
            specialty=row.specialty,
            organization=row.organization,
            tier=row.tier,
            preferred_channel=row.preferred_channel,
            contact_info=row.contact_info,
            bio=row.bio,
            avatar_color=row.avatar_color
        )

    def _to_log_pydantic(self, row: InteractionLogORM) -> InteractionLog:
        return InteractionLog(
            id=row.id,
            hcp_id=row.hcp_id,
            hcp_name=row.hcp_name,
            interaction_date=row.interaction_date,
            interaction_type=row.interaction_type,
            topics_discussed=row.topics_discussed,
            samples_dropped=row.samples_dropped,
            sentiment=row.sentiment,
            summary=row.summary,
            status=row.status,
            next_steps=row.next_steps,
            followup_scheduled=row.followup_scheduled,
            created_at=row.created_at,
            updated_at=row.updated_at
        )

    def _to_task_pydantic(self, row: FollowupTaskORM) -> FollowupTask:
        return FollowupTask(
            id=row.id,
            hcp_id=row.hcp_id,
            hcp_name=row.hcp_name,
            due_date=row.due_date,
            action_item=row.action_item,
            assigned_rep=row.assigned_rep,
            status=row.status,
            created_at=row.created_at
        )

    # --- HCP Methods ---
    def get_all_hcps(self) -> List[HCPProfile]:
        session = SessionLocal()
        try:
            rows = session.query(HCPORM).all()
            return [self._to_hcp_pydantic(r) for r in rows]
        finally:
            session.close()

    def get_hcp_by_id(self, hcp_id: str) -> Optional[HCPProfile]:
        session = SessionLocal()
        try:
            row = session.query(HCPORM).filter(HCPORM.id == hcp_id).first()
            return self._to_hcp_pydantic(row) if row else None
        finally:
            session.close()

    def find_or_create_hcp(self, hcp_identifier: str) -> HCPProfile:
        session = SessionLocal()
        try:
            # Check by exact ID
            row = session.query(HCPORM).filter(HCPORM.id == hcp_identifier).first()
            if row:
                return self._to_hcp_pydantic(row)
            # Check by name ilike
            row = session.query(HCPORM).filter(HCPORM.name.ilike(f"%{hcp_identifier}%")).first()
            if row:
                return self._to_hcp_pydantic(row)
            # If still not found, auto-create a new HCP profile so they aren't marked 'Unknown HCP'
            new_id = f"HCP-{uuid.uuid4().hex[:4].upper()}"
            name = hcp_identifier if (hcp_identifier.lower().startswith("dr.") or " " in hcp_identifier or not hcp_identifier.startswith("HCP-")) else f"Dr. {hcp_identifier}"
            if name.startswith("HCP-"):
                name = f"Dr. {name[4:].title()}"
            new_hcp = HCPORM(
                id=new_id,
                name=name,
                specialty="General / Cardiology",
                organization="Private Practice / Medical Center",
                tier="Tier 2 (Regional Influencer)",
                preferred_channel="In-Person / Lunch",
                contact_info="contact@clinicalpractice.edu | +1 (555) 019-9922",
                bio=f"Practicing clinical specialist recently added from field interactions. Focused on therapeutic efficacy and safety profiles.",
                avatar_color="#fbc2eb"
            )
            session.add(new_hcp)
            session.commit()
            session.refresh(new_hcp)
            return self._to_hcp_pydantic(new_hcp)
        finally:
            session.close()

    # --- Interaction Log Methods ---
    def get_all_interactions(self) -> List[InteractionLog]:
        session = SessionLocal()
        try:
            rows = session.query(InteractionLogORM).order_by(InteractionLogORM.interaction_date.desc()).all()
            return [self._to_log_pydantic(r) for r in rows]
        finally:
            session.close()

    def get_interactions_by_hcp(self, hcp_id: str) -> List[InteractionLog]:
        session = SessionLocal()
        try:
            rows = session.query(InteractionLogORM).filter(InteractionLogORM.hcp_id == hcp_id).order_by(InteractionLogORM.interaction_date.desc()).all()
            return [self._to_log_pydantic(r) for r in rows]
        finally:
            session.close()

    def get_interaction_by_id(self, log_id: str) -> Optional[InteractionLog]:
        session = SessionLocal()
        try:
            row = session.query(InteractionLogORM).filter(InteractionLogORM.id == log_id).first()
            return self._to_log_pydantic(row) if row else None
        finally:
            session.close()

    def create_interaction(self, log: InteractionLog) -> InteractionLog:
        session = SessionLocal()
        try:
            if not log.id or log.id.startswith("DRAFT"):
                log.id = f"LOG-{uuid.uuid4().hex[:6].upper()}"
            if not log.hcp_name:
                hcp_row = session.query(HCPORM).filter(HCPORM.id == log.hcp_id).first()
                if hcp_row:
                    log.hcp_name = hcp_row.name

            row = InteractionLogORM(
                id=log.id,
                hcp_id=log.hcp_id,
                hcp_name=log.hcp_name,
                interaction_date=log.interaction_date,
                interaction_type=log.interaction_type,
                topics_discussed_json=json.dumps(log.topics_discussed),
                samples_dropped=log.samples_dropped,
                sentiment=log.sentiment,
                summary=log.summary,
                status=log.status,
                next_steps=log.next_steps,
                followup_scheduled=log.followup_scheduled,
                created_at=datetime.now().isoformat(),
                updated_at=datetime.now().isoformat()
            )
            session.add(row)
            session.commit()
            session.refresh(row)
            return self._to_log_pydantic(row)
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()

    def update_interaction(self, log_id: str, updates: Dict[str, Any]) -> Optional[InteractionLog]:
        session = SessionLocal()
        try:
            row = session.query(InteractionLogORM).filter(InteractionLogORM.id == log_id).first()
            if not row:
                return None
            for key, value in updates.items():
                if value is not None:
                    if key == "topics_discussed":
                        row.topics_discussed = value
                    elif hasattr(row, key):
                        setattr(row, key, value)
            row.updated_at = datetime.now().isoformat()
            session.commit()
            session.refresh(row)
            return self._to_log_pydantic(row)
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()

    def delete_interaction(self, log_id: str) -> bool:
        session = SessionLocal()
        try:
            row = session.query(InteractionLogORM).filter(InteractionLogORM.id == log_id).first()
            if row:
                session.delete(row)
                session.commit()
                return True
            return False
        except Exception:
            session.rollback()
            return False
        finally:
            session.close()

    # --- Follow-up Task Methods ---
    def create_followup(self, task: FollowupTask) -> FollowupTask:
        session = SessionLocal()
        try:
            if not task.id:
                task.id = f"TSK-{uuid.uuid4().hex[:6].upper()}"
            if not task.hcp_name:
                hcp_row = session.query(HCPORM).filter(HCPORM.id == task.hcp_id).first()
                if hcp_row:
                    task.hcp_name = hcp_row.name

            row = FollowupTaskORM(
                id=task.id,
                hcp_id=task.hcp_id,
                hcp_name=task.hcp_name,
                due_date=task.due_date,
                action_item=task.action_item,
                assigned_rep=task.assigned_rep,
                status=task.status,
                created_at=datetime.now().isoformat()
            )
            session.add(row)
            session.commit()
            session.refresh(row)
            return self._to_task_pydantic(row)
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()

    def get_followups_by_hcp(self, hcp_id: str) -> List[FollowupTask]:
        session = SessionLocal()
        try:
            rows = session.query(FollowupTaskORM).filter(FollowupTaskORM.hcp_id == hcp_id).all()
            return [self._to_task_pydantic(r) for r in rows]
        finally:
            session.close()


# Global singleton repository instance connected to SQL (MySQL or SQLite fallback)
db = SQLRepository()
