import sqlite3
import os

# --- Configuration ---
DB_FILE = "database/main_app.db"

class DatabaseManager:
    def __init__(self, db_file=DB_FILE):
        """Initializes the Database Manager."""
        self.db_file = db_file
        os.makedirs(os.path.dirname(db_file), exist_ok=True)
        self.conn = sqlite3.connect(self.db_file)
        print(f"Database connected at {self.db_file}")
        self._create_tables()

    def _create_tables(self):
        """Creates the necessary tables if they don't exist."""
        try:
            cursor = self.conn.cursor()
            # Create customers table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS customers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email TEXT,
                    phone TEXT,
                    property_of_interest TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            # Create scheduled_calls table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS scheduled_calls (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    customer_name TEXT,
                    customer_phone TEXT,
                    call_time TEXT NOT NULL,
                    topic TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            self.conn.commit()
            print("Tables 'customers' and 'scheduled_calls' are ready.")
        except sqlite3.Error as e:
            print(f"Database error during table creation: {e}")

    def save_customer_details(self, name: str, email: str, phone: str, property_of_interest: str = "Not specified"):
        """
        Saves customer details to the database.
        Returns a confirmation message.
        """
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                INSERT INTO customers (name, email, phone, property_of_interest)
                VALUES (?, ?, ?, ?)
            """, (name, email, phone, property_of_interest))
            self.conn.commit()
            print(f"Successfully saved customer: {name}")
            return f"Successfully saved details for customer: {name}."
        except sqlite3.Error as e:
            print(f"Database error saving customer: {e}")
            return f"Failed to save customer details due to a database error."

    def schedule_call(self, customer_name: str, customer_phone: str, call_time: str, topic: str = "General Inquiry"):
        """
        Schedules a call and saves it to the database.
        Returns a confirmation message.
        """
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                INSERT INTO scheduled_calls (customer_name, customer_phone, call_time, topic)
                VALUES (?, ?, ?, ?)
            """, (customer_name, customer_phone, call_time, topic))
            self.conn.commit()
            print(f"Successfully scheduled call for {customer_name} at {call_time}")
            return f"Successfully scheduled a call for {customer_name} at {call_time}."
        except sqlite3.Error as e:
            print(f"Database error scheduling call: {e}")
            return f"Failed to schedule the call due to a database error."

    def close(self):
        """Closes the database connection."""
        if self.conn:
            self.conn.close()
            print("Database connection closed.")

# Example of how to run this to create the DB from the command line
if __name__ == "__main__":
    print("Running Database Manager setup...")
    db_manager = DatabaseManager()

    # Test saving customer
    db_manager.save_customer_details("John Doe", "john.doe@example.com", "123-456-7890", "123 Sunnyvale Ave")

    # Test scheduling a call
    db_manager.schedule_call("Jane Smith", "987-654-3210", "Tomorrow at 3 PM", "Questions about 456 Ocean View Rd")

    db_manager.close()
    print("Database Manager setup and tests complete.")
