"""
EDAF20 Database Technology
Lab 3 – Movie Booking System

File: database.py
Author: Alma Orucevic-Alagic
Date: 2026-11-10
Version: 1.0

Description:

Implements the database access layer of the movie booking system.
Provides methods for user authentication, retrieving information
about movies and performances, and making ticket reservations.

The database connection is provided. Complete the six methods
marked TODO using your database implementation from Lab 2.
"""

from contextlib import closing

from datamodel import Reservation, Show


# Your MySQL username is also your database name on the course server.
# Fill these in locally. Clear both values before sharing your work.
DB_HOST = "puccini.cs.lth.se"
DB_USER = ""
DB_PASSWORD = ""


class Database:
    """One database connection per web request. The app manages its lifetime."""

    def __init__(self):
        self.conn = None

    def open_connection(self):
        """Connect to your course database. This method is provided."""
        if self.conn is not None:
            self.close_connection()

        if not DB_USER or not DB_PASSWORD:
            print("Set DB_USER and DB_PASSWORD in", __file__)
            print("Save the file and run it again.")
            return False

        try:
            import mysql.connector

            self.conn = mysql.connector.connect(
                host=DB_HOST,
                user=DB_USER,
                password=DB_PASSWORD,
                database=DB_USER,
                charset="utf8mb4",
                connection_timeout=10,
                # Ordinary statements commit separately until you explicitly
                # start a transaction. Keep this in mind in book_ticket().
                autocommit=True,
            )
        except ImportError:
            print("Install requirements.txt in the selected Python environment.")
            return False
        except mysql.connector.Error as error:
            print("Could not connect to the database:", error)
            return False
        return True

    def close_connection(self):
        """Close the current connection if it is open."""
        if self.conn is not None:
            self.conn.close()
            self.conn = None

    def is_connected(self):
        """Return True if a connection has been established."""
        return self.conn is not None

    # Start your work here. Each temporary response lets the rest of the
    # interface run while you implement the methods one at a time.
    # Use %s placeholders and pass values separately to cursor.execute().
    # Close cursors after use. Leave the connection open for the caller.

    def login(self, user_id):
        """Return True if user_id belongs to a registered moviegoer, else False."""
        # TODO 1: Look up the supplied user ID in the database.
        return user_id in ("alice", "bob", "carol")

    def get_movies(self):
        """Return a list of all movie titles in alphabetical order."""
        # TODO 2: Replace the single preview title with real data.
        return ["Whiplash"]

    def get_dates(self, movie):
        """Return this movie's dates as YYYY-MM-DD strings, earliest first.

        Return an empty list if the movie has no performances.
        """
        # TODO 3: Fetch the dates for the selected movie.
        return ["2026-02-02"]

    def get_show(self, movie, date):
        """Return Show(title, date, venue, free_seats) for one performance.

        Use a YYYY-MM-DD string for the date. Return None if the performance
        does not exist. A sold-out performance still has a Show with zero seats.
        """
        # TODO 4: Find the theater and calculate the available seats.
        return Show(movie, date, "Bio Söder", 5)

    def get_reservations(self, user_id):
        """Return this user's Reservation objects in ascending booking order.

        Each object contains the booking ID, movie title, date as a YYYY-MM-DD
        string and theater name. Return [] when the user has no bookings.
        """
        # TODO 5: Fetch the bookings and build the objects from datamodel.py.
        return []

    def book_ticket(self, user_id, movie, date):
        """Reserve exactly one seat and return the new booking number.

        Return None if the performance is missing or full. Update the seat
        counter and record the reservation in one transaction. If a database
        operation fails, roll back and propagate the error.

        Consider two users who both see the last seat. How will you ensure
        that only one of their requests can succeed?
        """
        # TODO 6: Replace this exception with your booking transaction.
        raise NotImplementedError("Complete book_ticket() in database.py.")


# Provided setup check. It runs independently of the six methods above.
def _check_database():
    """Report the selected database and visible tables for any student schema."""
    import sys

    print(f"Python: {sys.executable}")
    print(f"Database settings: {__file__}")
    db = Database()
    if not db.open_connection():
        return 1

    import mysql.connector

    try:
        with closing(db.conn.cursor()) as cursor:
            cursor.execute("SELECT DATABASE(), VERSION()")
            name, version = cursor.fetchone()
            print(f"Connected to {name} on server version {version}.")
            cursor.execute("SHOW TABLES")
            tables = [row[0] for row in cursor.fetchall()]

        if not tables:
            print("No tables found. Check your course database in DbVisualizer.")
            print("If it is empty, restore your Lab 2 tables and test data.")
            return 1
        print("Visible tables:", ", ".join(tables))
        print("Check that these are your tables. This does not validate the schema or data.")
        return 0
    except mysql.connector.Error as error:
        print("Could not inspect the database:", error)
        print("Check the selected database and your permissions in DbVisualizer.")
        return 1
    finally:
        db.close_connection()


if __name__ == "__main__":
    raise SystemExit(_check_database())
