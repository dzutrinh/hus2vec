package hus2vec;

import java.util.Arrays;

/**
 * One quantitative sequence stored flat: all items of itemset 0, then itemset 1, and so on.
 * Itemsets are sorted ascending by item id and contain no duplicate item.
 */
public final class Sequence {
    /** Sequence id: zero-based index of the sequence in the input file. */
    public final int sid;
    /** Item at each flat position. */
    public int[] items;
    /** Utility of the item occurrence at each flat position. */
    public int[] utils;
    /** Itemset index of each flat position. */
    public int[] itemsetOf;
    /** itemsetStart[k] is the first position of itemset k; itemsetStart[m] == items.length. */
    public int[] itemsetStart;
    /** rem[p] = sum of utils[q] for q > p (remaining utility after position p). */
    public int[] rem;
    /**
     * reach[r][p] = sum of the r largest utilities among the positions after p that a pattern
     * ending in p can still use with r more items under the gap constraint (see computeReach);
     * null if the miner bounds by rem.
     */
    int[][] reach;
    /** Current sequence utility (changes when unpromising items are removed). */
    public long su;
    /** Sequence utility as loaded, before any pruning. Used by the SHARE and TFIDF weights. */
    public final long originalSu;

    Sequence(int sid, int[] items, int[] utils, int[] itemsetStart) {
        this.sid = sid;
        this.items = items;
        this.utils = utils;
        this.itemsetStart = itemsetStart;
        finish();
        this.originalSu = su;
    }

    public int size() {
        return items.length;
    }

    public int itemsetCount() {
        return itemsetStart.length - 1;
    }

    /** Recompute itemsetOf, rem and su from items, utils and itemsetStart. */
    void finish() {
        int n = items.length;
        itemsetOf = new int[n];
        for (int k = 0; k + 1 < itemsetStart.length; k++) {
            for (int p = itemsetStart[k]; p < itemsetStart[k + 1]; p++) {
                itemsetOf[p] = k;
            }
        }
        rem = new int[n];
        long acc = 0;
        for (int p = n - 1; p >= 0; p--) {
            if (acc > Integer.MAX_VALUE) {
                throw new IllegalStateException("sequence " + sid + ": utility sum exceeds int range");
            }
            rem[p] = (int) acc;
            acc += utils[p];
        }
        if (acc > Integer.MAX_VALUE) {
            throw new IllegalStateException("sequence " + sid + ": utility sum exceeds int range");
        }
        su = acc;
    }

    /**
     * Definition 5 (reachable utility): reach[r][p] is reach_k(t, s) for an occurrence of t that ends at position p of the
     * itemset X_k, with r = L - |t| items that can still be added.
     *
     * <p>Fills reach[1..budget]. One more itemset lies at most gap itemsets further, so r more items
     * reach the rest of the itemset of p and the next r * gap itemsets (gap 0: the whole suffix).
     * With all set, every utility in that window counts, not only the r largest.
     */
    void computeReach(int budget, int gap, boolean all) {
        int n = items.length;
        int m = itemsetCount();
        reach = new int[budget + 1][];
        if (budget < 1) {
            return; // length cap 1: nothing is ever extended
        }
        if (all) {
            for (int r = 1; r <= budget; r++) {
                reach[r] = new int[n];
                for (int p = 0; p < n; p++) {
                    int last = gap > 0 ? (int) Math.min((long) itemsetOf[p] + (long) r * gap, m - 1) : m - 1;
                    reach[r][p] = rem[p] - rem[itemsetStart[last + 1] - 1];
                }
            }
            return;
        }
        int[] top = gap > 0 ? topOfItemsets(budget) : null;
        int[] list = new int[budget];
        for (int r = 1; r <= budget; r++) {
            int[] out = new int[n];
            int size = 0;
            for (int k = m - 1; k >= 0; k--) {
                if (itemsetStart[k] == itemsetStart[k + 1]) {
                    continue;
                }
                if (gap > 0) {
                    size = 0;
                    int last = (int) Math.min((long) k + (long) r * gap, m - 1);
                    for (int h = k + 1; h <= last; h++) {
                        size = insertTop(list, size, r, top, h * budget, Math.min(r, itemsetStart[h + 1] - itemsetStart[h]));
                    }
                }
                int sum = 0;
                for (int i = 0; i < size; i++) {
                    sum += list[i];
                }
                for (int p = itemsetStart[k + 1] - 1; p >= itemsetStart[k]; p--) {
                    out[p] = sum;
                    int u = utils[p];
                    if (size < r) {
                        size = insert(list, size, r, u);
                        sum += u;
                    } else if (u > list[r - 1]) {
                        sum += u - list[r - 1];
                        insert(list, size, r, u);
                    }
                }
            }
            reach[r] = out;
        }
    }

