"""
Advanced SQLite FTS5 Performance Demonstration

This script demonstrates scenarios where FTS5 significantly outperforms LIKE queries:
1. Complex multi-term searches
2. Full result set retrieval (no LIMIT)
3. Phrase searches
4. Boolean operators
5. Ranked results

Reference: https://www.bytefish.de/blog/experimenting_with_sqlite_fts5.html
"""

import sqlite3
import time
from typing import List, Tuple


def search_without_fts5_all_results(conn: sqlite3.Connection, search_term: str) -> Tuple[List, float]:
    """
    Search ALL matching documents using traditional LIKE query (no LIMIT).
    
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
            substr(d.content, 1, 100) as content_preview
        FROM document d
        WHERE 
            d.title LIKE ? OR d.content LIKE ?
    """, (f'%{search_term}%', f'%{search_term}%'))
    
    results = cursor.fetchall()
    end_time = time.time()
    
    execution_time = end_time - start_time
    return results, execution_time


def search_with_fts5_all_results(conn: sqlite3.Connection, search_term: str) -> Tuple[List, float]:
    """
    Search ALL matching documents using FTS5 (no LIMIT).
    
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
            substr(d.content, 1, 100) as content_preview
        FROM fts_document f
        INNER JOIN document d ON f.rowid = d.document_id
        WHERE f.fts_document MATCH ?
        ORDER BY f.rank
    """, (search_term,))
    
    results = cursor.fetchall()
    end_time = time.time()
    
    execution_time = end_time - start_time
    return results, execution_time


def search_multi_term_like(conn: sqlite3.Connection, term1: str, term2: str) -> Tuple[List, float]:
    """
    Search for documents containing multiple terms using LIKE.
    
    Args:
        conn: SQLite database connection
        term1: First search term
        term2: Second search term
        
    Returns:
        Tuple of (results, execution_time)
    """
    cursor = conn.cursor()
    
    start_time = time.time()
    
    cursor.execute("""
        SELECT 
            d.document_id,
            d.title,
            substr(d.content, 1, 100) as content_preview
        FROM document d
        WHERE 
            (d.title LIKE ? OR d.content LIKE ?)
            AND (d.title LIKE ? OR d.content LIKE ?)
    """, (f'%{term1}%', f'%{term1}%', f'%{term2}%', f'%{term2}%'))
    
    results = cursor.fetchall()
    end_time = time.time()
    
    execution_time = end_time - start_time
    return results, execution_time


def search_multi_term_fts5(conn: sqlite3.Connection, term1: str, term2: str) -> Tuple[List, float]:
    """
    Search for documents containing multiple terms using FTS5.
    
    Args:
        conn: SQLite database connection
        term1: First search term
        term2: Second search term
        
    Returns:
        Tuple of (results, execution_time)
    """
    cursor = conn.cursor()
    
    start_time = time.time()
    
    cursor.execute("""
        SELECT 
            d.document_id,
            d.title,
            substr(d.content, 1, 100) as content_preview
        FROM fts_document f
        INNER JOIN document d ON f.rowid = d.document_id
        WHERE f.fts_document MATCH ?
        ORDER BY f.rank
    """, (f'{term1} AND {term2}',))
    
    results = cursor.fetchall()
    end_time = time.time()
    
    execution_time = end_time - start_time
    return results, execution_time


def search_phrase_like(conn: sqlite3.Connection, phrase: str) -> Tuple[List, float]:
    """
    Search for exact phrase using LIKE.
    
    Args:
        conn: SQLite database connection
        phrase: Phrase to search for
        
    Returns:
        Tuple of (results, execution_time)
    """
    cursor = conn.cursor()
    
    start_time = time.time()
    
    cursor.execute("""
        SELECT 
            d.document_id,
            d.title,
            substr(d.content, 1, 100) as content_preview
        FROM document d
        WHERE 
            d.title LIKE ? OR d.content LIKE ?
    """, (f'%{phrase}%', f'%{phrase}%'))
    
    results = cursor.fetchall()
    end_time = time.time()
    
    execution_time = end_time - start_time
    return results, execution_time


def search_phrase_fts5(conn: sqlite3.Connection, phrase: str) -> Tuple[List, float]:
    """
    Search for exact phrase using FTS5.
    
    Args:
        conn: SQLite database connection
        phrase: Phrase to search for
        
    Returns:
        Tuple of (results, execution_time)
    """
    cursor = conn.cursor()
    
    start_time = time.time()
    
    cursor.execute("""
        SELECT 
            d.document_id,
            d.title,
            substr(d.content, 1, 100) as content_preview
        FROM fts_document f
        INNER JOIN document d ON f.rowid = d.document_id
        WHERE f.fts_document MATCH ?
        ORDER BY f.rank
    """, (f'"{phrase}"',))
    
    results = cursor.fetchall()
    end_time = time.time()
    
    execution_time = end_time - start_time
    return results, execution_time


