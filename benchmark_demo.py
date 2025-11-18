"""
High-Performance SQLite FTS5 Benchmark

This script is optimized for large-scale benchmarking (up to millions of records).
Use this to see FTS5's dramatic advantages with production-scale data.

Usage:
    python3 benchmark_demo.py --records 1000000
    python3 benchmark_demo.py -r 100000 --quick

Reference: https://www.bytefish.de/blog/experimenting_with_sqlite_fts5.html
"""

import sqlite3
import time
import random
import argparse
import sys


# Longer, more realistic content templates for variety
CONTENT_TEMPLATES = [
    """
    Machine Learning has revolutionized computer vision applications. OpenCV provides
    comprehensive tools for implementing ML algorithms efficiently. Deep neural networks
    combined with OpenCV enable real-time object detection and recognition. TensorFlow
    and PyTorch integration makes deployment seamless. The training process requires
    substantial computational resources and large datasets. Transfer learning has emerged
    as a practical approach for limited data scenarios. Modern architectures achieve
    remarkable accuracy across various computer vision tasks. Edge deployment requires
    model optimization and quantization techniques.
    """,
    """
    Face Recognition technology using deep learning has achieved near-human accuracy.
    Eigenfaces and Fisherfaces methods were early breakthroughs. Modern CNN architectures
    learn hierarchical facial features automatically. FaceNet uses triplet loss for
    embedding generation. Dlib and OpenCV provide robust face detection implementations.
    Privacy concerns drive on-device processing and federated learning adoption. Biometric
    authentication systems rely on these technologies. Real-world deployments must handle
    varying lighting conditions and pose variations.
    """,
    """
    Neural Networks consist of interconnected layers processing information hierarchically.
    Deep learning enables automatic feature extraction from raw data. Backpropagation and
    gradient descent optimize network weights. ReLU activation functions address vanishing
    gradients. Convolutional layers detect spatial patterns in images. Recurrent networks
    handle sequential data effectively. LSTM cells maintain long-term dependencies. Attention
    mechanisms revolutionized natural language processing. Transformer architectures now
    dominate multiple domains beyond text processing.
    """,
    """
    Computer Vision Applications span healthcare, automotive, retail, and security sectors.
    Medical imaging analysis detects diseases from X-rays and MRIs. Autonomous vehicles
    perceive environments using camera and LiDAR fusion. Retail automation enables
    checkout-free stores. Surveillance systems perform real-time threat detection. Agricultural
    drones monitor crop health and pest infestations. Augmented reality overlays digital
    information on physical scenes. Sports analytics tracks player movements and strategies.
    Industrial quality control identifies manufacturing defects automatically.
    """,
    """
    Image Processing Techniques form computer vision foundations. Filtering operations
    reduce noise while preserving important features. Edge detection algorithms identify
    object boundaries. Morphological operations analyze binary image shapes. Color space
    transformations enable intuitive manipulations. Histogram equalization enhances contrast.
    Feature detection using SIFT, SURF, and ORB enables robust matching. Geometric transforms
    align images across different views. Frequency domain processing analyzes periodic patterns.
    Segmentation partitions images into meaningful regions efficiently.
    """,
]