    /**
     * For every position p: utils[p] plus the length - 1 largest other utilities that can stand in
     * one pattern with p, i.e. at most (length - 1) * gap itemsets away (gap 0: anywhere). Bounds
     * the utility of every pattern of at most length items that uses p. With all set, every utility
     * in that window counts.
     */
    int[] patternBoundAt(int length, int gap, boolean all) {
        int n = items.length;
        int m = itemsetCount();
        int[] out = new int[n];
        if (all) {
            for (int p = 0; p < n; p++) {
                long span = gap > 0 ? (long) (length - 1) * gap : m;
                int from = itemsetStart[(int) Math.max(0, itemsetOf[p] - span)];
                int to = itemsetStart[(int) Math.min(m - 1, itemsetOf[p] + span) + 1];
                out[p] = (int) ((from == 0 ? su : rem[from - 1]) - rem[to - 1]);
            }
            return out;
        }
        int[] top = topOfItemsets(length);
        int[] list = new int[length];
        int size = 0;
        boolean fresh = true;
        for (int k = 0; k < m; k++) {
            if (itemsetStart[k] == itemsetStart[k + 1]) {
                continue;
            }
            if (gap > 0 || fresh) {
                long span = gap > 0 ? (long) (length - 1) * gap : m;
                int from = (int) Math.max(0, k - span);
                int to = (int) Math.min(m - 1, k + span);
                size = 0;
                for (int h = from; h <= to; h++) {
                    size = insertTop(list, size, length, top, h * length, Math.min(length, itemsetStart[h + 1] - itemsetStart[h]));
                }
                fresh = false;
            }
            int sum = 0;
            for (int i = 0; i < size; i++) {
                sum += list[i];
            }
            for (int p = itemsetStart[k]; p < itemsetStart[k + 1]; p++) {
                // the length largest of the window hold p, or p takes the place of the smallest
                out[p] = size < length || utils[p] >= list[length - 1] ? sum : sum - list[length - 1] + utils[p];
            }
        }
        return out;
    }

    /** The width largest utilities of every itemset, descending, itemset k at [k * width, ...). */
    private int[] topOfItemsets(int width) {
        int m = itemsetCount();
        int[] top = new int[m * width];
        int[] list = new int[width];
        for (int k = 0; k < m; k++) {
            int size = 0;
            for (int p = itemsetStart[k]; p < itemsetStart[k + 1]; p++) {
                size = insert(list, size, width, utils[p]);
            }
            System.arraycopy(list, 0, top, k * width, size);
        }
        return top;
    }

    /** Merges count descending values of src into the descending list of at most width values. */
    private static int insertTop(int[] list, int size, int width, int[] src, int at, int count) {
        for (int i = 0; i < count; i++) {
            int u = src[at + i];
            if (size == width && u <= list[width - 1]) {
                break;
            }
            size = insert(list, size, width, u);
        }
        return size;
    }

    /** Inserts u into a descending list that keeps the width largest values; returns the new size. */
    private static int insert(int[] list, int size, int width, int u) {
        if (size == width) {
            if (u <= list[width - 1]) {
                return size;
            }
            size--;
        }
        int i = size;
        while (i > 0 && list[i - 1] < u) {
            list[i] = list[i - 1];
            i--;
        }
        list[i] = u;
        return size + 1;
    }

    /** True if at least one position holds an item with keep[item] == false. */
    boolean containsUnkept(boolean[] keep) {
        for (int it : items) {
            if (it >= keep.length || !keep[it]) {
                return true;
            }
        }
        return false;
    }

    /**
     * Remove every item whose keep[item] is false. Itemsets that become empty stay as empty
     * ranges, so itemset indices keep their original meaning and the gap constraint is
     * measured on the sequence as loaded, not on the pruned one.
     */
    void removeItems(boolean[] keep) {
        int n = items.length;
        int[] ni = new int[n];
        int[] nu = new int[n];
        int[] ns = new int[itemsetStart.length];
        int w = 0;
        for (int k = 0; k + 1 < itemsetStart.length; k++) {
            ns[k] = w;
            for (int p = itemsetStart[k]; p < itemsetStart[k + 1]; p++) {
                int it = items[p];
                if (it < keep.length && keep[it]) {
                    ni[w] = it;
                    nu[w] = utils[p];
                    w++;
                }
            }
        }
        ns[itemsetStart.length - 1] = w;
        items = Arrays.copyOf(ni, w);
        utils = Arrays.copyOf(nu, w);
        itemsetStart = ns;
        finish();
    }

    /** SPMF style text: "1[5] 3[2] -1 2[4] -1 -2 SUtility:11". */
    @Override
    public String toString() {
        StringBuilder sb = new StringBuilder();
        for (int k = 0; k < itemsetCount(); k++) {
            for (int p = itemsetStart[k]; p < itemsetStart[k + 1]; p++) {
                sb.append(items[p]).append('[').append(utils[p]).append("] ");
            }
            sb.append("-1 ");
        }
        sb.append("-2 SUtility:").append(su);
        return sb.toString();
    }
}
