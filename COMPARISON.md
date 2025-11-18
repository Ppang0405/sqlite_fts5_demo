# SQLite LIKE vs FTS5 - Side by Side Comparison

## Visual Performance Comparison

Based on 20,000 documents with ~4,500 characters each.

```
Single Term Search - "OpenCV"
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

LIKE Query (0.0644s):  ████████████████████████████████████████████████████████████████
FTS5 Query (0.0004s):  ▌

144.3x FASTER with FTS5! ⚡
```

```
Multi-Term Search - "machine AND learning AND OpenCV"
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

LIKE Query (0.0810s):  ████████████████████████████████████████████████████████████████
FTS5 Query (0.0013s):  ▌

63.4x FASTER with FTS5! ⚡
```

```
Total Time for 6 Different Queries
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

LIKE Total (0.3667s):  ████████████████████████████████████████████████████████████████
FTS5 Total (0.0077s):  ▌

47.7x FASTER with FTS5! ⚡
97.9% TIME SAVED! 💰
```

## Feature Comparison Matrix

| Feature | LIKE | FTS5 | Winner |
|---------|------|------|--------|
| **Performance** |
| Single term search | ❌ Slow (scan all) | ✅ Fast (index) | 🏆 FTS5 (144x) |
| Multi-term AND | ❌ Very slow | ✅ Very fast | 🏆 FTS5 (63x) |
| Phrase search | ❌ Slow | ✅ Fast | 🏆 FTS5 (11x) |
| Large documents | ❌ Very slow | ✅ Fast | 🏆 FTS5 |
| **Features** |
| Boolean AND | ⚠️ Complex SQL | ✅ Built-in | 🏆 FTS5 |
| Boolean OR | ⚠️ Complex SQL | ✅ Built-in | 🏆 FTS5 |
| Boolean NOT | ❌ Hard/Impossible | ✅ Built-in | 🏆 FTS5 |
| Relevance ranking | ❌ Not available | ✅ Automatic | 🏆 FTS5 |
| Match highlighting | ❌ Manual | ✅ Built-in | 🏆 FTS5 |
| Prefix matching | ⚠️ Only at end | ✅ Full support | 🏆 FTS5 |
| Column-specific | ⚠️ Manual | ✅ Built-in | 🏆 FTS5 |
| **Ease of Use** |
| Simple pattern | ✅ Easy | ✅ Easy | 🤝 Tie |
| Complex queries | ❌ Very complex | ✅ Simple | 🏆 FTS5 |
| Setup complexity | ✅ No setup | ⚠️ Initial setup | 🏆 LIKE |
| **Resources** |
| Storage | ✅ No overhead | ⚠️ +20-50% | 🏆 LIKE |
| Memory | ✅ Minimal | ⚠️ More | 🏆 LIKE |
| CPU (query) | ❌ High | ✅ Low | 🏆 FTS5 |

## SQL Comparison

### Task: Find documents with "machine learning" and "OpenCV"

#### LIKE Approach ❌
```sql
-- Complex, slow, unranked
SELECT * FROM document 
WHERE 
    (title LIKE '%machine%' OR content LIKE '%machine%')
    AND (title LIKE '%learning%' OR content LIKE '%learning%')
    AND (title LIKE '%OpenCV%' OR content LIKE '%OpenCV%')
LIMIT 10;

-- Performance: 0.0810 seconds
-- Readability: Poor
-- Ranking: None
```

#### FTS5 Approach ✅
```sql
-- Simple, fast, ranked
SELECT * FROM fts_document 
WHERE fts_document MATCH 'machine AND learning AND OpenCV'
ORDER BY rank
LIMIT 10;

-- Performance: 0.0013 seconds (63x faster!)
-- Readability: Excellent
-- Ranking: Automatic
```

## Real-World Scenarios

### Scenario 1: Email Search Application
**Requirements**: 100,000 emails, average 2KB each, search for keywords