def create_optimized_schema(conn: sqlite3.Connection) -> None:
    """
    Create optimized database schema for large-scale benchmarking.
    
    Args:
        conn: SQLite database connection
    """
    cursor = conn.cursor()
    
    # Document table with minimal structure for speed
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS document (
            document_id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            category TEXT
        )
    """)
    
    # FTS5 virtual table
    cursor.execute("""
        CREATE VIRTUAL TABLE IF NOT EXISTS fts_document 
            USING fts5(title, content, category, content='document', content_rowid='document_id')
    """)
    
    # Triggers for automatic synchronization
    cursor.execute("""
        CREATE TRIGGER IF NOT EXISTS document_ai AFTER INSERT ON document BEGIN
            INSERT INTO fts_document(rowid, title, content, category) 
            VALUES (new.document_id, new.title, new.content, new.category);
        END
    """)
    
    cursor.execute("""
        CREATE TRIGGER IF NOT EXISTS document_au AFTER UPDATE ON document BEGIN
            DELETE FROM fts_document WHERE rowid = old.document_id;
            INSERT INTO fts_document(rowid, title, content, category) 
            VALUES (new.document_id, new.title, new.content, new.category);
        END
    """)
    
    cursor.execute("""
        CREATE TRIGGER IF NOT EXISTS document_ad AFTER DELETE ON document BEGIN
            DELETE FROM fts_document WHERE rowid = old.document_id;
        END
    """)
    
    conn.commit()


def populate_large_dataset(conn: sqlite3.Connection, num_records: int, batch_size: int = 1000) -> None:
    """
    Efficiently populate database with large number of records.
    
    Args:
        conn: SQLite database connection
        num_records: Number of documents to generate
        batch_size: Number of records to insert per batch
    """
    cursor = conn.cursor()
    
    categories = ["Computer Vision", "Machine Learning", "Deep Learning", "Image Processing", "AI Research"]
    titles_prefix = ["Advanced", "Novel", "Efficient", "Robust", "Scalable", "Optimized", "Modern"]
    titles_topics = ["Methods", "Approaches", "Techniques", "Algorithms", "Systems", "Frameworks"]
    
    print(f"\nGenerating {num_records:,} documents in batches of {batch_size:,}...")
    start_time = time.time()
    
    for batch_start in range(0, num_records, batch_size):
        batch_data = []
        batch_end = min(batch_start + batch_size, num_records)
        
        for i in range(batch_start, batch_end):
            # Generate varied titles
            title = f"Research Paper {i+1}: {random.choice(titles_prefix)} " \
                    f"{random.choice(titles_topics)} in {random.choice(categories)}"
            
            # Create content by combining templates
            num_sections = random.randint(2, 4)
            content_parts = random.choices(CONTENT_TEMPLATES, k=num_sections)
            content = "\n\n".join(content_parts)
            
            category = random.choice(categories)
            
            batch_data.append((title, content, category))
        
        # Batch insert for performance
        cursor.executemany("""
            INSERT INTO document(title, content, category)
            VALUES (?, ?, ?)
        """, batch_data)
        
        conn.commit()
        
        # Progress update
        elapsed = time.time() - start_time
        records_done = batch_end
        records_per_sec = records_done / elapsed if elapsed > 0 else 0
        eta_seconds = (num_records - records_done) / records_per_sec if records_per_sec > 0 else 0
        
        print(f"  Progress: {records_done:,}/{num_records:,} ({records_done/num_records*100:.1f}%) "
              f"| Speed: {records_per_sec:.0f} records/sec "
              f"| ETA: {eta_seconds/60:.1f} min")
    
    total_time = time.time() - start_time
    print(f"\n✓ Generated {num_records:,} documents in {total_time:.1f} seconds")
    print(f"  Average: {num_records/total_time:.0f} records/second")
    
    # Get statistics
    cursor.execute("SELECT AVG(LENGTH(content)) FROM document")
    avg_length = cursor.fetchone()[0]
    print(f"  Average content length: {avg_length:.0f} characters")


def run_benchmark(conn: sqlite3.Connection, num_trials: int = 3) -> None:
    """
    Run comprehensive benchmark comparing LIKE and FTS5.
    
    Args:
        conn: SQLite database connection
        num_trials: Number of times to run each query for averaging
    """
    cursor = conn.cursor()
    
    # Get database info
    cursor.execute("SELECT COUNT(*) FROM document")
    doc_count = cursor.fetchone()[0]
    
    print("\n" + "=" * 80)
    print("HIGH-PERFORMANCE FTS5 BENCHMARK")
    print("=" * 80)
    print(f"Database: {doc_count:,} documents")
    print(f"Trials per query: {num_trials}")
    print()
    
    # Test scenarios optimized for large datasets
    test_scenarios = [
        ("Single term - common", "learning", "learning"),
        ("Single term - specific", "OpenCV", "OpenCV"),
        ("Two terms (AND)", "machine learning", "machine AND learning"),
        ("Three terms (AND)", "deep learning neural", "deep AND learning AND neural"),
        ("Phrase search", "Computer Vision", '"Computer Vision"'),
        ("Complex boolean", "OpenCV TensorFlow", "(OpenCV OR TensorFlow) AND learning"),
    ]
    
    total_like_time = 0
    total_fts5_time = 0
    results_table = []
    
    for scenario_name, like_term, fts5_term in test_scenarios:
        print(f"Benchmark: {scenario_name}")
        print("-" * 80)
        
        # Run LIKE query multiple times
        like_times = []
        for _ in range(num_trials):
            start = time.time()
            if " " in like_term and scenario_name != "Phrase search":
                # Multi-term AND for LIKE
                terms = like_term.split()
                conditions = " AND ".join([f"(title LIKE ? OR content LIKE ?)" for _ in terms])
                params = []
                for term in terms:
                    params.extend([f'%{term}%', f'%{term}%'])
                cursor.execute(f"SELECT COUNT(*) FROM document WHERE {conditions}", params)
            else:
                cursor.execute("""
                    SELECT COUNT(*) FROM document 
                    WHERE title LIKE ? OR content LIKE ?
                """, (f'%{like_term}%', f'%{like_term}%'))
            
            like_count = cursor.fetchone()[0]
            like_times.append(time.time() - start)
        
        avg_like_time = sum(like_times) / len(like_times)
        total_like_time += avg_like_time
        
        # Run FTS5 query multiple times
        fts5_times = []
        for _ in range(num_trials):
            start = time.time()
            cursor.execute("""
                SELECT COUNT(*) FROM fts_document 
                WHERE fts_document MATCH ?
            """, (fts5_term,))
            fts5_count = cursor.fetchone()[0]
            fts5_times.append(time.time() - start)
        
        avg_fts5_time = sum(fts5_times) / len(fts5_times)
        total_fts5_time += avg_fts5_time
        
        speedup = avg_like_time / avg_fts5_time if avg_fts5_time > 0 else 0
        
        print(f"  LIKE:  {like_count:7,} results in {avg_like_time*1000:7.2f}ms (avg of {num_trials})")
        print(f"  FTS5:  {fts5_count:7,} results in {avg_fts5_time*1000:7.2f}ms (avg of {num_trials})")
        print(f"  {'Speedup' if speedup >= 1 else 'Slower'}: {speedup:6.2f}x {'⚡' if speedup >= 10 else ''}")
        print()
        
        results_table.append({
            'scenario': scenario_name,
            'like_ms': avg_like_time * 1000,
            'fts5_ms': avg_fts5_time * 1000,
            'speedup': speedup,
            'like_count': like_count,
            'fts5_count': fts5_count
        })
    
    # Summary
    print("=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print(f"Total LIKE time:  {total_like_time*1000:8.2f}ms")
    print(f"Total FTS5 time:  {total_fts5_time*1000:8.2f}ms")
    
    if total_fts5_time > 0:
        overall_speedup = total_like_time / total_fts5_time
        time_saved = ((total_like_time - total_fts5_time) / total_like_time) * 100
        
        print(f"Overall speedup:  {overall_speedup:8.2f}x")
        print(f"Time saved:       {time_saved:8.1f}%")
        
        if overall_speedup >= 10:
            print("\n🚀 FTS5 is DRAMATICALLY faster with this dataset size!")
        elif overall_speedup >= 2:
            print("\n⚡ FTS5 shows significant performance advantages!")
        else:
            print("\n⚠️  Consider larger documents or more records for better FTS5 advantages")
    
    print()
    print("=" * 80)
    print("DETAILED RESULTS TABLE")
    print("=" * 80)
    print(f"{'Scenario':<25} {'LIKE (ms)':>12} {'FTS5 (ms)':>12} {'Speedup':>10} {'Results':>10}")
    print("-" * 80)
    for r in results_table:
        print(f"{r['scenario']:<25} {r['like_ms']:>12.2f} {r['fts5_ms']:>12.2f} "
              f"{r['speedup']:>9.2f}x {r['fts5_count']:>10,}")
    print("=" * 80)


def main():
    """Main entry point for benchmark demo."""
    parser = argparse.ArgumentParser(
        description='High-Performance SQLite FTS5 Benchmark',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Test with 100k records
  python3 benchmark_demo.py -r 100000
  
  # Test with 1 million records
  python3 benchmark_demo.py --records 1000000
  
  # Quick test with 10k records
  python3 benchmark_demo.py --quick
  
  # Large test with custom batch size
  python3 benchmark_demo.py -r 500000 --batch 5000
        """
    )
    
    parser.add_argument(
        '-r', '--records',
        type=int,
        default=None,
        help='Number of records to generate (default: 100000)'
    )
    
    parser.add_argument(
        '--quick',
        action='store_true',
        help='Quick test with 10,000 records'
    )
    
    parser.add_argument(
        '--batch',
        type=int,
        default=1000,
        help='Batch size for inserts (default: 1000)'
    )
    
    parser.add_argument(
        '--trials',
        type=int,
        default=3,
        help='Number of trials per query (default: 3)'
    )
    
    parser.add_argument(
        '--keep-db',
        action='store_true',
        help='Keep existing database (skip regeneration)'
    )
    
    args = parser.parse_args()
    
    # Determine number of records
    if args.quick:
        num_records = 10000
    elif args.records:
        num_records = args.records
    else:
        num_records = 100000
    
    db_path = "benchmark_fts5.db"
    
    print("=" * 80)
    print("SQLite FTS5 Large-Scale Benchmark")
    print("=" * 80)
    print(f"Database: {db_path}")
    print(f"Target records: {num_records:,}")
    print(f"Batch size: {args.batch:,}")
    print(f"Trials per query: {args.trials}")
    print("=" * 80)
    
    # Check if we should regenerate
    import os
    if args.keep_db and os.path.exists(db_path):
        print(f"\nUsing existing database: {db_path}")
    else:
        if os.path.exists(db_path):
            os.remove(db_path)
            print(f"\nRemoved existing database")
        
        # Create and populate database
        print("\nCreating database schema...")
        conn = sqlite3.connect(db_path)
        create_optimized_schema(conn)
        print("✓ Schema created")
        
        populate_large_dataset(conn, num_records, args.batch)
        conn.close()
    
    # Run benchmark
    print("\nStarting benchmark...")
    conn = sqlite3.connect(db_path)
    run_benchmark(conn, args.trials)
    conn.close()
    
    print()
    print("✓ Benchmark completed!")
    print(f"✓ Database saved to: {db_path}")
    print()
    print("Reference: https://www.bytefish.de/blog/experimenting_with_sqlite_fts5.html")


if __name__ == "__main__":
    main()

