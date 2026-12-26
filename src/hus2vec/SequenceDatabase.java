package hus2vec;

import java.io.BufferedReader;
import java.io.File;
import java.io.FileNotFoundException;
import java.io.FileReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.zip.ZipEntry;
import java.util.zip.ZipFile;

/**
 * A labeled quantitative sequence database. Loads the SPMF quantitative-sequence text
 * format: one sequence per line, item[utility] for every item, -1 after every itemset,
 * then -2 and SUtility:total.
 */
public final class SequenceDatabase {
    public final List<Sequence> sequences = new ArrayList<>();
    /** One label per sequence, or null when no class file was given. */
    public String[] labels;
    /** Largest item id seen while loading. */
    public int maxItem = 0;
    /** Item occurrences with utility 0 seen while loading; the miner assumes there are none. */
    public long zeroUtilities = 0;

    // Scratch buffers used while parsing one line.
    private int[] bufItems = new int[64];
    private int[] bufUtils = new int[64];
    private int[] bufStarts = new int[16];
    private int[] setItems = new int[16];
    private int[] setUtils = new int[16];

    public static SequenceDatabase load(String seqPath, String classPath) throws IOException {
        SequenceDatabase db = new SequenceDatabase();
        try (BufferedReader br = open(seqPath)) {
            String line;
            int lineNo = 0;
            while ((line = br.readLine()) != null) {
                lineNo++;
                line = line.trim();
                if (line.isEmpty()) {
                    continue;
                }
                char c = line.charAt(0);
                if (c == '#' || c == '%' || c == '@') {
                    continue;
                }
                db.sequences.add(db.parse(line, db.sequences.size(), lineNo));
            }
        }
        db.bufItems = null;
        db.bufUtils = null;
        db.bufStarts = null;
        db.setItems = null;
        db.setUtils = null;
        if (db.zeroUtilities > 0) {
            System.err.println("warning: " + db.zeroUtilities + " item occurrences have utility 0; the miner assumes "
                    + "positive utilities and can miss patterns that end in such items: " + seqPath);
        }
        if (classPath != null) {
            db.labels = loadLabels(classPath);
            if (db.labels.length != db.sequences.size()) {
                throw new IOException("class file has " + db.labels.length + " labels but sequence file has "
                        + db.sequences.size() + " sequences: " + classPath);
            }
        }
        return db;
    }

    /** Item ids and utilities are whole numbers, as in every SPMF file. */
    private static int whole(String s, String what, String token, int lineNo) {
        try {
            return Integer.parseInt(s);
        } catch (NumberFormatException e) {
            throw new IllegalArgumentException("line " + lineNo + ": the " + what + " in '" + token + "' is not a whole number up to "
                    + Integer.MAX_VALUE + "; for decimal utilities multiply all of them by one constant and round");
        }
    }

    /** Opens a text file. A path may lead into a zip file: datasets/tiny.zip/tiny_seq.txt. */
    static BufferedReader open(String path) throws IOException {
        int end = path.indexOf(".zip" + File.separator);
        if (end < 0) {
            return new BufferedReader(new FileReader(path));
        }
        ZipFile zip = new ZipFile(path.substring(0, end + 4));
        ZipEntry entry = zip.getEntry(path.substring(end + 5).replace(File.separatorChar, '/'));
        if (entry == null) {
            zip.close();
            throw new FileNotFoundException(path);
        }
        return new BufferedReader(new InputStreamReader(zip.getInputStream(entry))) {
            @Override
            public void close() throws IOException {
                super.close();
                zip.close();
            }
        };
    }

    static boolean exists(String path) throws IOException {
        int end = path.indexOf(".zip" + File.separator);
        File file = new File(end < 0 ? path : path.substring(0, end + 4));
        if (end < 0 || !file.isFile()) {
            return file.isFile();
        }
        try (ZipFile zip = new ZipFile(file)) {
            return zip.getEntry(path.substring(end + 5).replace(File.separatorChar, '/')) != null;
        }
    }

