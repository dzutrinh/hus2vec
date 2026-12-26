#!/bin/sh
# Compiles HUS2Vec (src/hus2vec) into out/.
set -e
cd "$(dirname "$0")"
mkdir -p out
javac -encoding UTF-8 -Xlint:-this-escape -d out src/hus2vec/*.java
echo "built -> out/"
echo "  java -cp out hus2vec.HUS2Vec --help"
echo "  java -cp out hus2vec.SyntheticSequenceGenerator --name synth"
