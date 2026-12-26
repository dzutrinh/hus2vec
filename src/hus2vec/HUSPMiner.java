package hus2vec;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/**
 * High-utility sequential pattern miner: projected-database pattern growth (USpan /
 * HUS-Span family), pruned by reachable-utility bounds. Every emitted pattern carries
 * its occurrence list, so the embedding phase needs no second pattern matcher.
 * The definitions and theorems named in the comments are those of Section 4 of the paper.
 */
public final class HUSPMiner {
    /**
     * Upper bounds of the search. All are exact: the patterns are the same, the candidates are not.
     * With a length cap L a pattern of l items takes at most r = L - l more, and with a gap g these lie
     * at most r * g itemsets further. REACHABLE, the bounds of Definition 6, counts the r largest utilities in that window, LENGTH
     * the r largest of the whole rest, WINDOW everything in the window. Without a cap all three are MRSU.
     */
    public enum Bounds {
        /** SWU, PEU, RSU. */
        CLASSIC,
        /** SWU, PEU and, instead of RSU, what precedes and follows the added item (Zhang et al., 2025). */
        MRSU, LENGTH, WINDOW, REACHABLE
    }

    private final SequenceDatabase db;
    private final long minutil;
    private final int minLength;
    /** 0 means unlimited. */
    private final int maxLength;
    /**
     * Gap constraint: consecutive itemsets of a pattern must be matched to itemsets whose
     * indices differ by at most gap (1 = adjacent). 0 means unconstrained. On symbol sequences
     * written as one item per itemset this is the positional gap of Sqn2Vec.
     */
    private final int gap;
    private final boolean keepOccurrences;
    /**
     * Frequent mode: when minsup > 0 the threshold is a support count and utilities play no
     * role in pruning or selection (patterns are frequent sequential patterns, as mined by
     * Sqn2Vec's sp_miner). Utilities are still summed and reported.
     */
    private final long minsup;
    /** The value compared against RSU sums and PEU / support: minutil, or minsup in frequent mode. */
    private final long threshold;
    /**
     * Support floor in utility mode: a pattern must also occur in at least this many sequences
     * (0 = no floor). Support only shrinks under extension, so the floor prunes exactly. It
     * keeps patterns that live inside one very large sequence out of the result, and those
     * are what makes skewed real data (one customer holding several percent of all utility)
     * unminable: every combination inside that sequence passes the utility bounds.
     */
    private final long supportFloor;
    /**
     * Mining stops as soon as more patterns than this were found (0 = never). A search for the
     * threshold that gives at most this many patterns needs no more of a run that has too many.
     */
    private int maxPatterns;
    private Bounds bounds = Bounds.REACHABLE;

    private final List<Pattern> patterns = new ArrayList<>();
    private long candidateCount;
    private int itemsRemoved;
    private int maxDepthReached;

    // Pattern under construction, SPMF token form (-1 separates itemsets).
    private int[] pat = new int[64];
    private int patLen;
    private int patItems;

    // Per-item scratch, all indexed by item id.
    private long[] rsuI;
    private long[] rsuS;
    /** Number of sequences in which each candidate extension occurs (used by the support floor). */
    private int[] cntI;
    private int[] cntS;
    /** All bounds but CLASSIC: the best value of each candidate in the current sequence. */
    private int[] curI;
    private int[] curS;
    private int[] stampI;
    private int[] stampS;
    private int[] idxI;
    private int[] idxS;
    private int[] touchedI;
    private int[] touchedS;
    private int nTouchedI;
    private int nTouchedS;
    private int stamp;

    public HUSPMiner(SequenceDatabase db, long minutil, int minLength, int maxLength, int gap,
                     boolean keepOccurrences) {
        this(db, minutil, 0, minLength, maxLength, gap, keepOccurrences);
    }

    /**
     * @param minutil utility threshold (used when minsup == 0)
     * @param minsup  support threshold; > 0 switches to frequent mode
     */
    public HUSPMiner(SequenceDatabase db, long minutil, long minsup, int minLength, int maxLength, int gap,
                     boolean keepOccurrences) {
        this(db, minutil, minsup, 0, minLength, maxLength, gap, keepOccurrences);
    }

