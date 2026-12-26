package hus2vec;

import java.io.BufferedWriter;
import java.io.FileWriter;
import java.io.IOException;
import java.util.Arrays;
import java.util.List;
import java.util.Locale;

/**
 * Turns mined HUSPs into one sparse vector per sequence. Feature ids are 1-based and
 * assigned in descending pattern utility, so --top-k keeps a prefix of the feature list.
 *
 * Three options: the GTFIDF weight (a tf-idf with one value per pattern), item tokens
 * (every item of the sequence is a feature too, numbered after the patterns) and the
 * utility filter (a pattern is kept for a sequence only when it earns at least a
 * fraction of its average utility there).
 * The filter is applied before anything else: weights use the support and utility
 * of the occurrences that survive it. The features file keeps the mined values.
 */
public final class HUSEmbedder {
    public enum Weight { BINARY, UTILITY, SHARE, TFIDF, GTFIDF }

    public enum Format { SPARSE, BAG, DENSE }

    /** Items of every sequence as loaded, before the miner prunes any: the item tokens. */
    public static final class ItemRows {
        /** items[sid] = distinct items of the sequence, ascending; utils[sid][k] = their total utility in it. */
        final int[][] items;
        final int[][] utils;
        final int maxItem;

        ItemRows(SequenceDatabase db) {
            int n = db.size();
            items = new int[n][];
            utils = new int[n][];
            maxItem = db.maxItem;
            for (int sid = 0; sid < n; sid++) {
                Sequence s = db.sequences.get(sid);
                java.util.TreeMap<Integer, Integer> acc = new java.util.TreeMap<>();
                for (int q = 0; q < s.items.length; q++) {
                    acc.merge(s.items[q], s.utils[q], Integer::sum);
                }
                items[sid] = new int[acc.size()];
                utils[sid] = new int[acc.size()];
                int k = 0;
                for (java.util.Map.Entry<Integer, Integer> e : acc.entrySet()) {
                    items[sid][k] = e.getKey();
                    utils[sid][k++] = e.getValue();
                }
            }
        }
    }

    /** Call before mining: the miner removes unpromising items from the database. */
    public static ItemRows itemRows(SequenceDatabase db) {
        return new ItemRows(db);
    }

    private final SequenceDatabase db;
    private final Pattern[] features;
    /** Item of each item feature; item feature k has id features.length + k + 1. */
    private final int[] itemOfFeature;
    /** Utility and support of every feature (patterns, then items) over the occurrences kept by the utility filter. */
    private final long[] featUtility;
    private final int[] featSupport;
    private final long maxFeatUtility;
    private final long occurrences;
    private final long filtered;
    /** rowFids[sid] = ascending feature ids present in sequence sid. */
    private final int[][] rowFids;
    /** rowUtils[sid][k] = u(feature rowFids[sid][k], sid). */
    private final int[][] rowUtils;
    private final int emptyRows;
    private final long nonZeros;

    public HUSEmbedder(SequenceDatabase db, List<Pattern> patterns, int topK) {
        this(db, patterns, topK, 0.0, null);
    }

    /**
     * @param utilityFilter keep pattern p in sequence s only if u(p, s) >= utilityFilter * u(p) / sup(p);
     *                      0 keeps every occurrence, 1 those with at least the average utility
     * @param itemRows      item tokens to append as features, or null
     */
    public HUSEmbedder(SequenceDatabase db, List<Pattern> patterns, int topK, double utilityFilter,
                       ItemRows itemRows) {
        this.db = db;
        Pattern[] arr = patterns.toArray(new Pattern[0]);
        Arrays.sort(arr, (a, b) -> {
            int c = Long.compare(b.utility, a.utility);
            if (c != 0) {
                return c;
            }
            c = Integer.compare(a.length, b.length);
            if (c != 0) {
                return c;
            }
            return Arrays.compare(a.tokens, b.tokens);
        });
        if (topK > 0 && topK < arr.length) {
            arr = Arrays.copyOf(arr, topK);
        }
        features = arr;

        int n = db.size();
        int nPat = features.length;
        // item features: one per distinct item, ascending item id, after the patterns
        int[] featOfItem = null;
        int nItems = 0;
        if (itemRows != null) {
            featOfItem = new int[itemRows.maxItem + 1];
            boolean[] seen = new boolean[itemRows.maxItem + 1];
            for (int[] row : itemRows.items) {
                for (int it : row) {
                    seen[it] = true;
                }
            }
            for (int it = 0; it <= itemRows.maxItem; it++) {
                if (seen[it]) {
                    featOfItem[it] = nPat + (++nItems);
                }
            }
        }
        itemOfFeature = new int[nItems];
        featUtility = new long[nPat + nItems];
        featSupport = new int[nPat + nItems];

        int[] cnt = new int[n];
        long occ = 0;
        long dropped = 0;
        boolean[][] keep = new boolean[nPat][];
        for (int f = 0; f < nPat; f++) {
            Pattern p = features[f];
            if (p.sids == null) {
                throw new IllegalArgumentException("patterns were mined without occurrence lists");
            }
            keep[f] = new boolean[p.sids.length];
            for (int k = 0; k < p.sids.length; k++) {
                // u(p, s) >= filter * u(p) / sup(p), without the division
                keep[f][k] = utilityFilter <= 0 || (double) p.utils[k] * p.support >= utilityFilter * p.utility;
                occ++;
                if (keep[f][k]) {
                    cnt[p.sids[k]]++;
                    // the filter comes first: weights see only the occurrences that survive it
                    featUtility[f] += p.utils[k];
                    featSupport[f]++;
                } else {
                    dropped++;
                }
            }
        }
        occurrences = occ;
        filtered = dropped;
        rowFids = new int[n][];
        rowUtils = new int[n][];
        int[] fill = new int[n];
        int empty = 0;
        long nz = 0;
        for (int i = 0; i < n; i++) {
            int size = cnt[i] + (itemRows == null ? 0 : itemRows.items[i].length);
            rowFids[i] = new int[size];
            rowUtils[i] = new int[size];
            if (size == 0) {
                empty++;
            }
            nz += size;
        }
        for (int f = 0; f < nPat; f++) {
            Pattern p = features[f];
            for (int k = 0; k < p.sids.length; k++) {
                if (!keep[f][k]) {
                    continue;
                }
                int sid = p.sids[k];
                rowFids[sid][fill[sid]] = f + 1;
                rowUtils[sid][fill[sid]] = p.utils[k];
                fill[sid]++;
            }
        }
        if (itemRows != null) {
            for (int sid = 0; sid < n; sid++) {
                for (int k = 0; k < itemRows.items[sid].length; k++) {
                    int fid = featOfItem[itemRows.items[sid][k]];
                    rowFids[sid][fill[sid]] = fid;
                    rowUtils[sid][fill[sid]] = itemRows.utils[sid][k];
                    fill[sid]++;
                    itemOfFeature[fid - nPat - 1] = itemRows.items[sid][k];
                    featUtility[fid - 1] += itemRows.utils[sid][k];
                    featSupport[fid - 1]++;
                }
            }
        }
        long max = 1;
        for (long u : featUtility) {
            max = Math.max(max, u);
        }
        maxFeatUtility = max;
        emptyRows = empty;
        nonZeros = nz;
    }

