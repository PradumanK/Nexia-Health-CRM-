import os
import json
from datetime import datetime
from sqlalchemy import create_engine, Column, String, Boolean, Text
from sqlalchemy.orm import declarative_base, sessionmaker
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "mysql+pymysql://root:password@localhost:3306/crm_hcp_db")

# Handle SQLite vs MySQL engine configuration differences
if DATABASE_URL.startswith("sqlite"):
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
else:
    # For MySQL connection via PyMySQL
    try:
        engine = create_engine(DATABASE_URL, pool_pre_ping=True, pool_recycle=3600)
    except Exception as e:
        print(f"[Warning] Failed to initialize primary engine with {DATABASE_URL}: {e}")
        # Fallback for local demo if MySQL server is unreachable during initial startup
        engine = create_engine("sqlite:///./crm_hcp_fallback.db", connect_args={"check_same_thread": False})

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class HCPORM(Base):
    __tablename__ = "hcp_profiles"

    id = Column(String(50), primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    specialty = Column(String(100), nullable=False)
    organization = Column(String(150), nullable=False)
    tier = Column(String(50), default="Tier 1")
    preferred_channel = Column(String(100), default="In-Person")
    contact_info = Column(String(200), nullable=False)
    bio = Column(Text, nullable=False)
    avatar_color = Column(String(20), default="#00f2fe")


class InteractionLogORM(Base):
    __tablename__ = "interaction_logs"

    id = Column(String(50), primary_key=True, index=True)
    hcp_id = Column(String(50), index=True, nullable=False)
    hcp_name = Column(String(150), nullable=True)
    interaction_date = Column(String(50), nullable=False)
    interaction_type = Column(String(50), default="In-Person")
    topics_discussed_json = Column(Text, default="[]")  # JSON encoded list of strings
    samples_dropped = Column(String(255), default="")
    sentiment = Column(String(50), default="Positive")
    summary = Column(Text, default="")
    status = Column(String(50), default="Draft")
    next_steps = Column(Text, default="")
    followup_scheduled = Column(Boolean, default=False)
    created_at = Column(String(50), default=lambda: datetime.now().isoformat())
    updated_at = Column(String(50), default=lambda: datetime.now().isoformat())

    @property
    def topics_discussed(self):
        try:
            return json.loads(self.topics_discussed_json or "[]")
        except Exception:
            return []

    @topics_discussed.setter
    def topics_discussed(self, value):
        if isinstance(value, list):
            self.topics_discussed_json = json.dumps(value)
        elif isinstance(value, str):
            self.topics_discussed_json = value
        else:
            self.topics_discussed_json = "[]"


class FollowupTaskORM(Base):
    __tablename__ = "followup_tasks"

    id = Column(String(50), primary_key=True, index=True)
    hcp_id = Column(String(50), index=True, nullable=False)
    hcp_name = Column(String(150), nullable=True)
    due_date = Column(String(50), nullable=False)
    action_item = Column(Text, nullable=False)
    assigned_rep = Column(String(100), default="Field Rep")
    status = Column(String(50), default="Pending")
    created_at = Column(String(50), default=lambda: datetime.now().isoformat())


def get_db_session():
    """FastAPI dependency to get a DB session."""
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def init_db():
    """Initializes tables in MySQL (or SQLite fallback) and seeds initial demo data."""
    global engine, SessionLocal
    try:
        Base.metadata.create_all(bind=engine)
    except Exception as e:
        print(f"[ERROR] Could not connect or create tables on {DATABASE_URL}: {e}")
        # If MySQL connection fails completely, switch engine to local sqlite fallback seamlessly
        engine = create_engine("sqlite:///./crm_hcp_fallback.db", connect_args={"check_same_thread": False})
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        Base.metadata.create_all(bind=engine)
        print("[INFO] Switched to local SQLite fallback due to MySQL connection error.")