    /**
     * @param supportFloor in utility mode, also require sup(t) >= supportFloor (0 = off); ignored
     *                     in frequent mode, where minsup already is the support threshold
     */
    public HUSPMiner(SequenceDatabase db, long minutil, long minsup, long supportFloor, int minLength,
                     int maxLength, int gap, boolean keepOccurrences) {
        if (minsup <= 0 && minutil < 1) {
            throw new IllegalArgumentException("minutil must be >= 1");
        }
        this.db = db;
        this.minutil = minutil;
        this.minsup = Math.max(0, minsup);
        this.threshold = this.minsup > 0 ? this.minsup : minutil;
        this.supportFloor = this.minsup > 0 ? 0 : Math.max(0, supportFloor);
        this.minLength = Math.max(1, minLength);
        this.maxLength = Math.max(0, maxLength);
        this.gap = Math.max(0, gap);
        this.keepOccurrences = keepOccurrences;
    }

    public HUSPMiner(SequenceDatabase db, long minutil, int minLength, int maxLength, boolean keepOccurrences) {
        this(db, minutil, minLength, maxLength, 0, keepOccurrences);
    }

    public void stopAfter(int maxPatterns) {
        this.maxPatterns = Math.max(0, maxPatterns);
    }

    public void useBounds(Bounds b) {
        bounds = b;
    }

    /** The bounds that mine() used; not meaningful in frequent mode. */
    public Bounds bounds() {
        return bounds;
    }

    /** True once more than maxPatterns patterns were found; the list of patterns is then incomplete. */
    public boolean stopped() {
        return maxPatterns > 0 && patterns.size() > maxPatterns;
    }

    public boolean frequentMode() {
        return minsup > 0;
    }

    public List<Pattern> patterns() {
        return patterns;
    }

    public long candidateCount() {
        return candidateCount;
    }

    public int itemsRemoved() {
        return itemsRemoved;
    }

    public int maxDepthReached() {
        return maxDepthReached;
    }

    /** Runs the miner. The database is modified in place (item pruning). */
    @SuppressWarnings("unchecked")
    public List<Pattern> mine() {
        // SWU pruning (utility mode) or support pruning (frequent mode); both are exact.
        if (frequentMode()) {
            bounds = Bounds.CLASSIC; // the scans count sequences instead of utilities
        } else if (maxLength == 0 && bounds != Bounds.CLASSIC) {
            bounds = Bounds.MRSU;
        }
        itemsRemoved = frequentMode() ? db.pruneItems(minsup, db.computeSupport())
                : db.pruneItems(minutil, db.computeSWU());
        if (supportFloor > 1) {
            // an item below the floor cannot be part of any pattern at or above it
            itemsRemoved += db.pruneItems(supportFloor, db.computeSupport());
        }

        if (bounds.compareTo(Bounds.MRSU) > 0) {
            int g = bounds == Bounds.LENGTH ? 0 : gap;
            boolean all = bounds == Bounds.WINDOW;
            itemsRemoved += db.pruneByReachableUtility(minutil, maxLength, g, all);
            // Definition 5 (reachable utility): computed once per sequence for r = 1 .. L - 1, the search only looks it up
            for (Sequence s : db.sequences) {
                s.computeReach(maxLength - 1, g, all);
            }
        }

        int m = db.maxItem + 1;
        curI = new int[m];
        curS = new int[m];
        rsuI = new long[m];
        rsuS = new long[m];
        cntI = new int[m];
        cntS = new int[m];
        stampI = new int[m];
        stampS = new int[m];
        idxI = new int[m];
        idxS = new int[m];
        Arrays.fill(idxI, -1);
        Arrays.fill(idxS, -1);
        touchedI = new int[m];
        touchedS = new int[m];

        // Length-1 projections: one pass over the database.
        List<Projection>[] root = new List[m];
        for (Sequence s : db.sequences) {
            int[] items = s.items;
            int[] utils = s.utils;
            for (int p = 0; p < items.length; p++) {
                int it = items[p];
                List<Projection> list = root[it];
                if (list == null) {
                    list = new ArrayList<>();
                    root[it] = list;
                }
                append(list, s, p, utils[p]);
            }
        }
        for (int i = 0; i < m && !stopped(); i++) {
            if (root[i] != null) {
                patLen = 0;
                patItems = 0;
                push(i);
                grow(root[i]);
                pop(1);
                root[i] = null;
            }
        }
        return patterns;
    }

