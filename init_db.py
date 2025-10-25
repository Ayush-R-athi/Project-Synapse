from src.database import create_db_and_tables

if __name__ == "__main__":
    print("Connecting to database and initializing tables...")
    try:
        create_db_and_tables()
        print("\n--- Initialization Complete ---")
        print("Your database tables (User, Conversation, Message, Feedback, SummaryMemory) are ready.")
    except Exception as e:
        print(f"\n--- Initialization Failed ---")
        print(f"An error occurred: {e}")
        print("Please check your POSTGRES_CONNECTION_STRING in the .env file and database credentials.")