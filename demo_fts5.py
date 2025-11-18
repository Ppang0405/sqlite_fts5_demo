"""
SQLite FTS5 Performance Demonstration

This script demonstrates the performance difference between:
1. Traditional LIKE queries
2. FTS5 (Full Text Search 5) queries

Reference: https://www.bytefish.de/blog/experimenting_with_sqlite_fts5.html
"""

import sqlite3
import time
import random
from typing import List, Tuple

# Sample data for generating documents
SAMPLE_TITLES = [
    "Machine Learning with OpenCV",
    "Face Recognition with GNU Octave/MATLAB",
    "Deep Learning Fundamentals",
    "Computer Vision Applications",
    "Neural Networks and Deep Learning",
    "Image Processing Techniques",
    "Pattern Recognition Methods",
    "Artificial Intelligence Overview",
    "Data Science and Analytics",
    "Python Programming Guide",
    "OpenCV Tutorial for Beginners",
    "TensorFlow and Keras Integration",
    "Natural Language Processing",
    "Big Data Technologies",
    "Cloud Computing Essentials"
]

SAMPLE_KEYWORDS = [
    "Machine Learning", "OpenCV", "Deep Learning", "Computer Vision",
    "Neural Networks", "Image Processing", "Pattern Recognition",
    "Artificial Intelligence", "Data Science", "Python", "TensorFlow",
    "Keras", "NLP", "Big Data", "Cloud Computing"
]

SAMPLE_CONTENT_PARTS = [
    "This document covers the Machine Learning API of the OpenCV2 C++ API.",
    "It helps you with setting up your system and gives a brief introduction.",
    "Support Vector Machines and Neural Networks are explained in detail.",
    "Face Recognition techniques using Eigenfaces and Fisherfaces methods.",
    "Deep Learning fundamentals and applications in computer vision.",
    "Image processing techniques for real-world applications.",
    "Pattern recognition methods and their practical implementations.",
    "Artificial Intelligence concepts and modern approaches.",
    "Data Science workflows and analytical techniques.",
    "Python programming best practices and advanced features.",
    "OpenCV installation guide and basic operations.",
    "TensorFlow model building and training procedures.",
    "Natural Language Processing with modern transformer models.",
    "Big Data processing frameworks and distributed computing.",
    "Cloud Computing architectures and deployment strategies."
]