    @SuppressWarnings("unchecked")
    private void grow(List<Projection> projs) {
        if (stopped()) {
            return;
        }
        candidateCount++;
        if (patItems > maxDepthReached) {
            maxDepthReached = patItems;
        }

        // Definition 6 (upper bounds): peu becomes PEU_L(t), the sum over the sequences of the largest u_k(t, s) + reach_k(t, s)
        // among the end positions with reach_k(t, s) > 0; u becomes u(t)
        long u = 0;
        long peu = 0;
        int budget = maxLength - patItems;
        for (Projection pr : projs) {
            // Definition 5 (reachable utility): rem[p] is reach_k(t, s) with r = L - |t| = budget
            int[] rem = pr.seq.reach != null && budget > 0 ? pr.seq.reach[budget] : pr.seq.rem;
            int best = Integer.MIN_VALUE;
            long bestPeu = 0;
            for (int j = 0; j < pr.count; j++) {
                int uj = pr.util[j];
                if (uj > best) {
                    best = uj;
                }
                int r = rem[pr.pos[j]];
                if (r > 0) {
                    long v = (long) uj + r;
                    if (v > bestPeu) {
                        bestPeu = v;
                    }
                }
            }
            pr.best = best;
            pr.peu = bestPeu;
            u += best;
            peu += bestPeu;
        }
        if (frequentMode()) {
            // support is anti-monotone: the pattern is output and extended iff sup >= minsup;
            // per-sequence contributions to RSU become 1 (see scan 1)
            if (projs.size() < minsup) {
                return;
            }
            if (patItems >= minLength) {
                emit(projs, u);
            }
        } else {
            if (projs.size() < supportFloor) {
                return; // below the support floor, and so is every extension
            }
            if (u >= minutil && patItems >= minLength) {
                emit(projs, u);
            }
            // Theorem 1: u(t') <= PEU_L(t) for every pattern t' that results from extending t, so none of them is a HUSP
            if (peu < minutil) {
                return;
            }
        }
        if (maxLength > 0 && patItems >= maxLength) {
            return;
        }

        // Scan 1: candidate extension items and their RSU.
        nTouchedI = 0;
        nTouchedS = 0;
        for (Projection pr : projs) {
            if (pr.peu == 0) {
                continue; // no instance can be extended
            }
            stamp++;
            if (bounds != Bounds.CLASSIC) {
                scanByPosition(pr, budget - 1);
                continue;
            }
            Sequence s = pr.seq;
            int[] items = s.items;
            int[] itemsetOf = s.itemsetOf;
            int[] start = s.itemsetStart;
            long ps = frequentMode() ? 1 : pr.peu;
            // I-extensions: rest of the itemset of each instance
            for (int j = 0; j < pr.count; j++) {
                int p = pr.pos[j];
                int end = start[itemsetOf[p] + 1];
                for (int q = p + 1; q < end; q++) {
                    int it = items[q];
                    if (stampI[it] != stamp) {
                        stampI[it] = stamp;
                        if (rsuI[it] == 0) {
                            touchedI[nTouchedI++] = it; // ps > 0, so rsuI == 0 means untouched
                        }
                        rsuI[it] += ps;
                        cntI[it]++;
                    }
                }
            }
            // S-extensions: every item after the itemset of the earliest instance (no gap), or
            // every item in the gap window after each instance (windows are visited once each,
            // because instances, and therefore window ends, are in ascending order).
            if (gap <= 0) {
                int kmin = itemsetOf[pr.pos[0]];
                for (int q = start[kmin + 1]; q < items.length; q++) {
                    int it = items[q];
                    if (stampS[it] != stamp) {
                        stampS[it] = stamp;
                        if (rsuS[it] == 0) {
                            touchedS[nTouchedS++] = it;
                        }
                        rsuS[it] += ps;
                        cntS[it]++;
                    }
                }
            } else {
                int m = s.itemsetCount();
                int lastEnd = 0;
                for (int j = 0; j < pr.count; j++) {
                    int k = itemsetOf[pr.pos[j]];
                    int from = Math.max(start[k + 1], lastEnd);
                    int to = start[Math.min(k + gap, m - 1) + 1];
                    for (int q = from; q < to; q++) {
                        int it = items[q];
                        if (stampS[it] != stamp) {
                            stampS[it] = stamp;
                            if (rsuS[it] == 0) {
                                touchedS[nTouchedS++] = it;
                            }
                            rsuS[it] += ps;
                            cntS[it]++;
                        }
                    }
                    if (to > lastEnd) {
                        lastEnd = to;
                    }
                }
            }
        }
        int[] keptI = select(touchedI, nTouchedI, rsuI, cntI);
        int[] keptS = select(touchedS, nTouchedS, rsuS, cntS);
        if (keptI.length == 0 && keptS.length == 0) {
            return;
        }

        // Scan 2: build the projections of every kept child in one pass per sequence.
        List<Projection>[] childI = new List[keptI.length];
        List<Projection>[] childS = new List[keptS.length];
        for (int c = 0; c < keptI.length; c++) {
            childI[c] = new ArrayList<>();
            idxI[keptI[c]] = c;
        }
        for (int c = 0; c < keptS.length; c++) {
            childS[c] = new ArrayList<>();
            idxS[keptS[c]] = c;
        }
        for (Projection pr : projs) {
            if (pr.peu == 0) {
                continue;
            }
            Sequence s = pr.seq;
            int[] items = s.items;
            int[] utils = s.utils;
            int[] itemsetOf = s.itemsetOf;
            int[] start = s.itemsetStart;
            if (keptI.length > 0) {
                // At most one instance ends in any itemset (items are unique within an itemset),
                // so the new end positions are distinct and ascending.
                for (int j = 0; j < pr.count; j++) {
                    int p = pr.pos[j];
                    int uj = pr.util[j];
                    int end = start[itemsetOf[p] + 1];
                    for (int q = p + 1; q < end; q++) {
                        int c = idxI[items[q]];
                        if (c >= 0) {
                            append(childI[c], s, q, uj + utils[q]);
                        }
                    }
                }
            }
            if (keptS.length > 0) {
                // bestPrefix = max utility over instances whose itemset lies strictly before the
                // current one and, with a gap constraint, at most `gap` itemsets before it.
                // Instances are in ascending itemset order, so the admissible ones form a window
                // [lo, hi) that only moves forward.
                int lo = 0;
                int hi = 0;
                int winLo = -1;
                int winHi = -1;
                int bestPrefix = Integer.MIN_VALUE;
                int q = start[itemsetOf[pr.pos[0]] + 1];
                while (q < items.length) {
                    int kq = itemsetOf[q];
                    while (hi < pr.count && itemsetOf[pr.pos[hi]] < kq) {
                        hi++;
                    }
                    if (gap > 0) {
                        while (lo < hi && itemsetOf[pr.pos[lo]] < kq - gap) {
                            lo++;
                        }
                    }
                    if (lo == hi) {
                        // no instance within reach of itemset kq: jump to the first itemset the
                        // next instance can extend into, or stop if there is none
                        if (hi >= pr.count) {
                            break;
                        }
                        q = start[itemsetOf[pr.pos[hi]] + 1];
                        continue;
                    }
                    if (lo != winLo || hi != winHi) {
                        // same left end: only the new instances can raise the maximum, so the
                        // scan stays linear without a gap (lo never moves); otherwise rescan the
                        // window, which holds at most `gap` instances
                        int j = winHi;
                        if (lo != winLo) {
                            bestPrefix = Integer.MIN_VALUE;
                            j = lo;
                        }
                        for (; j < hi; j++) {
                            if (pr.util[j] > bestPrefix) {
                                bestPrefix = pr.util[j];
                            }
                        }
                        winLo = lo;
                        winHi = hi;
                    }
                    int c = idxS[items[q]];
                    if (c >= 0) {
                        append(childS[c], s, q, bestPrefix + utils[q]);
                    }
                    q++;
                }
            }
        }
        for (int c = 0; c < keptI.length; c++) {
            idxI[keptI[c]] = -1;
        }
        for (int c = 0; c < keptS.length; c++) {
            idxS[keptS[c]] = -1;
        }

        // Depth-first recursion; child projections are released as soon as the child returns.
        for (int c = 0; c < keptI.length; c++) {
            push(keptI[c]);
            grow(childI[c]);
            pop(1);
            childI[c] = null;
        }
        for (int c = 0; c < keptS.length; c++) {
            push(-1);
            push(keptS[c]);
            grow(childS[c]);
            pop(2);
            childS[c] = null;
        }
    }

