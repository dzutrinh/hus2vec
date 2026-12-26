package hus2vec;

/** A mined high-utility sequential pattern together with its occurrence list. */
public final class Pattern {
    /** Items in order, with -1 separating consecutive itemsets (no leading or trailing -1). */
    public final int[] tokens;
    /** Number of items (tokens that are not -1). */
    public final int length;
    public final long utility;
    public final int support;
    /** Sequence ids containing the pattern, ascending. May be null when occurrences are not kept. */
    public final int[] sids;
    /** utils[k] = u(pattern, sids[k]). Parallel to sids. */
    public final int[] utils;

    Pattern(int[] tokens, int length, long utility, int support, int[] sids, int[] utils) {
        this.tokens = tokens;
        this.length = length;
        this.utility = utility;
        this.support = support;
        this.sids = sids;
        this.utils = utils;
    }

    public int itemsetCount() {
        int c = 1;
        for (int t : tokens) {
            if (t == -1) {
                c++;
            }
        }
        return c;
    }

    /** SPMF style: "1 2 -1 3 -1". */
    @Override
    public String toString() {
        StringBuilder sb = new StringBuilder();
        for (int t : tokens) {
            sb.append(t).append(' ');
        }
        sb.append("-1");
        return sb.toString();
    }
}
