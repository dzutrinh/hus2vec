package hus2vec;

import java.util.Arrays;

/**
 * The projection of one pattern onto one sequence: the end positions of the pattern's
 * instances (strictly increasing, at most one per itemset) and, for each end position,
 * the maximum instance utility that reaches it.
 */
final class Projection {
    final Sequence seq;
    int[] pos;
    /** Definition 6 (upper bounds): util[j] is u_k(t, s), the maximum utility of the occurrences of t in s that end in X_k at pos[j]. */
    int[] util;
    int count;
    /** max utility over instances, filled by the miner. */
    int best;
    /**
     * Definition 6 (upper bounds): the part of s in PEU_L(t), the largest util + reach over the end positions with reach > 0
     * (rem in place of reach for the older bounds); filled by the miner.
     */
    long peu;

    Projection(Sequence seq, int capacity) {
        this.seq = seq;
        this.pos = new int[capacity];
        this.util = new int[capacity];
    }

    void add(int p, int u) {
        if (count == pos.length) {
            pos = Arrays.copyOf(pos, count * 2);
            util = Arrays.copyOf(util, count * 2);
        }
        pos[count] = p;
        util[count] = u;
        count++;
    }
}
