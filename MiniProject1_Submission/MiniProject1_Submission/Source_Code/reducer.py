#!/usr/bin/env python3
"""
Reducer for Distributed Reverse Index
Aggregates word-document pairs and counts frequencies
Output format: word --> doc1:count, doc2:count, ...
"""

import sys
from collections import defaultdict

def main():
    current_word = None
    doc_counts = defaultdict(int)
    
    for line in sys.stdin:
        # Skip empty lines
        line = line.strip()
        if not line:
            continue
        
        # Parse input: word<TAB>value (value can be doc or doc:count)
        try:
            parts = line.split('\t', 1)
            if len(parts) != 2:
                continue
            
            word, val = parts
        except ValueError:
            continue
        
        # If we've moved to a new word, output the previous word's results
        if current_word is not None and word != current_word:
            # Sort documents by count (descending), then by name
            sorted_docs = sorted(doc_counts.items(), key=lambda x: (-x[1], x[0]))
            
            # Format output: doc1:count, doc2:count, ...
            doc_list = ', '.join("{}:{}".format(doc, count) for doc, count in sorted_docs)
            
            # Emit final result
            print("{} --> {}".format(current_word, doc_list))
            
            # Reset for new word
            doc_counts = defaultdict(int)
        
        # Aggregate counts
        if ':' in val:
            d_name, d_count = val.split(':', 1)
            doc_counts[d_name] += int(d_count)
        else:
            doc_counts[val] += 1
            
        current_word = word
    
    # Don't forget the last word!
    if current_word is not None:
        # Sort documents by count (descending), then by name
        sorted_docs = sorted(doc_counts.items(), key=lambda x: (-x[1], x[0]))
        
        # Format output: doc1:count, doc2:count, ...
        doc_list = ', '.join("{}:{}".format(doc, count) for doc, count in sorted_docs)
        
        # Emit final result
        print("{} --> {}".format(current_word, doc_list))

if __name__ == '__main__':
    main()