    /**
     * Definition 6 (upper bounds): adds the part of one sequence s to RSU_L(t') of every extension t' of t by one item, the
     * largest u_k(t', s) + reach_k(t', s) over the itemsets X_k in which t' ends.
     *
     * <p>Scan 1 for all bounds but CLASSIC: a candidate gets, per sequence, the best over its possible end
     * positions q of (best instance that q extends) + u(q) + (what budget more items can add after q).
     * This bounds the candidate and every extension of it within the length cap.
     */
    private void scanByPosition(Projection pr, int budget) {
        Sequence s = pr.seq;
        int[] items = s.items;
        int[] utils = s.utils;
        int[] itemsetOf = s.itemsetOf;
        int[] start = s.itemsetStart;
        // Definition 5 (reachable utility): rest[q] is reach_k(t', s) with r = L - |t'| = budget
        int[] rest = s.reach == null ? s.rem : budget > 0 ? s.reach[budget] : null;
        for (int j = 0; j < pr.count; j++) {
            int p = pr.pos[j];
            int uj = pr.util[j];
            int end = start[itemsetOf[p] + 1];
            for (int q = p + 1; q < end; q++) {
                int it = items[q];
                int v = uj + utils[q] + (rest == null ? 0 : rest[q]);
                if (stampI[it] != stamp) {
                    stampI[it] = stamp;
                    if (rsuI[it] == 0) {
                        touchedI[nTouchedI++] = it;
                    }
                    rsuI[it] += v;
                    curI[it] = v;
                    cntI[it]++;
                } else if (v > curI[it]) {
                    rsuI[it] += v - curI[it];
                    curI[it] = v;
                }
            }
        }
        // the same moving window of instances as in scan 2
        int lo = 0;
        int hi = 0;
        int winLo = -1;
        int winHi = -1;
        int bestPrefix = Integer.MIN_VALUE;
        int q = start[itemsetOf[pr.pos[0]] + 1];
        while (q < items.length) {
            int kq = itemsetOf[q];
            while (hi < pr.count && itemsetOf[pr.pos[hi]] < kq) {
                hi++;
            }
            if (gap > 0) {
                while (lo < hi && itemsetOf[pr.pos[lo]] < kq - gap) {
                    lo++;
                }
            }
            if (lo == hi) {
                if (hi >= pr.count) {
                    break;
                }
                q = start[itemsetOf[pr.pos[hi]] + 1];
                continue;
            }
            if (lo != winLo || hi != winHi) {
                int j = winHi;
                if (lo != winLo) {
                    bestPrefix = Integer.MIN_VALUE;
                    j = lo;
                }
                for (; j < hi; j++) {
                    if (pr.util[j] > bestPrefix) {
                        bestPrefix = pr.util[j];
                    }
                }
                winLo = lo;
                winHi = hi;
            }
            for (int end = start[kq + 1]; q < end; q++) {
                int it = items[q];
                int v = bestPrefix + utils[q] + (rest == null ? 0 : rest[q]);
                if (stampS[it] != stamp) {
                    stampS[it] = stamp;
                    if (rsuS[it] == 0) {
                        touchedS[nTouchedS++] = it;
                    }
                    rsuS[it] += v;
                    curS[it] = v;
                    cntS[it]++;
                } else if (v > curS[it]) {
                    rsuS[it] += v - curS[it];
                    curS[it] = v;
                }
            }
        }
    }

