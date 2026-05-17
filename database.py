# Program: Project Gutenberg Book: Database Layer
# Name: Tarannum Hossain
# Date: May 15, 2026
# Description: This module handles all local database persistence using SQLite 3. I creates tables for storing book titles and tracking the top 10 most frequent words and how many times they show up.

import sqlite3

def init_db():
    """
    Initializes the SQLite database file and builds the required schema tables.
    Create two tables if they do not already exist:
    1. books: Stores unique book titles
    2. frequencies: Stores words and their respective counts linked to a book.
    
    Parameters:
        None
    Returns:
        None
    """

    try:
        # Connect to the local database file (creates it if missing)
        conn = sqlite3.connect("gutenberg_books.db")
        cursor = conn.cursor()
        
        # Build the table to log book names uniquely
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT UNIQUE NOT NULL
            )
        ''')
        
        # Build the table to log individual word metrics
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS frequencies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                book_id INTEGER,
                word TEXT NOT NULL,
                frequency INTEGER NOT NULL,
                FOREIGN KEY (book_id) REFERENCES books(id) ON DELETE CASCADE
            )
        ''')
        
        # Commit the structure changes safely
        conn.commit()
        
    except sqlite3.Error as db_error:
        print(f"Critical Error initializing the database: {db_error}")
    finally:
        # Ensure the connection is always closed to avoid memory locks
        conn.close()

def save_book_data(title, top_words):
    """
    Saves a book title and its top 10 word frequencies to the local database.
    
    If the book already exists, old tracking records are purged before rewriting 
    the new word frequency calculations to keep records clean and up to date.
    
    Parameters:
        title (str): The extracted plain-text title of the book.
        top_words (list of tuples): Contains 10 pairs structured as (word, count).
        
    Returns:
        None
    """
    try:
        conn = sqlite3.connect("gutenberg_books.db")
        cursor = conn.cursor()
        
        # Insert the book title safely. Ignore if it's already logged.
        cursor.execute("INSERT OR IGNORE INTO books (title) VALUES (?)", (title,))
        
        # Find the database row ID associated with this title
        cursor.execute("SELECT id FROM books WHERE title = ?", (title,))
        book_id = cursor.fetchone()[0]
        
        # Flush out any older word frequency entries for this specific book ID
        cursor.execute("DELETE FROM frequencies WHERE book_id = ?", (book_id,))
        
        # Loop through the list and insert each of the top 10 words
        for word, count in top_words:
            cursor.execute('''
                INSERT INTO frequencies (book_id, word, frequency) 
                VALUES (?, ?, ?)
            ''', (book_id, word, count))
            
        # Commit transactional modifications to the disk file
        conn.commit()
        
    except sqlite3.Error as db_error:
        print(f"Error saving data to the database: {db_error}")
        raise db_error
    finally:
        conn.close()

def get_book_data(title):
    """
    Queries the local database for a book title and extracts its top words.
    
    Performs a case-insensitive search matching the title parameter string.
    
    Parameters:
        title (str): The search input string provided by the user.
        
    Returns:
        list of tuples: Returns (word, frequency) matches if found, otherwise None.
    """
    try:
        conn = sqlite3.connect("gutenberg_books.db")
        cursor = conn.cursor()
        
        # Execute case-insensitive lookup using the LOWER operator
        cursor.execute("SELECT id FROM books WHERE LOWER(title) = LOWER(?)", (title,))
        book_row = cursor.fetchone()
        
        if book_row:
            book_id = book_row[0]
            # Pull top words ordered highest frequency first
            cursor.execute('''
                SELECT word, frequency FROM frequencies 
                WHERE book_id = ? 
                ORDER BY frequency DESC
            ''', (book_id,))
            return cursor.fetchall()
        
        # Explicit return if no matching database rows are fetched
        return None
        
    except sqlite3.Error as db_error:
        print(f"Error reading from database: {db_error}")
        return None
    finally:
        conn.close()