def create_database_schema(conn: sqlite3.Connection) -> None:
    """
    Create the database schema for the document management system.
    
    Args:
        conn: SQLite database connection
    """
    cursor = conn.cursor()
    
    # User table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS user (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT NOT NULL CHECK (length(email) <= 1000),
            preferred_name TEXT NOT NULL CHECK (length(preferred_name) <= 1000),
            last_edited_by INTEGER NOT NULL,
            row_version INTEGER DEFAULT 1,
            valid_from TEXT NOT NULL DEFAULT (strftime('%Y-%m-%d %H:%M:%f', 'now')),
            valid_to TEXT NULL DEFAULT '9999-12-31',
            CONSTRAINT user_last_edited_by_fkey 
                FOREIGN KEY (last_edited_by)
                REFERENCES user(user_id)
        )
    """)
    
    # Document table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS document (
            document_id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL CHECK (length(title) <= 1000),
            filename TEXT NOT NULL CHECK (length(filename) <= 1000),
            content TEXT NULL,
            data BLOB NULL,
            last_edited_by INTEGER NOT NULL,
            row_version INTEGER DEFAULT 1,
            valid_from TEXT NOT NULL DEFAULT (strftime('%Y-%m-%d %H:%M:%f', 'now')),
            valid_to TEXT NULL DEFAULT '9999-12-31',
            CONSTRAINT document_last_edited_by_fkey 
                FOREIGN KEY (last_edited_by)
                REFERENCES user(user_id)
        )
    """)
    
    # Keyword table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS keyword (
            keyword_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL CHECK (length(name) <= 255),
            last_edited_by INTEGER NOT NULL,
            row_version INTEGER DEFAULT 1,
            valid_from TEXT NOT NULL DEFAULT (strftime('%Y-%m-%d %H:%M:%f', 'now')),
            valid_to TEXT NULL DEFAULT '9999-12-31',
            CONSTRAINT keyword_last_edited_by_fkey 
                FOREIGN KEY (last_edited_by)
                REFERENCES user(user_id)
        )
    """)
    
    # Suggestion table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS suggestion (
            suggestion_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL CHECK (length(name) <= 255),
            last_edited_by INTEGER NOT NULL,
            row_version INTEGER DEFAULT 1,
            valid_from TEXT NOT NULL DEFAULT (strftime('%Y-%m-%d %H:%M:%f', 'now')),
            valid_to TEXT NULL DEFAULT '9999-12-31',
            CONSTRAINT suggestion_last_edited_by_fkey 
                FOREIGN KEY (last_edited_by)
                REFERENCES user(user_id)
        )
    """)
    
    # Document-Keyword junction table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS document_keyword (
            document_keyword_id INTEGER PRIMARY KEY AUTOINCREMENT,
            document_id INTEGER NOT NULL,
            keyword_id INTEGER NOT NULL,
            last_edited_by INTEGER NOT NULL,
            row_version INTEGER DEFAULT 1,
            valid_from TEXT NOT NULL DEFAULT (strftime('%Y-%m-%d %H:%M:%f', 'now')),
            valid_to TEXT NULL DEFAULT '9999-12-31',
            CONSTRAINT document_keyword_document_id_fkey 
                FOREIGN KEY (document_id)
                REFERENCES document(document_id),
            CONSTRAINT document_keyword_keyword_id_fkey 
                FOREIGN KEY (keyword_id)
                REFERENCES keyword(keyword_id),
            CONSTRAINT document_keyword_last_edited_by_fkey 
                FOREIGN KEY (last_edited_by)
                REFERENCES user(user_id)
        )
    """)
    
    # Document-Suggestion junction table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS document_suggestion (
            document_suggestion_id INTEGER PRIMARY KEY AUTOINCREMENT,
            document_id INTEGER NOT NULL,
            suggestion_id INTEGER NOT NULL,
            last_edited_by INTEGER NOT NULL,
            row_version INTEGER DEFAULT 1,
            valid_from TEXT NOT NULL DEFAULT (strftime('%Y-%m-%d %H:%M:%f', 'now')),
            valid_to TEXT NULL DEFAULT '9999-12-31',
            CONSTRAINT document_suggestion_document_id_fkey 
                FOREIGN KEY (document_id)
                REFERENCES document(document_id),
            CONSTRAINT document_suggestion_suggestion_id_fkey 
                FOREIGN KEY (suggestion_id)
                REFERENCES suggestion(suggestion_id),
            CONSTRAINT document_suggestion_last_edited_by_fkey 
                FOREIGN KEY (last_edited_by)
                REFERENCES user(user_id)
        )
    """)
    
    # FTS5 Virtual Table for full-text search
    cursor.execute("""
        CREATE VIRTUAL TABLE IF NOT EXISTS fts_document 
            USING fts5(title, content, content='document', content_rowid='document_id')
    """)
    
    # Triggers to keep FTS5 table in sync with document table
    cursor.execute("""
        CREATE TRIGGER IF NOT EXISTS document_ai AFTER INSERT ON document BEGIN
            INSERT INTO fts_document(rowid, title, content) 
            VALUES (new.document_id, new.title, new.content);
        END
    """)
    
    cursor.execute("""
        CREATE TRIGGER IF NOT EXISTS document_ad AFTER DELETE ON document BEGIN
            DELETE FROM fts_document WHERE rowid = old.document_id;
        END
    """)
    
    cursor.execute("""
        CREATE TRIGGER IF NOT EXISTS document_au AFTER UPDATE ON document BEGIN
            DELETE FROM fts_document WHERE rowid = old.document_id;
            INSERT INTO fts_document(rowid, title, content) 
            VALUES (new.document_id, new.title, new.content);
        END
    """)
    
    conn.commit()
    print("✓ Database schema created successfully")