    /** Reads one label per non-empty line; the label is the first tab-separated field. */
    static String[] loadLabels(String classPath) throws IOException {
        List<String> out = new ArrayList<>();
        try (BufferedReader br = open(classPath)) {
            String line;
            while ((line = br.readLine()) != null) {
                if (line.trim().isEmpty()) {
                    continue;
                }
                int tab = line.indexOf('\t');
                out.add(tab < 0 ? line.trim() : line.substring(0, tab).trim());
            }
        }
        return out.toArray(new String[0]);
    }

    private Sequence parse(String line, int sid, int lineNo) {
        String[] tok = line.split("\\s+");
        int n = 0;
        int m = 0;
        int setSize = 0;
        for (String t : tok) {
            if (t.equals("-2")) {
                break;
            }
            if (t.equals("-1")) {
                if (setSize > 0) {
                    // flush current itemset
                    if (m + 1 >= bufStarts.length) {
                        bufStarts = Arrays.copyOf(bufStarts, bufStarts.length * 2);
                    }
                    bufStarts[m++] = n;
                    n = flushItemset(setSize, n);
                    setSize = 0;
                }
                continue;
            }
            if (t.startsWith("SUtility")) {
                continue;
            }
            int lb = t.indexOf('[');
            int rb = t.indexOf(']');
            if (lb <= 0 || rb < lb) {
                throw new IllegalArgumentException("line " + lineNo + ": expected item[utility], got '" + t + "'");
            }
            int item = whole(t.substring(0, lb), "item id", t, lineNo);
            int util = whole(t.substring(lb + 1, rb), "utility", t, lineNo);
            if (item < 0) {
                throw new IllegalArgumentException("line " + lineNo + ": negative item id " + item);
            }
            if (util < 0) {
                throw new IllegalArgumentException("line " + lineNo + ": negative utility for item " + item);
            }
            if (util == 0) {
                zeroUtilities++;
            }
            if (item > maxItem) {
                maxItem = item;
            }
            if (setSize == setItems.length) {
                setItems = Arrays.copyOf(setItems, setSize * 2);
                setUtils = Arrays.copyOf(setUtils, setSize * 2);
            }
            setItems[setSize] = item;
            setUtils[setSize] = util;
            setSize++;
        }
        if (setSize > 0) {
            if (m + 1 >= bufStarts.length) {
                bufStarts = Arrays.copyOf(bufStarts, bufStarts.length * 2);
            }
            bufStarts[m++] = n;
            n = flushItemset(setSize, n);
        }
        int[] starts = Arrays.copyOf(bufStarts, m + 1);
        starts[m] = n;
        return new Sequence(sid, Arrays.copyOf(bufItems, n), Arrays.copyOf(bufUtils, n), starts);
    }

    /** Sorts the pending itemset, merges duplicate items by summing, appends it at position n. */
    private int flushItemset(int setSize, int n) {
        // insertion sort on (item, util) pairs; itemsets are short
        for (int j = 1; j < setSize; j++) {
            int it = setItems[j];
            int ut = setUtils[j];
            int i = j - 1;
            while (i >= 0 && setItems[i] > it) {
                setItems[i + 1] = setItems[i];
                setUtils[i + 1] = setUtils[i];
                i--;
            }
            setItems[i + 1] = it;
            setUtils[i + 1] = ut;
        }
        while (n + setSize > bufItems.length) {
            bufItems = Arrays.copyOf(bufItems, bufItems.length * 2);
            bufUtils = Arrays.copyOf(bufUtils, bufUtils.length * 2);
        }
        int last = -1;
        for (int j = 0; j < setSize; j++) {
            if (setItems[j] == last) {
                bufUtils[n - 1] += setUtils[j];
            } else {
                bufItems[n] = setItems[j];
                bufUtils[n] = setUtils[j];
                last = setItems[j];
                n++;
            }
        }
        return n;
    }

    public int size() {
        return sequences.size();
    }

    public long totalUtility() {
        long t = 0;
        for (Sequence s : sequences) {
            t += s.su;
        }
        return t;
    }

