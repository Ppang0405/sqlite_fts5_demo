"""
Realistic SQLite FTS5 Performance Demonstration

This demonstrates FTS5 advantages with:
- Larger text documents (realistic article/document sizes)
- Complex multi-term queries
- Real-world search patterns

Reference: https://www.bytefish.de/blog/experimenting_with_sqlite_fts5.html
"""

import sqlite3
import time
import random


# Longer, more realistic content
LONG_CONTENT_TEMPLATES = [
    """
    Machine Learning has revolutionized the field of computer vision. OpenCV provides
    a comprehensive library for implementing various machine learning algorithms.
    The integration of deep learning frameworks like TensorFlow and PyTorch with OpenCV
    has made it possible to deploy sophisticated neural networks for real-time image
    processing tasks. Support Vector Machines (SVMs) were among the first machine learning
    algorithms to be widely adopted in computer vision applications. These algorithms
    excel at classification tasks and have been used extensively in face recognition,
    object detection, and image segmentation. The advent of convolutional neural networks
    has further enhanced the capabilities of computer vision systems. Modern architectures
    like ResNet, VGG, and YOLO have achieved remarkable accuracy in various tasks.
    The training process for these networks requires substantial computational resources
    and large datasets. Transfer learning has emerged as a practical approach to leverage
    pre-trained models and adapt them to specific tasks with limited data. OpenCV's DNN
    module provides support for loading and running models trained with popular frameworks.
    This interoperability has made it easier for developers to integrate state-of-the-art
    models into their applications without worrying about framework-specific dependencies.
    """,
    """
    Face Recognition technology has evolved significantly over the past decades. The
    Eigenfaces method, based on Principal Component Analysis (PCA), was one of the earliest
    successful approaches. It works by projecting face images onto a low-dimensional
    subspace where classification becomes easier. The Fisherfaces method improved upon
    this by using Linear Discriminant Analysis (LDA) to find discriminative features.
    Modern face recognition systems employ deep learning techniques, particularly
    convolutional neural networks (CNNs). These networks can learn hierarchical
    representations of facial features automatically from data. FaceNet, developed by
    Google, uses a triplet loss function to learn embeddings where distances directly
    correspond to face similarity. DeepFace from Facebook achieved near-human accuracy
    on face verification tasks. The process typically involves face detection, alignment,
    feature extraction, and matching. Dlib and OpenCV provide robust implementations
    for face detection using Histogram of Oriented Gradients (HOG) and cascade classifiers.
    Modern applications include smartphone unlocking, security systems, and photo organization.
    Privacy concerns have led to increased focus on on-device processing and federated
    learning approaches that don't require sending sensitive biometric data to servers.
    """,
    """
    Neural Networks are computational models inspired by biological neural systems.
    They consist of interconnected nodes (neurons) organized in layers. Deep learning
    refers to neural networks with multiple hidden layers, enabling them to learn
    complex hierarchical representations. The backpropagation algorithm, combined with
    gradient descent optimization, allows these networks to learn from data by adjusting
    connection weights. Activation functions like ReLU, sigmoid, and tanh introduce
    non-linearity, enabling networks to model complex patterns. Convolutional Neural
    Networks (CNNs) are specialized for processing grid-like data such as images.
    They use convolutional layers that apply filters to detect features like edges,
    textures, and patterns. Pooling layers reduce spatial dimensions while retaining
    important information. Recurrent Neural Networks (RNNs) are designed for sequential
    data, with connections forming cycles to maintain temporal information. Long Short-Term
    Memory (LSTM) networks address the vanishing gradient problem in standard RNNs.
    Attention mechanisms, particularly in transformer architectures, have revolutionized
    natural language processing and are now being applied to computer vision. Training
    deep networks requires careful consideration of hyperparameters, regularization
    techniques like dropout and batch normalization, and appropriate loss functions.
    """,
    """
    Computer Vision Applications span numerous domains and industries. In healthcare,
    medical image analysis helps diagnose diseases from X-rays, CT scans, and MRIs.
    Deep learning models can detect cancerous tumors, retinal diseases, and other
    abnormalities with high accuracy. Autonomous vehicles rely heavily on computer
    vision for perception, using cameras, LiDAR, and radar to understand their
    environment. Object detection, lane detection, and traffic sign recognition are
    crucial components. In manufacturing, visual inspection systems ensure product
    quality by detecting defects that human inspectors might miss. Retail applications
    include automated checkout systems, inventory management, and customer behavior
    analysis. Agriculture benefits from drone-based crop monitoring, pest detection,
    and yield prediction. Augmented reality applications overlay digital information
    on the physical world, requiring accurate camera pose estimation and scene
    understanding. Surveillance systems use face recognition, anomaly detection, and
    activity recognition to enhance security. Sports analytics employs computer vision
    to track player movements, analyze techniques, and provide insights for training.
    Document analysis and OCR enable automated data extraction from forms, receipts,
    and historical documents. The accessibility features of modern devices, like
    scene description for visually impaired users, demonstrate the social impact
    of computer vision technology.
    """,
    """
    Image Processing Techniques form the foundation of computer vision. Filtering
    operations like Gaussian blur, median filter, and bilateral filter are used for
    noise reduction while preserving important features. Edge detection algorithms
    such as Sobel, Canny, and Laplacian help identify boundaries and contours in images.
    Morphological operations like erosion, dilation, opening, and closing are useful
    for shape analysis and noise removal in binary images. Color space transformations
    between RGB, HSV, LAB, and other spaces enable more intuitive manipulation of
    color information. Histogram equalization enhances image contrast by redistributing
    intensity values. Thresholding techniques, both global and adaptive, separate
    foreground from background. Template matching locates patterns within larger images.
    Feature detection and description using algorithms like SIFT, SURF, ORB, and AKAZE
    enable robust matching across different views and scales. Image pyramids and
    scale-space representations allow processing at multiple resolutions. Geometric
    transformations including rotation, scaling, affine, and perspective transforms
    are essential for image alignment and augmentation. Frequency domain processing
    using Fourier transforms enables analysis and filtering of periodic patterns.
    Image segmentation partitions images into meaningful regions using techniques
    like watershed, graph cuts, and clustering. Modern deep learning approaches
    like U-Net and Mask R-CNN have achieved impressive results in semantic and
    instance segmentation tasks.
    """
]


