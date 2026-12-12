#!/bin/sh
# Count nonempty records in a stream.
awk 'NF {count++} END {print count+0}'
