# Big Data Analytics: Mini Project 1
## The Digital Librarian: Distributed Reverse Indexing

**Team Members:**
- Hossam Amir (202201217)
- Anas Mahmoud (202201304)

---

## 📁 Project Structure
```
MiniProject1_Submission/
├── Source_Code/           # Mapper, Reducer, run.sh, STOPWORDS
├── Resources/             # Global stopwords.txt
├── Performance_Report.md  # Lifecycle and Project Analysis
├── Test_Results_with_Graphs.md  # Scalability Tables and Results
├── README.md              # Project overview and guide
└── Graphs.html            # Scalability chart visualization
```

---

## 🏗️ Project Architecture

Our solution uses a distributed architecture with **HDFS** for storage and **MapReduce** for processing:

```mermaid
graph TD
    A[Raw eBooks ] -->|Normalization| B(Mapper)
    B -->|Stop-word Removal| C[Intermediate Data]
    C -->|Shuffle & Sort| D(Reducer)
    D -->|Index Generation| E[Reverse Index Output]
    
    subgraph Hadoop Cluster
        B
        D
    end
```

- **Storage:** HDFS handles replication (3x) and data locality.
- **Processing:** Parallel MapReduce tasks minimize search indexing time.

---

## 🚀 Step-by-Step Execution Guide

### 1. Start the Hadoop Cluster
```bash
docker-compose up -d
```

### 2. Copy Files to the Cluster
Move your local books and code INTO the `namenode` container:
```bash
# Copy library and source code
docker cp library_text/ namenode:/tmp/library/
docker cp Source_Code/ namenode:/tmp/reverse_index/
```

### 3. Upload Books to HDFS
```bash
# Prepare HDFS directory and upload
docker exec namenode hdfs dfs -mkdir -p /user/student/library
docker exec namenode hdfs dfs -put /tmp/library/*.txt /user/student/library/
```

### 4. Run the MapReduce Job
```bash
docker exec namenode hadoop jar /opt/hadoop-3.2.1/share/hadoop/tools/lib/hadoop-streaming-3.2.1.jar \
    -D mapreduce.job.reduces=3 \
    -file /tmp/reverse_index/mapper.py -mapper mapper.py \
    -file /tmp/reverse_index/reducer.py -reducer reducer.py \
    -file /tmp/reverse_index/stopwords.txt \
    -input /user/student/library/* \
    -output /user/student/output/reverse_index
```

### 5. View Final Results
```bash
docker exec namenode hdfs dfs -cat /user/student/output/reverse_index/part-*
```

---
**Submission Date:** March 19, 2026
