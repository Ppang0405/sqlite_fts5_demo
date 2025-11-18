# SQLite FTS5 Performance Demonstration

This project demonstrates the performance difference between traditional SQL LIKE queries and SQLite's FTS5 (Full Text Search 5) extension.

## 🚀 Quick Results

With realistic document sizes (20,000 documents, ~4,500 characters each):

- **Single term search**: 55-144x faster with FTS5
- **Multi-term AND queries**: 58-66x faster
- **Overall performance**: **47.73x speedup (97.9% time saved)**

See [PERFORMANCE_RESULTS.md](PERFORMANCE_RESULTS.md) for detailed benchmarks.

## Overview

FTS5 is SQLite's full-text search extension that provides dramatically faster text search capabilities compared to traditional LIKE queries. This demo creates a document management system and compares search performance across different scenarios.

## Features

- **Document Management System**: Complete schema with users, documents, keywords, and suggestions
- **FTS5 Integration**: Virtual table with automatic synchronization via triggers
- **Performance Comparison**: Side-by-side comparison of LIKE vs FTS5 queries
- **Real-world Simulation**: Generates thousands of documents to demonstrate realistic performance gains

## Reference

Based on the excellent article by Philipp Wagner:
https://www.bytefish.de/blog/experimenting_with_sqlite_fts5.html

## Requirements

- Python 3.7+
- SQLite 3 (with FTS5 support - included in Python's standard library)

## Installation

No additional packages required! Uses only Python standard library.

```bash
# Clone or download this repository
cd sqlite_fts5_demo
```

## Usage

Three different demos are available, each highlighting different aspects of FTS5 performance:

### 1. Basic Demo - Foundation (demo_fts5.py)
Creates a document management system with sample data and runs basic comparisons.

```bash
# Generate 10,000 documents (default)
python3 demo_fts5.py

# Custom number of documents
python3 demo_fts5.py 50000
```

### 2. Advanced Demo - Features (advanced_demo.py)
Shows FTS5 advanced features not possible with LIKE queries.

```bash
# Requires database from basic demo
python3 advanced_demo.py
```

### 3. Realistic Demo - Best Results ⭐ (realistic_demo.py)
Uses realistic document sizes to show true FTS5 advantages.

```bash
# 20,000 documents with ~4,500 characters each
python3 realistic_demo.py 20000

# Quick test with 5,000 documents
python3 realistic_demo.py 5000
```

**Recommended**: Start with `realistic_demo.py` for the most impressive results!

## What the Demo Does

1. **Creates Database Schema**
   - User table
   - Document table (with title and content)
   - Keyword and Suggestion tables
   - Junction tables for many-to-many relationships
   - FTS5 virtual table for full-text search

2. **Populates Sample Data**
   - Generates configurable number of documents
   - Random combinations of titles and content
   - Associates keywords and suggestions with documents

3. **Runs Performance Tests**
   - Searches for multiple terms using both methods:
     - Traditional LIKE query: `WHERE title LIKE '%term%' OR content LIKE '%term%'`
     - FTS5 query: `WHERE fts_document MATCH 'term'`
   - Measures execution time for each method
   - Calculates speedup and performance improvement

4. **Displays Results**
   - Individual query times
   - Speedup factor (how many times faster FTS5 is)
   - Overall statistics
   - Example results with match highlighting

## Expected Results

### Realistic Demo (20,000 documents, ~4,500 chars each)
Best demonstrates FTS5 advantages:

- **Single term search**: 55-144x faster
- **Multi-term queries**: 58-66x faster  
- **Overall speedup**: **47.73x (97.9% time saved)**

### Basic Demo (10,000 documents, shorter content)
With smaller documents:

- **LIKE queries**: 25-80ms per query
- **FTS5 queries**: 1-5ms per query
- **Speedup**: 10-30x faster with FTS5

**Key Insight**: The larger the documents and more complex the queries, the more dramatic FTS5's advantage!

## Key Features Demonstrated

### FTS5 Advantages

1. **Speed**: Much faster than LIKE queries, especially with large datasets
2. **Ranking**: Results ordered by relevance
3. **Snippets**: Highlighted match context with `snippet()` function
4. **Advanced Matching**: Supports phrases, boolean operators, proximity searches

### FTS5 Features Used

```sql
-- Create virtual table
CREATE VIRTUAL TABLE fts_document 
    USING fts5(title, content);

-- Search with match highlighting
SELECT snippet(fts_document, 0, 'match→', '←match', '...', 32)
FROM fts_document
WHERE fts_document MATCH 'search_term'
ORDER BY rank;
```

### Automatic Synchronization

The demo includes triggers to keep the FTS5 table synchronized with the main document table:

- `document_ai`: Trigger on INSERT
- `document_ad`: Trigger on DELETE
- `document_au`: Trigger on UPDATE

## Database Schema

```
user
├── user_id (PK)
├── email
└── preferred_name

document
├── document_id (PK)
├── title
├── filename
├── content
└── last_edited_by (FK → user)

keyword
├── keyword_id (PK)
└── name

suggestion
├── suggestion_id (PK)
└── name

document_keyword (junction)
├── document_id (FK → document)
└── keyword_id (FK → keyword)

document_suggestion (junction)
├── document_id (FK → document)
└── suggestion_id (FK → suggestion)

fts_document (virtual)
├── rowid → document.document_id
├── title
└── content
```

## Example Output

```
======================================================================
SQLite FTS5 Performance Demonstration
======================================================================

Setting up database...
✓ Database schema created successfully
Generating 10000 documents...
  Generated 1000/10000 documents...
  ...
✓ Successfully populated database with 10000 documents

======================================================================
Performance Comparison Results
======================================================================

Searching for: 'OpenCV'
----------------------------------------------------------------------
  Without FTS5 (LIKE): 10 results in 0.0523 seconds
  With FTS5:          10 results in 0.0018 seconds
  Speedup:            29.06x faster with FTS5

Searching for: 'Machine Learning'
----------------------------------------------------------------------
  Without FTS5 (LIKE): 10 results in 0.0487 seconds
  With FTS5:          10 results in 0.0015 seconds
  Speedup:            32.47x faster with FTS5

======================================================================
Summary
======================================================================
Total time without FTS5 (LIKE): 0.2456 seconds
Total time with FTS5:           0.0083 seconds
Overall speedup:                29.59x faster with FTS5
Performance improvement:        96.6%
```

## Learn More

- [SQLite FTS5 Documentation](https://www.sqlite.org/fts5.html)
- [Original Article by Philipp Wagner](https://www.bytefish.de/blog/experimenting_with_sqlite_fts5.html)

## License

This is a demonstration project. Feel free to use and modify as needed.

