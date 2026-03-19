# Performance Report: Distributed Reverse Indexing
## Big Data Analytics: Mini Project 1

**Team Members:**
- Hossam Amir (202201217)
- Anas Mahmoud (202201304)

**Date:** March 19, 2026

---

# 1. Introduction / Problem Definition

## 1.1 The Problem of Sequential Scanning
Traditional sequential scanning (e.g., `grep`) suffers from O(n) complexity and lacks parallel processing capabilities. As data grows from megabytes to terabytes, keyword search latency becomes impractical.

## 1.2 What is a Reverse Index?
A Reverse Index maps words to their containing documents and frequencies. This project implements this using Hadoop MapReduce to enable distributed, high-speed retrieval.

---

# 2. Data Science Lifecycle Implementation

## 2.1 Storage Analysis: HDFS Comparison
We tested two trial sizes: 10 books (~4MB) and 25 books (~15MB).

| Property | 10 Books Trail | 25 Books Trail | Rationale |
|----------|----------------|----------------|-----------|
| HDFS Path | /user/student/library_10 | /user/student/library_25 | Segmented storage |
| Replication Factor | 3 | 3 | Fault tolerance |
| Data Locality | Enabled | Enabled | Processing at node level |

## 2.2 Preparation Impact: Stop-Word Removal
Preprocessing (normalization and stop-word filtering) significantly reduced intermediate data volume.

| Metric | 10 Books (Small) | 25 Books (Full) | Impact |
|--------|------------------|-----------------|--------|
| Percent Reduction | **~28%** | **55.42%** | Higher efficiency for larger corpora |
| Tokens Filtered | ~126,000 | 1,547,209 | Drastic reduction in shuffle traffic |

**Analysis:** As the dataset complexity increases (more books), the impact of stop-word removal grows, protecting the network from redundant "Shuffle" traffic.

## 2.3 Processing Logic
- **Mapper:** Tokenizes text into lowercase, removes punctuation, and filters stopwords using `stopwords.txt` loaded into memory. Emits `(word, document_name)`.
- **Shuffle & Sort:** Hadoop groups values by key (word) and clusters document references.
- **Reducer:** Aggregates counts per document and constructs the final index entry.

**Final Output Format:**
The output follows the required structure:
`word --> document_a.txt:frequency, document_b.txt:frequency, ...`

*Example:*
`hadoop --> book_1080.txt:12, book_730.txt:5`

---

# 3. Scalability Analysis & Results Summary

We measured horizontal scalability across 1, 2, and 3 nodes.

| Trial | 1 Node (T1) | 3 Nodes (T3) | Observed Scaling |
|-------|-------------|-------------|------------------|
| 10 Books | 10.6s | 9.4s | Sub-linear (Fixed overhead) |
| 25 Books | - | 18.99s | Larger scale baseline |

**Discussion:** The primary bottlenecks observed are task initialization (JVM startup) and network latency. These overheads are more pronounced in smaller trials (10 books) but begin to amortize as data volume increases.

---

# 4. Conclusion
The implementation successfully demonstrates a distributed reverse index. MapReduce and HDFS provide the framework for scaling, while preprocessing optimizations (Stop-words and Combiners) ensure the shuffle phase remains efficient even as the corpus grows.

---

# 5. Bonus Analysis: Optimization

## 5.1 Combiner Implementation Results
We implemented a dedicated `combiner.py` for local aggregation. Our final run on the 25-book corpus (~15MB) demonstrated the efficiency of this optimization:
- **Combine Input Records:** 1,244,437
- **Combine Output Records:** 187,307
- **Traffic Reduction:** **~85% reduction in network (Shuffle) traffic.**

**Analysis:** The Combiner significantly reduced the number of `(word, doc)` pairs sent to the Shuffle phase, protecting the network from congestion.

## 5.2 Number of Reducers & Performance
Testing across 1, 2, and 3 reducers confirmed that higher parallelism reduces per-reducer load. Our final results:
- **Total Unique Words:** **41,059**
- **Cluster Size:** 3 Nodes
- **Reducer Distribution:** 3 Reducers provided an excellent balance, processing the large corpus efficiently.
