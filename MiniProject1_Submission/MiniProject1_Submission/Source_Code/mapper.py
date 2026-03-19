#!/usr/bin/env python3
"""
Mapper for Distributed Reverse Index
Reads text from stdin, tokenizes, filters stopwords, emits (word, document)

For Hadoop Streaming, the input filename is available via environment variable
'map_input_file' which is set for each mapper task.
"""

import sys
import re
import os

# Load stopwords into memory
stopwords = set()
try:
    script_dir = os.path.dirname(os.path.abspath(__file__))
    stopwords_file = os.path.join(script_dir, 'stopwords.txt')
    
    with open(stopwords_file, 'r', encoding='utf-8') as f:
        for line in f:
            word = line.strip().lower()
            if word:
                stopwords.add(word)
except FileNotFoundError:
    sys.stderr.write("Warning: stopwords.txt not found\n")

# Get input filename from Hadoop environment variable
# This is set per mapper task in Hadoop Streaming
doc_name = os.environ.get('map_input_file', 'document.txt')
if doc_name:
    doc_name = os.path.basename(doc_name)
else:
    doc_name = 'document.txt'

def tokenize(text):
    """Tokenize text: lowercase, remove punctuation, split"""
    text = text.lower()
    text = re.sub(r'[^a-z\s]', ' ', text)
    return text.split()

def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        
        words = tokenize(line)
        
        for word in words:
            if word not in stopwords and len(word) > 1:
                print("{}\t{}".format(word, doc_name))

if __name__ == '__main__':
    main()