    /**
     * Items among touched[0..n) whose RSU (or support count) reaches the threshold and whose
     * sequence count reaches the support floor, ascending; resets them.
     */
    private int[] select(int[] touched, int n, long[] rsu, int[] cnt) {
        int[] kept = new int[n];
        int k = 0;
        for (int i = 0; i < n; i++) {
            int it = touched[i];
            // Theorem 1: RSU_L(t') is at least the utility of the candidate t' and of every pattern that extends it, so t' is
            // only grown if RSU_L(t') >= minutil
            if (rsu[it] >= threshold && cnt[it] >= supportFloor) {
                kept[k++] = it;
            }
            rsu[it] = 0;
            cnt[it] = 0;
        }
        kept = Arrays.copyOf(kept, k);
        Arrays.sort(kept);
        return kept;
    }

    /** Appends (p, u) to the projection of sequence s in list, creating the projection if needed. */
    private static void append(List<Projection> list, Sequence s, int p, int u) {
        Projection last = list.isEmpty() ? null : list.get(list.size() - 1);
        if (last == null || last.seq != s) {
            last = new Projection(s, 2);
            list.add(last);
        }
        last.add(p, u);
    }

    private void emit(List<Projection> projs, long utility) {
        int[] tokens = Arrays.copyOf(pat, patLen);
        int[] sids = null;
        int[] utils = null;
        if (keepOccurrences) {
            sids = new int[projs.size()];
            utils = new int[projs.size()];
            for (int i = 0; i < sids.length; i++) {
                Projection pr = projs.get(i);
                sids[i] = pr.seq.sid;
                utils[i] = pr.best;
            }
        }
        patterns.add(new Pattern(tokens, patItems, utility, projs.size(), sids, utils));
    }

    private void push(int tok) {
        if (patLen == pat.length) {
            pat = Arrays.copyOf(pat, patLen * 2);
        }
        pat[patLen++] = tok;
        if (tok != -1) {
            patItems++;
        }
    }

    private void pop(int n) {
        for (int i = 0; i < n; i++) {
            if (pat[--patLen] != -1) {
                patItems--;
            }
        }
    }
}
