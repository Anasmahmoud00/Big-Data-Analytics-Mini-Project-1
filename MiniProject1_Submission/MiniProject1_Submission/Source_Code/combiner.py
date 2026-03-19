#!/usr/bin/env python3
"""
Combiner for Distributed Reverse Index
Performs local aggregation of word-document counts
Output format: word \t doc:count
"""

import sys
from collections import defaultdict

def main():
    current_word = None
    doc_counts = defaultdict(int)
    
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        
        parts = line.split('\t', 1)
        if len(parts) != 2:
            continue
            
        word, doc = parts
        
        if current_word is not None and word != current_word:
            for d, count in doc_counts.items():
                print("{}\t{}:{}".format(current_word, d, count))
            doc_counts = defaultdict(int)
        
        # Handle both raw doc names and doc:count (in case of double combining)
        if ':' in doc:
            d_name, d_count = doc.split(':', 1)
            doc_counts[d_name] += int(d_count)
        else:
            doc_counts[doc] += 1
            
        current_word = word
    
    if current_word is not None:
        for d, count in doc_counts.items():
            print("{}\t{}:{}".format(current_word, d, count))

if __name__ == '__main__':
    main()