def populate_sample_data(conn: sqlite3.Connection, num_documents: int = 10000) -> None:
    """
    Populate the database with sample data.
    
    Args:
        conn: SQLite database connection
        num_documents: Number of documents to generate
    """
    cursor = conn.cursor()
    
    # Insert system user
    cursor.execute("""
        INSERT INTO user(user_id, email, preferred_name, last_edited_by) 
        VALUES (1, 'admin@example.com', 'System Admin', 1)
    """)
    
    # Insert keywords
    for i, keyword_name in enumerate(SAMPLE_KEYWORDS, 1):
        cursor.execute("""
            INSERT INTO keyword(keyword_id, name, last_edited_by)
            VALUES (?, ?, 1)
        """, (i, keyword_name))
    
    # Insert suggestions
    for i, suggestion_name in enumerate(SAMPLE_TITLES, 1):
        cursor.execute("""
            INSERT INTO suggestion(suggestion_id, name, last_edited_by)
            VALUES (?, ?, 1)
        """, (i, suggestion_name))
    
    print(f"Generating {num_documents} documents...")
    
    # Insert documents
    for i in range(1, num_documents + 1):
        title = random.choice(SAMPLE_TITLES)
        # Add variation to titles
        if random.random() > 0.5:
            title = f"{title} - Part {random.randint(1, 10)}"
        
        filename = f"document_{i}.pdf"
        
        # Generate content by combining random parts
        num_parts = random.randint(3, 8)
        content = " ".join(random.choices(SAMPLE_CONTENT_PARTS, k=num_parts))
        
        cursor.execute("""
            INSERT INTO document(title, filename, content, last_edited_by)
            VALUES (?, ?, ?, 1)
        """, (title, filename, content))
        
        doc_id = cursor.lastrowid
        
        # Add random keywords (1-3 per document)
        num_keywords = random.randint(1, 3)
        keyword_ids = random.sample(range(1, len(SAMPLE_KEYWORDS) + 1), num_keywords)
        for keyword_id in keyword_ids:
            cursor.execute("""
                INSERT INTO document_keyword(document_id, keyword_id, last_edited_by)
                VALUES (?, ?, 1)
            """, (doc_id, keyword_id))
        
        # Add random suggestion
        suggestion_id = random.randint(1, len(SAMPLE_TITLES))
        cursor.execute("""
            INSERT INTO document_suggestion(document_id, suggestion_id, last_edited_by)
            VALUES (?, ?, 1)
        """, (doc_id, suggestion_id))
        
        if i % 1000 == 0:
            print(f"  Generated {i}/{num_documents} documents...")
            conn.commit()
    
    conn.commit()
    print(f"✓ Successfully populated database with {num_documents} documents")


def search_without_fts5(conn: sqlite3.Connection, search_term: str) -> Tuple[List, float]:
    """
    Search documents using traditional LIKE query.
    
    Args:
        conn: SQLite database connection
        search_term: Term to search for
        
    Returns:
        Tuple of (results, execution_time)
    """
    cursor = conn.cursor()
    
    start_time = time.time()
    
    cursor.execute("""
        SELECT 
            d.document_id,
            d.title,
            d.content,
            (
                SELECT GROUP_CONCAT(k.name, ', ')
                FROM document_keyword dk
                INNER JOIN keyword k ON dk.keyword_id = k.keyword_id
                WHERE dk.document_id = d.document_id
            ) as keywords
        FROM document d
        WHERE 
            d.title LIKE ? OR d.content LIKE ?
        LIMIT 10
    """, (f'%{search_term}%', f'%{search_term}%'))
    
    results = cursor.fetchall()
    end_time = time.time()
    
    execution_time = end_time - start_time
    return results, execution_time


