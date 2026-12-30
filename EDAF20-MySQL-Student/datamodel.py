"""
EDAF20 Database Technology
Lab 3 – Movie Booking System

File: datamodel.py
Author: Alma Orucevic-Alagic
Date: 2026-11-10
Version: 1.0

Small container classes for data that comes from the database.
Defines the Show and Reservation classes used to represent
information retrieved from the database and passed to the
user interface.

This file is provided and should not be modified.
"""

from dataclasses import dataclass


@dataclass
class Show:
    """One performance: a movie shown on a certain date in a theater."""
    title: str
    date: str
    venue: str        # the name of the theater
    free_seats: int


@dataclass
class Reservation:
    """One booked ticket."""
    booking_id: int
    movie_title: str
    performance_date: str
    theatre_name: str