    /** Number of features: patterns plus item tokens. */
    public int dimension() {
        return featUtility.length;
    }

    public int itemFeatures() {
        return itemOfFeature.length;
    }

    /** Pattern occurrences before the utility filter, and how many it removed. */
    public long occurrences() {
        return occurrences;
    }

    public long filteredOccurrences() {
        return filtered;
    }

    public int emptyRows() {
        return emptyRows;
    }

    public long nonZeros() {
        return nonZeros;
    }

    /** Value of coordinate k of the row of sequence sid under weighting w. */
    private double value(int sid, int k, Weight w) {
        int u = rowUtils[sid][k];
        switch (w) {
            case BINARY:
                return 1.0;
            case UTILITY:
                return u;
            case SHARE:
                return share(sid, u);
            case GTFIDF: {
                // tf = u(p) / max utility, idf = log10(1 + N / sup(p)); the same in every sequence
                int f = rowFids[sid][k] - 1;
                return featUtility[f] / (double) maxFeatUtility * Math.log10(1.0 + db.size() / (double) featSupport[f]);
            }
            case TFIDF:
            default:
                return share(sid, u) * Math.log(1.0 + db.size() / (double) featSupport[rowFids[sid][k] - 1]);
        }
    }

    private double share(int sid, int u) {
        long su = db.sequences.get(sid).originalSu;
        return su == 0 ? 0.0 : u / (double) su;
    }

    public void write(String path, Weight w, Format fmt, boolean dropEmpty) throws IOException {
        try (BufferedWriter out = new BufferedWriter(new FileWriter(path, false), 1 << 16)) {
            StringBuilder sb = new StringBuilder(256);
            if (fmt == Format.DENSE) {
                sb.append("label");
                for (int f = 1; f <= dimension(); f++) {
                    sb.append(",f").append(f);
                }
                sb.append('\n');
                out.write(sb.toString());
            }
            for (int sid = 0; sid < db.size(); sid++) {
                int[] fids = rowFids[sid];
                if (dropEmpty && fids.length == 0) {
                    continue;
                }
                sb.setLength(0);
                sb.append(db.labels == null ? "NA" : db.labels[sid]);
                if (fmt == Format.DENSE) {
                    int k = 0;
                    for (int f = 1; f <= dimension(); f++) {
                        sb.append(',');
                        if (k < fids.length && fids[k] == f) {
                            sb.append(fmt(value(sid, k, w)));
                            k++;
                        } else {
                            sb.append('0');
                        }
                    }
                } else {
                    sb.append('\t');
                    for (int k = 0; k < fids.length; k++) {
                        if (k > 0) {
                            sb.append(' ');
                        }
                        sb.append(fids[k]);
                        if (fmt == Format.SPARSE) {
                            sb.append(':').append(fmt(value(sid, k, w)));
                        }
                    }
                }
                sb.append('\n');
                out.write(sb.toString());
            }
        }
    }

    /** fid, pattern, utility, support, length, itemsets, kind (pattern | item). */
    public void writeFeatures(String path) throws IOException {
        try (BufferedWriter out = new BufferedWriter(new FileWriter(path, false), 1 << 16)) {
            out.write("fid\tpattern\tutility\tsupport\tlength\titemsets\tkind\n");
            for (int f = 0; f < features.length; f++) {
                Pattern p = features[f];
                out.write((f + 1) + "\t" + p + "\t" + p.utility + "\t" + p.support + "\t" + p.length + "\t"
                        + p.itemsetCount() + "\tpattern\n");
            }
            for (int k = 0; k < itemOfFeature.length; k++) {
                int f = features.length + k;
                out.write((f + 1) + "\t" + itemOfFeature[k] + " -1\t" + featUtility[f] + "\t" + featSupport[f]
                        + "\t1\t1\titem\n");
            }
        }
    }

    static String fmt(double v) {
        if (v == Math.rint(v) && Math.abs(v) < 1e15) {
            return Long.toString((long) v);
        }
        String s = String.format(Locale.ROOT, "%.6f", v);
        int end = s.length();
        while (end > 0 && s.charAt(end - 1) == '0') {
            end--;
        }
        if (end > 0 && s.charAt(end - 1) == '.') {
            end--;
        }
        return s.substring(0, end);
    }
}