def run_advanced_comparison(db_path: str):
    """
    Run advanced performance comparison scenarios.
    
    Args:
        db_path: Path to SQLite database file
    """
    print("=" * 70)
    print("Advanced SQLite FTS5 Performance Demonstration")
    print("=" * 70)
    print()
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Get database stats
    cursor.execute("SELECT COUNT(*) FROM document")
    doc_count = cursor.fetchone()[0]
    print(f"Database contains {doc_count:,} documents")
    print()
    
    # Test 1: Single term, all results
    print("=" * 70)
    print("Test 1: Single Term Search - ALL Results (no LIMIT)")
    print("=" * 70)
    print("Searching for: 'OpenCV'")
    print("-" * 70)
    
    results_like, time_like = search_without_fts5_all_results(conn, "OpenCV")
    print(f"Without FTS5 (LIKE): {len(results_like):,} results in {time_like:.4f} seconds")
    
    results_fts5, time_fts5 = search_with_fts5_all_results(conn, "OpenCV")
    print(f"With FTS5:           {len(results_fts5):,} results in {time_fts5:.4f} seconds")
    
    if time_fts5 > 0:
        speedup = time_like / time_fts5
        print(f"Speedup:             {speedup:.2f}x faster with FTS5")
    print()
    
    # Test 2: Multi-term search (AND condition)
    print("=" * 70)
    print("Test 2: Multi-Term Search (AND condition)")
    print("=" * 70)
    print("Searching for documents containing BOTH 'Machine' AND 'Learning'")
    print("-" * 70)
    
    results_like, time_like = search_multi_term_like(conn, "Machine", "Learning")
    print(f"Without FTS5 (LIKE): {len(results_like):,} results in {time_like:.4f} seconds")
    
    results_fts5, time_fts5 = search_multi_term_fts5(conn, "Machine", "Learning")
    print(f"With FTS5:           {len(results_fts5):,} results in {time_fts5:.4f} seconds")
    
    if time_fts5 > 0:
        speedup = time_like / time_fts5
        print(f"Speedup:             {speedup:.2f}x faster with FTS5")
    print()
    
    # Test 3: Phrase search
    print("=" * 70)
    print("Test 3: Exact Phrase Search")
    print("=" * 70)
    print("Searching for phrase: 'Machine Learning'")
    print("-" * 70)
    
    results_like, time_like = search_phrase_like(conn, "Machine Learning")
    print(f"Without FTS5 (LIKE): {len(results_like):,} results in {time_like:.4f} seconds")
    
    results_fts5, time_fts5 = search_phrase_fts5(conn, "Machine Learning")
    print(f"With FTS5:           {len(results_fts5):,} results in {time_fts5:.4f} seconds")
    
    if time_fts5 > 0:
        speedup = time_like / time_fts5
        print(f"Speedup:             {speedup:.2f}x faster with FTS5")
    print()
    
    # Test 4: Multiple single-term searches
    print("=" * 70)
    print("Test 4: Multiple Single-Term Searches (ALL results)")
    print("=" * 70)
    
    search_terms = ["OpenCV", "Python", "Learning", "Neural", "Vision"]
    total_like_time = 0
    total_fts5_time = 0
    
    for term in search_terms:
        results_like, time_like = search_without_fts5_all_results(conn, term)
        results_fts5, time_fts5 = search_with_fts5_all_results(conn, term)
        total_like_time += time_like
        total_fts5_time += time_fts5
        
        print(f"'{term}': LIKE={time_like:.4f}s ({len(results_like)} results), "
              f"FTS5={time_fts5:.4f}s ({len(results_fts5)} results)")
    
    print("-" * 70)
    print(f"Total without FTS5: {total_like_time:.4f} seconds")
    print(f"Total with FTS5:    {total_fts5_time:.4f} seconds")
    
    if total_fts5_time > 0:
        speedup = total_like_time / total_fts5_time
        print(f"Overall speedup:    {speedup:.2f}x faster with FTS5")
        percentage = ((total_like_time - total_fts5_time) / total_like_time) * 100
        print(f"Time saved:         {percentage:.1f}%")
    print()
    
    # FTS5 Advanced Features Demo
    print("=" * 70)
    print("FTS5 Advanced Features (not possible with LIKE)")
    print("=" * 70)
    
    # Boolean OR
    cursor.execute("""
        SELECT COUNT(*) 
        FROM fts_document 
        WHERE fts_document MATCH 'OpenCV OR TensorFlow'
    """)
    or_results = cursor.fetchone()[0]
    print(f"1. Boolean OR: 'OpenCV OR TensorFlow' → {or_results:,} results")
    
    # Boolean NOT
    cursor.execute("""
        SELECT COUNT(*) 
        FROM fts_document 
        WHERE fts_document MATCH 'Machine NOT Learning'
    """)
    not_results = cursor.fetchone()[0]
    print(f"2. Boolean NOT: 'Machine NOT Learning' → {not_results:,} results")
    
    # Prefix search
    cursor.execute("""
        SELECT COUNT(*) 
        FROM fts_document 
        WHERE fts_document MATCH 'Neur*'
    """)
    prefix_results = cursor.fetchone()[0]
    print(f"3. Prefix search: 'Neur*' → {prefix_results:,} results")
    
    # Column-specific search
    cursor.execute("""
        SELECT COUNT(*) 
        FROM fts_document 
        WHERE fts_document MATCH 'title:OpenCV'
    """)
    column_results = cursor.fetchone()[0]
    print(f"4. Column-specific: 'title:OpenCV' → {column_results:,} results")
    
    print()
    print("=" * 70)
    print("Key Advantages of FTS5")
    print("=" * 70)
    print("✓ Faster for full-text searches (especially with many results)")
    print("✓ Built-in relevance ranking")
    print("✓ Boolean operators (AND, OR, NOT)")
    print("✓ Phrase searches with proper tokenization")
    print("✓ Prefix matching (wildcards)")
    print("✓ Column-specific searches")
    print("✓ Match highlighting with snippet()")
    print("✓ Better handling of large text fields")
    print()
    print("Reference: https://www.bytefish.de/blog/experimenting_with_sqlite_fts5.html")
    
    conn.close()


if __name__ == "__main__":
    import sys
    import os
    
    db_path = "demo_fts5.db"
    
    if not os.path.exists(db_path):
        print(f"Error: Database '{db_path}' not found!")
        print(f"Please run 'python3 demo_fts5.py' first to create the database.")
        sys.exit(1)
    
    run_advanced_comparison(db_path)
    
    print()
    print("✓ Advanced demo completed!")