    /** Number of distinct items that occur in at least one sequence. */
    public int distinctItemCount() {
        boolean[] seen = new boolean[maxItem + 1];
        int c = 0;
        for (Sequence s : sequences) {
            for (int it : s.items) {
                if (!seen[it]) {
                    seen[it] = true;
                    c++;
                }
            }
        }
        return c;
    }

    /** Support of each item (number of sequences containing it), indexed by item id. */
    public long[] computeSupport() {
        long[] sup = new long[maxItem + 1];
        int[] stamp = new int[maxItem + 1];
        Arrays.fill(stamp, -1);
        for (Sequence s : sequences) {
            for (int it : s.items) {
                if (stamp[it] != s.sid) {
                    stamp[it] = s.sid;
                    sup[it]++;
                }
            }
        }
        return sup;
    }

    /** SWU(i) = sum of su(s) over sequences s containing i, indexed by item id. */
    public long[] computeSWU() {
        long[] swu = new long[maxItem + 1];
        int[] stamp = new int[maxItem + 1];
        Arrays.fill(stamp, -1);
        for (Sequence s : sequences) {
            for (int it : s.items) {
                if (stamp[it] != s.sid) {
                    stamp[it] = s.sid;
                    swu[it] += s.su;
                }
            }
        }
        return swu;
    }

    /**
     * The argument of Theorem 1 for single items: u(t') <= SWU_L(i) for every item i of t'.
     *
     * <p>Removes every item that no pattern of at most length items under the gap constraint can lift to
     * minutil: the sum over sequences of its best patternBoundAt is too small. A removal lowers the bound
     * of the items around it, so this repeats until nothing changes; only changed sequences are bounded
     * again. Returns the number of distinct items removed. For all, see patternBoundAt.
     */
    public int pruneByReachableUtility(long minutil, int length, int gap, boolean all) {
        long[] total = new long[maxItem + 1];
        int[] best = new int[maxItem + 1];
        boolean[] keep = new boolean[maxItem + 1];
        int[][] bounds = new int[sequences.size()][];
        for (int k = 0; k < bounds.length; k++) {
            bounds[k] = sequences.get(k).patternBoundAt(length, gap, all);
            addBest(sequences.get(k), bounds[k], total, best, 1);
        }
        int count = 0;
        while (true) {
            int removed = 0;
            for (int i = 0; i <= maxItem; i++) {
                keep[i] = total[i] >= minutil;
                if (total[i] > 0 && !keep[i]) {
                    removed++;
                }
            }
            if (removed == 0) {
                return count;
            }
            count += removed;
            for (int k = 0; k < bounds.length; k++) {
                Sequence s = sequences.get(k);
                if (s.containsUnkept(keep)) {
                    addBest(s, bounds[k], total, best, -1);
                    s.removeItems(keep);
                    bounds[k] = s.patternBoundAt(length, gap, all);
                    addBest(s, bounds[k], total, best, 1);
                }
            }
        }
    }

    /** Adds sign * (largest bound of its occurrences in s) to the total of every item; best is all 0 before and after. */
    private static void addBest(Sequence s, int[] bound, long[] total, int[] best, int sign) {
        for (int p = 0; p < bound.length; p++) {
            int it = s.items[p];
            if (bound[p] > best[it]) {
                total[it] += (long) sign * (bound[p] - best[it]);
                best[it] = bound[p];
            }
        }
        for (int it : s.items) {
            best[it] = 0;
        }
    }

    /**
     * Removes every item whose SWU is below minutil from every sequence.
     * Returns the number of distinct items removed.
     */
    public int pruneItems(long minutil, long[] swu) {
        boolean[] keep = new boolean[maxItem + 1];
        int removed = 0;
        for (int i = 0; i <= maxItem; i++) {
            keep[i] = swu[i] >= minutil;
            if (swu[i] > 0 && !keep[i]) {
                removed++;
            }
        }
        if (removed == 0) {
            return 0;
        }
        for (Sequence s : sequences) {
            if (s.containsUnkept(keep)) {
                s.removeItems(keep);
            }
        }
        return removed;
    }
}