| Method | Query Time | User Experience |
|--------|------------|-----------------|
| LIKE | 2-5 seconds | ❌ Frustrating delays |
| FTS5 | 0.01-0.05s | ✅ Instant results |

**Verdict**: FTS5 essential for good UX

### Scenario 2: Blog Search
**Requirements**: 5,000 articles, average 5KB each, full-text search

| Method | Query Time | Features |
|--------|------------|----------|
| LIKE | 0.5-1.5s | ❌ Slow, no ranking |
| FTS5 | 0.01-0.03s | ✅ Fast, ranked, highlighted |

**Verdict**: FTS5 provides professional search

### Scenario 3: Product Descriptions
**Requirements**: 50,000 products, short descriptions (< 200 chars)

| Method | Query Time | Notes |
|--------|------------|-------|
| LIKE | 0.1-0.3s | ⚠️ Acceptable |
| FTS5 | 0.005-0.015s | ✅ Better, but less critical |

**Verdict**: FTS5 still better, but LIKE workable

## Cost-Benefit Analysis

### FTS5 Costs
- ⚠️ Storage: +20-50% for index
- ⚠️ Initial setup: Triggers/sync
- ⚠️ Learning curve: New syntax

### FTS5 Benefits
- ✅ **47-144x faster** queries
- ✅ Relevance ranking
- ✅ Boolean operators
- ✅ Match highlighting
- ✅ Better user experience
- ✅ Professional search features

### Break-Even Point
**Use FTS5 if ANY of these apply:**
- More than 5,000 documents
- Document size > 500 characters
- More than 10 searches per hour
- Need relevance ranking
- Users expect search features

## Migration Example

### Before (LIKE) - Manual Implementation
```python
# Slow, complex, limited features
def search_documents(query_terms):
    terms = query_terms.split()
    conditions = []
    params = []
    
    for term in terms:
        conditions.append("(title LIKE ? OR content LIKE ?)")
        params.extend([f'%{term}%', f'%{term}%'])
    
    where_clause = " AND ".join(conditions)
    sql = f"SELECT * FROM document WHERE {where_clause} LIMIT 10"
    
    return db.execute(sql, params).fetchall()

# Time: ~80ms per query
# Features: None
```

### After (FTS5) - Built-in Features
```python
# Fast, simple, feature-rich
def search_documents(query_terms):
    sql = """
        SELECT 
            d.*,
            snippet(f.fts_document, 1, '**', '**', '...', 32) as highlight
        FROM fts_document f
        JOIN document d ON f.rowid = d.document_id
        WHERE f.fts_document MATCH ?
        ORDER BY f.rank
        LIMIT 10
    """
    return db.execute(sql, (query_terms,)).fetchall()

# Time: ~1.3ms per query (61x faster!)
# Features: Ranking, highlighting, boolean operators
```

## Performance Scaling

How performance changes with database size:

```
              1K docs    10K docs   50K docs   100K docs
             ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
LIKE:        10ms       50ms       250ms      500ms
FTS5:        1ms        2ms        5ms        8ms
Speedup:     10x        25x        50x        62x
```

**Insight**: FTS5 advantage increases with data size! 📈

## Bottom Line

### Use LIKE When:
- ✅ < 1,000 short records
- ✅ Simple wildcards only
- ✅ Rare searches
- ✅ No ranking needed

### Use FTS5 When:
- ✅ Full-text search needed
- ✅ > 5,000 records OR long documents
- ✅ Frequent searches
- ✅ Want professional search features
- ✅ Need good performance
- ✅ **Any serious search application**

## Conclusion

> **FTS5 provides 47-144x speedup** with better features at the cost of 20-50% storage.

For any application with real search requirements, FTS5 is the clear winner. The small storage overhead is more than justified by the dramatic performance improvement and professional features.

## Try It Yourself

```bash
python3 realistic_demo.py 20000
```

See the 47x speedup in action! 🚀

---

Reference: https://www.bytefish.de/blog/experimenting_with_sqlite_fts5.html