def search_with_fts5(conn: sqlite3.Connection, search_term: str) -> Tuple[List, float]:
    """
    Search documents using FTS5 full-text search.
    
    Args:
        conn: SQLite database connection
        search_term: Term to search for
        
    Returns:
        Tuple of (results, execution_time)
    """
    cursor = conn.cursor()
    
    start_time = time.time()
    
    cursor.execute("""
        SELECT 
            d.document_id,
            snippet(f.fts_document, 0, 'match→', '←match', '...', 32) as match_title,
            snippet(f.fts_document, 1, 'match→', '←match', '...', 32) as match_content,
            (
                SELECT GROUP_CONCAT(k.name, ', ')
                FROM document_keyword dk
                INNER JOIN keyword k ON dk.keyword_id = k.keyword_id
                WHERE dk.document_id = d.document_id
            ) as keywords
        FROM fts_document f
        INNER JOIN document d ON f.rowid = d.document_id
        WHERE f.fts_document MATCH ?
        ORDER BY f.rank
        LIMIT 10
    """, (search_term,))
    
    results = cursor.fetchall()
    end_time = time.time()
    
    execution_time = end_time - start_time
    return results, execution_time


def run_performance_comparison(db_path: str, num_documents: int = 10000):
    """
    Run the complete performance comparison demonstration.
    
    Args:
        db_path: Path to SQLite database file
        num_documents: Number of documents to generate for testing
    """
    print("=" * 70)
    print("SQLite FTS5 Performance Demonstration")
    print("=" * 70)
    print()
    
    # Create and populate database
    print("Setting up database...")
    conn = sqlite3.connect(db_path)
    create_database_schema(conn)
    populate_sample_data(conn, num_documents)
    
    # Test queries
    search_terms = ["OpenCV", "Machine Learning", "Neural Networks", "Python", "Deep Learning"]
    
    print()
    print("=" * 70)
    print("Performance Comparison Results")
    print("=" * 70)
    print()
    
    total_like_time = 0
    total_fts5_time = 0
    
    for term in search_terms:
        print(f"Searching for: '{term}'")
        print("-" * 70)
        
        # Search without FTS5 (using LIKE)
        results_like, time_like = search_without_fts5(conn, term)
        total_like_time += time_like
        print(f"  Without FTS5 (LIKE): {len(results_like)} results in {time_like:.4f} seconds")
        
        # Search with FTS5
        results_fts5, time_fts5 = search_with_fts5(conn, term)
        total_fts5_time += time_fts5
        print(f"  With FTS5:          {len(results_fts5)} results in {time_fts5:.4f} seconds")
        
        # Calculate speedup
        if time_fts5 > 0:
            speedup = time_like / time_fts5
            print(f"  Speedup:            {speedup:.2f}x faster with FTS5")
        
        print()
    
    # Summary
    print("=" * 70)
    print("Summary")
    print("=" * 70)
    print(f"Total time without FTS5 (LIKE): {total_like_time:.4f} seconds")
    print(f"Total time with FTS5:           {total_fts5_time:.4f} seconds")
    
    if total_fts5_time > 0:
        overall_speedup = total_like_time / total_fts5_time
        print(f"Overall speedup:                {overall_speedup:.2f}x faster with FTS5")
        percentage_improvement = ((total_like_time - total_fts5_time) / total_like_time) * 100
        print(f"Performance improvement:        {percentage_improvement:.1f}%")
    
    print()
    print("=" * 70)
    print("Example FTS5 Query Result")
    print("=" * 70)
    
    # Show a detailed example
    results, _ = search_with_fts5(conn, "OpenCV")
    if results:
        result = results[0]
        print(f"Document ID: {result[0]}")
        print(f"Title:       {result[1]}")
        print(f"Content:     {result[2]}")
        print(f"Keywords:    {result[3]}")
    
    print()
    print("Reference: https://www.bytefish.de/blog/experimenting_with_sqlite_fts5.html")
    
    conn.close()


if __name__ == "__main__":
    import sys
    import os
    
    db_path = "demo_fts5.db"
    num_docs = 10000
    
    if len(sys.argv) > 1:
        num_docs = int(sys.argv[1])
    
    # Remove existing database to start fresh
    if os.path.exists(db_path):
        os.remove(db_path)
        print(f"Removed existing database: {db_path}")
    
    print(f"Database: {db_path}")
    print(f"Documents to generate: {num_docs}")
    print()
    
    run_performance_comparison(db_path, num_docs)
    
    print()
    print("✓ Demo completed!")
    print(f"✓ Database saved to: {db_path}")

