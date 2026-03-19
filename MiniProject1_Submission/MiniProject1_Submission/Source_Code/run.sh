#!/bin/bash
#
# Run Reverse Index MapReduce Job
# Usage: ./run.sh [num_reducers]
#

# Configuration
INPUT_HDFS="/user/student/library"
OUTPUT_HDFS="/user/student/output/reverse_index"
MAPPER="mapper.py"
REDUCER="reducer.py"
NUM_REDUCERS=${1:-3}  # Default to 3 reducers

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "=============================================="
echo "  Reverse Index - MapReduce Job"
echo "=============================================="
echo ""
echo "Configuration:"
echo "  Input:  $INPUT_HDFS"
echo "  Output: $OUTPUT_HDFS"
echo "  Reducers: $NUM_REDUCERS"
echo ""

# Remove existing output directory
echo "Removing existing output directory..."
hdfs dfs -rm -r -f $OUTPUT_HDFS > /dev/null 2>&1

# Run the MapReduce job using Hadoop Streaming
echo "Starting MapReduce job from $SCRIPT_DIR..."
echo ""

cd "$SCRIPT_DIR"

hadoop jar $HADOOP_HOME/share/hadoop/tools/lib/hadoop-streaming*.jar \
    -D mapreduce.job.reduces=$NUM_REDUCERS \
    -D mapreduce.job.name="ReverseIndex" \
    -file "$MAPPER" \
    -mapper "python3 $MAPPER" \
    -file "combiner.py" \
    -combiner "python3 combiner.py" \
    -file "$REDUCER" \
    -reducer "python3 $REDUCER" \
    -file "stopwords.txt" \
    -input $INPUT_HDFS/* \
    -output $OUTPUT_HDFS

# Check if job succeeded
if [ $? -eq 0 ]; then
    echo ""
    echo "=============================================="
    echo "  Job Completed Successfully!"
    echo "=============================================="
    echo ""
    echo "Output location: $OUTPUT_HDFS"
    echo ""
    
    # Show output statistics
    echo "Output Statistics:"
    hdfs dfs -cat $OUTPUT_HDFS/part-* | wc -l | xargs echo "  Total unique words:"
    hdfs dfs -cat $OUTPUT_HDFS/part-* | head -20 | xargs -I {} echo "  Sample: {}"
    echo ""
    
    # Show how to view results
    echo "To view full results:"
    echo "  hdfs dfs -cat $OUTPUT_HDFS/part-* | less"
    echo "  hdfs dfs -cat $OUTPUT_HDFS/part-* | grep 'hadoop'"
    echo ""
else
    echo ""
    echo "=============================================="
    echo "  Job Failed!"
    echo "=============================================="
    echo ""
    echo "Check YARN logs for details:"
    echo "  yarn logs -applicationId <application_id>"
    echo ""
    exit 1
fi
