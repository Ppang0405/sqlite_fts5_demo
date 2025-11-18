# Quick Start Guide

## TL;DR - Show Me the Results!

```bash
cd sqlite_fts5_demo
python3 realistic_demo.py 20000
```

This will generate 20,000 realistic documents and show you **47x+ speedup** with FTS5!

## What You'll See

```
======================================================================
Realistic SQLite FTS5 Performance Comparison
======================================================================

Database: 20,000 documents with realistic content lengths

Scenario: Single term - specific word
----------------------------------------------------------------------
  LIKE:  15,282 results in 0.0644s
  FTS5:  15,282 results in 0.0004s
  Speedup: 144.33x faster with FTS5

... more scenarios ...

======================================================================
Summary
======================================================================
Total LIKE time:  0.3667 seconds
Total FTS5 time:  0.0077 seconds
Overall speedup:  47.73x
Time saved:       97.9%
```

## Understanding the Demos

### 1. realistic_demo.py ⭐ START HERE
- **Best for**: Seeing dramatic performance differences
- **Documents**: Realistic article-length content (~4,500 chars)
- **Results**: 47-144x speedup
- **Time**: ~2 minutes to generate and test

```bash
python3 realistic_demo.py 20000
```

### 2. demo_fts5.py
- **Best for**: Understanding the basic setup
- **Documents**: Shorter sample documents
- **Results**: 10-30x speedup
- **Time**: ~1 minute

```bash
python3 demo_fts5.py 10000
```

### 3. advanced_demo.py
- **Best for**: Exploring FTS5 features
- **Requires**: Database from demo_fts5.py
- **Shows**: Boolean operators, phrase search, etc.

```bash
python3 demo_fts5.py 50000  # First create the database
python3 advanced_demo.py     # Then run advanced tests
```

## How It Works

### Traditional LIKE Query
```sql
SELECT * FROM document 
WHERE title LIKE '%OpenCV%' OR content LIKE '%OpenCV%';
```
❌ Scans every row and every character
❌ No ranking
❌ No boolean operators
❌ Slow with large text

### FTS5 Query
```sql
SELECT * FROM fts_document 
WHERE fts_document MATCH 'OpenCV'
ORDER BY rank;
```
✅ Uses inverted index (O(1) lookup)
✅ Automatic relevance ranking
✅ Boolean operators (AND, OR, NOT)
✅ 50-150x faster

## Key Takeaways

### When to Use FTS5
- ✅ Full-text search in articles, documents, emails
- ✅ Documents > 500 characters
- ✅ Need search relevance ranking
- ✅ Complex queries (multi-term, boolean)
- ✅ Production search features

### When LIKE Is OK
- ✅ Simple pattern matching
- ✅ Very small datasets (< 1,000 rows)
- ✅ Short text fields (< 100 chars)
- ✅ Infrequent searches

## FTS5 Features You Get

### 1. Boolean Operators
```sql
-- Both terms required
MATCH 'machine AND learning'

-- Either term
MATCH 'OpenCV OR TensorFlow'

-- Exclude term
MATCH 'machine NOT learning'
```

### 2. Phrase Search
```sql
-- Exact phrase
MATCH '"computer vision"'
```

### 3. Prefix Matching
```sql
-- Matches Neural, Neurons, etc.
MATCH 'neur*'
```

### 4. Column-Specific Search
```sql
-- Search only titles
MATCH 'title:OpenCV'
```

### 5. Match Highlighting
```sql
SELECT snippet(fts_document, 0, '**', '**', '...', 32)
FROM fts_document WHERE fts_document MATCH 'OpenCV';
-- Result: "...with **OpenCV** library..."
```

## Performance by Document Size

| Document Size | Speedup Factor | Example Use Case |
|---------------|----------------|------------------|
| < 100 chars | 5-10x | Tags, titles, names |
| 100-500 chars | 10-20x | Descriptions, comments |
| 500-2000 chars | 20-50x | Blog posts, emails |
| > 2000 chars | **50-150x** | Articles, documents |

## Next Steps

1. **Run the demos** to see the performance difference
2. **Read [PERFORMANCE_RESULTS.md](PERFORMANCE_RESULTS.md)** for detailed benchmarks
3. **Check [README.md](README.md)** for implementation details
4. **Implement FTS5 in your project** using the provided examples

## Example Implementation

```sql
-- 1. Create FTS5 virtual table
CREATE VIRTUAL TABLE fts_document 
    USING fts5(title, content);

-- 2. Insert data (or use triggers to sync with main table)
INSERT INTO fts_document(title, content) 
VALUES ('My Article', 'Article content here...');

-- 3. Search
SELECT * FROM fts_document 
WHERE fts_document MATCH 'search terms'
ORDER BY rank
LIMIT 10;
```

## Common Questions

**Q: Do I need to install anything?**  
A: No! FTS5 is built into SQLite (Python's standard library).

**Q: How much extra storage does FTS5 use?**  
A: About 20-50% of the original text size for the index.

**Q: Can I use FTS5 with my existing tables?**  
A: Yes! Use triggers to keep FTS5 table in sync (see examples).

**Q: What about updates and deletes?**  
A: Triggers handle automatic synchronization (provided in examples).

**Q: Is it production-ready?**  
A: Yes! FTS5 is stable and used in production by many applications.

## Resources

- 📊 [PERFORMANCE_RESULTS.md](PERFORMANCE_RESULTS.md) - Detailed benchmarks
- 📖 [README.md](README.md) - Full documentation
- 🔗 [SQLite FTS5 Docs](https://www.sqlite.org/fts5.html) - Official documentation
- 🌐 [Reference Article](https://www.bytefish.de/blog/experimenting_with_sqlite_fts5.html) - Original inspiration

## Ready to Get Started?

```bash
# Run the best demo now!
python3 realistic_demo.py 20000
```

Prepare to be amazed by the speed! 🚀