def create_realistic_database(db_path: str, num_documents: int = 10000):
    """
    Create a database with more realistic, longer documents.
    
    Args:
        db_path: Path to SQLite database file
        num_documents: Number of documents to generate
    """
    print(f"Creating realistic database with {num_documents} documents...")
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create schema
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS document (
            document_id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            category TEXT
        )
    """)
    
    cursor.execute("""
        CREATE VIRTUAL TABLE IF NOT EXISTS fts_document 
            USING fts5(title, content, category, content='document', content_rowid='document_id')
    """)
    
    # Create triggers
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
    
    # Generate documents
    categories = ["Computer Vision", "Machine Learning", "Deep Learning", "Image Processing", "AI Research"]
    
    for i in range(1, num_documents + 1):
        title = f"Research Paper {i}: {random.choice(['Advanced', 'Novel', 'Efficient', 'Robust'])} " \
                f"{random.choice(['Methods', 'Approaches', 'Techniques', 'Algorithms'])} in " \
                f"{random.choice(categories)}"
        
        # Create longer content by combining multiple templates
        num_sections = random.randint(2, 4)
        content_parts = random.choices(LONG_CONTENT_TEMPLATES, k=num_sections)
        content = "\n\n".join(content_parts)
        
        category = random.choice(categories)
        
        cursor.execute("""
            INSERT INTO document(title, content, category)
            VALUES (?, ?, ?)
        """, (title, content, category))
        
        if i % 1000 == 0:
            print(f"  Generated {i}/{num_documents} documents...")
            conn.commit()
    
    conn.commit()
    print(f"✓ Database created with {num_documents} realistic documents")
    
    # Calculate statistics
    cursor.execute("SELECT AVG(LENGTH(content)) FROM document")
    avg_length = cursor.fetchone()[0]
    print(f"  Average content length: {avg_length:.0f} characters")
    
    conn.close()


def run_realistic_comparison(db_path: str):
    """
    Run realistic performance comparison.
    
    Args:
        db_path: Path to SQLite database file
    """
    print()
    print("=" * 70)
    print("Realistic SQLite FTS5 Performance Comparison")
    print("=" * 70)
    print()
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Get document count
    cursor.execute("SELECT COUNT(*) FROM document")
    doc_count = cursor.fetchone()[0]
    print(f"Database: {doc_count:,} documents with realistic content lengths")
    print()
    
    # Complex query scenarios
    test_scenarios = [
        ("Single term - common word", "learning", "learning"),
        ("Single term - specific word", "OpenCV", "OpenCV"),
        ("Two terms (AND)", "neural networks", "neural AND networks"),
        ("Three terms (AND)", "machine learning OpenCV", "machine AND learning AND OpenCV"),
        ("Phrase search", "Computer Vision", '"Computer Vision"'),
        ("Complex boolean", "OpenCV TensorFlow", "(OpenCV OR TensorFlow) AND neural"),
    ]
    
    total_like_time = 0
    total_fts5_time = 0
    
    for scenario_name, like_term, fts5_term in test_scenarios:
        print(f"Scenario: {scenario_name}")
        print("-" * 70)
        
        # LIKE query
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
        like_time = time.time() - start
        total_like_time += like_time
        
        # FTS5 query
        start = time.time()
        cursor.execute("""
            SELECT COUNT(*) FROM fts_document 
            WHERE fts_document MATCH ?
        """, (fts5_term,))
        fts5_count = cursor.fetchone()[0]
        fts5_time = time.time() - start
        total_fts5_time += fts5_time
        
        speedup = like_time / fts5_time if fts5_time > 0 else 0
        
        print(f"  LIKE:  {like_count:6,} results in {like_time:.4f}s")
        print(f"  FTS5:  {fts5_count:6,} results in {fts5_time:.4f}s")
        print(f"  Speedup: {speedup:.2f}x {'faster' if speedup > 1 else 'slower'} with FTS5")
        print()
    
    # Summary
    print("=" * 70)
    print("Summary")
    print("=" * 70)
    print(f"Total LIKE time:  {total_like_time:.4f} seconds")
    print(f"Total FTS5 time:  {total_fts5_time:.4f} seconds")
    
    if total_fts5_time > 0:
        overall_speedup = total_like_time / total_fts5_time
        percentage = ((total_like_time - total_fts5_time) / total_like_time) * 100
        
        print(f"Overall speedup:  {overall_speedup:.2f}x")
        print(f"Time saved:       {percentage:.1f}%")
    
    print()
    print("=" * 70)
    print("When FTS5 Excels")
    print("=" * 70)
    print("✓ Large text fields (articles, documents, emails)")
    print("✓ Complex multi-term searches")
    print("✓ Boolean operators (AND, OR, NOT)")
    print("✓ Phrase searches with proper tokenization")
    print("✓ When relevance ranking is needed")
    print("✓ Prefix/wildcard searches")
    print("✓ Column-specific searches")
    print("✓ Applications requiring highlighting/snippets")
    print()
    print("LIKE is acceptable for:")
    print("• Simple pattern matching")
    print("• Small datasets")
    print("• When index overhead isn't justified")
    print()
    print("Reference: https://www.bytefish.de/blog/experimenting_with_sqlite_fts5.html")
    
    conn.close()


if __name__ == "__main__":
    import sys
    import os
    
    db_path = "realistic_demo.db"
    num_docs = 10000
    
    if len(sys.argv) > 1:
        num_docs = int(sys.argv[1])
    
    # Always recreate for fresh test
    if os.path.exists(db_path):
        os.remove(db_path)
    
    create_realistic_database(db_path, num_docs)
    run_realistic_comparison(db_path)
    
    print()
    print(f"✓ Realistic demo completed!")
    print(f"✓ Database saved to: {db_path}")

