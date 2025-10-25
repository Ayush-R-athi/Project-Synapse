import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, ForeignKey, func
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from sqlalchemy.exc import OperationalError
import time

# --- Database Connection Setup ---

# Load environment variables from .env file
load_dotenv()
POSTGRES_CONNECTION_STRING = os.getenv("POSTGRES_CONNECTION_STRING")

if not POSTGRES_CONNECTION_STRING:
    raise ValueError("POSTGRES_CONNECTION_STRING is not set in the .env file")

# Database Engine
# We'll add a retry mechanism here for robustness, especially for cloud connections
engine = None
for i in range(5): # Try 5 times
    try:
        engine = create_engine(POSTGRES_CONNECTION_STRING)
        with engine.connect() as conn:
             print("Database connection successful!")
        break # Success
    except OperationalError as e:
        print(f"Database connection attempt {i+1} failed. Retrying in 5 seconds...")
        print(f"Error: {e}")
        time.sleep(5)

if engine is None:
    raise ConnectionError("Failed to connect to the database after several attempts.")

# Database Session
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for our models
class Base(DeclarativeBase):
    pass

# --- Model Definitions ---
# These classes are our tables

class User(Base):
    """
    Model for storing user information and credentials.
    'role' can be 'user' or 'admin'.
    """
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(String, default="user", nullable=False)

class Conversation(Base):
    """
    Model to group messages into a single conversation.
    Linked to a user.
    """
    __tablename__ = "conversations"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    start_time = Column(DateTime(timezone=True), server_default=func.now())
    # We could add end_time or a title later if needed

class Message(Base):
    """
    Model for individual chat messages.
    'role' is either 'user' or 'ai'.
    """
    __tablename__ = "messages"
    
    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id"), nullable=False)
    role = Column(String, nullable=False) # 'user' or 'ai'
    content = Column(Text, nullable=False)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())

class Feedback(Base):
    """
    Model for storing user feedback (👍/👎) on AI messages.
    """
    __tablename__ = "feedback"
    
    id = Column(Integer, primary_key=True, index=True)
    message_id = Column(Integer, ForeignKey("messages.id"), unique=True, nullable=False)
    rating = Column(Integer, nullable=False) # e.g., 1 for good, -1 for bad
    comment = Column(Text, nullable=True)

class SummaryMemory(Base):
    """
    Model for the agent's "Summary Memory" (Tier 3).
    Stores one summary per user.
    """
    __tablename__ = "summary_memory"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False, index=True)
    summary_text = Column(Text, nullable=True)
    last_updated = Column(DateTime(timezone=True), onupdate=func.now())

# --- Utility Functions ---

def create_db_and_tables():
    """
    Connects to the database and creates all tables defined in Base.
    """
    try:
        print("Attempting to create tables...")
        Base.metadata.create_all(bind=engine)
        print("Tables created successfully (or already exist).")
    except Exception as e:
        print(f"Error creating tables: {e}")
        raise

def get_db():
    """
    Dependency injection function to get a database session.
    Ensures the session is always closed after use.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()