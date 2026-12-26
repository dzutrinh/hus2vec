package hus2vec;

import java.io.BufferedWriter;
import java.io.File;
import java.io.FileWriter;
import java.io.IOException;
import java.lang.management.ManagementFactory;
import java.lang.management.MemoryPoolMXBean;
import java.lang.management.MemoryType;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/**
 * Command-line entry point: mine HUSPs, then embed every sequence.
 *
 * java -cp out hus2vec.HUS2Vec --input datasets/synth.zip --minutil 5000
 */
public final class HUS2Vec {

    static final class Options {
        String input;
        String classes;
        String outDir;
        String name;
        List<Long> minutils = new ArrayList<>();
        List<Double> minutilRatios = new ArrayList<>();
        List<Long> minsups = new ArrayList<>();
        List<Double> minsupRatios = new ArrayList<>();
        long patternSupport = 0;
        double patternSupportRatio = 0;
        int minLength = 1;
        int maxLength = 0;
        int gap = 0;
        int topK = 0;
        int maxPatterns = 0;
        HUSPMiner.Bounds bounds = HUSPMiner.Bounds.REACHABLE;
        HUSEmbedder.Weight weight = HUSEmbedder.Weight.TFIDF;
        HUSEmbedder.Format format = HUSEmbedder.Format.SPARSE;
        boolean dropEmpty = false;
        boolean itemTokens = false;
        double utilityFilter = 0.0;
        boolean noEmbed = false;
        boolean noPatterns = false;
        boolean quiet = false;
    }

    public static void main(String[] args) throws IOException {
        Options o;
        try {
            o = parse(args);
        } catch (IllegalArgumentException e) {
            System.err.println("error: " + e.getMessage());
            System.err.println();
            usage();
            System.exit(2);
            return;
        }
        if (o == null) {
            usage();
            return;
        }
        run(o);
    }

    static void run(Options o) throws IOException {
        if (o.input.endsWith(".zip")) { // a dataset in one file: its sequences are <name>.zip/<name>_seq.txt
            String zip = new File(o.input).getName();
            o.input += File.separator + zip.substring(0, zip.length() - 4) + "_seq.txt";
        }
        if (!SequenceDatabase.exists(o.input)) {
            throw new IOException("input not found: " + o.input);
        }
        File inFile = new File(o.input);
        String base = inFile.getName();
        if (o.name == null) {
            o.name = base.endsWith("_seq.txt") ? base.substring(0, base.length() - 8)
                    : base.contains(".") ? base.substring(0, base.lastIndexOf('.')) : base;
        }
        if (o.classes == null) {
            String guess = new File(inFile.getParentFile(), o.name + "_class.txt").getPath();
            if (SequenceDatabase.exists(guess)) {
                o.classes = guess;
            }
        }
        if (o.outDir == null) {
            File parent = inFile.getAbsoluteFile().getParentFile();
            o.outDir = parent == null ? "." : parent.getPath();
            if (o.outDir.endsWith(".zip")) { // the results of datasets/tiny.zip go to datasets/tiny
                o.outDir = o.outDir.substring(0, o.outDir.length() - 4);
            }
        }
        new File(o.outDir).mkdirs();

        // Resolve relative thresholds against the total utility (or size) of the database. The
        // first run uses the copy loaded for this, so a ratio costs no second load in time or heap.
        List<Long> thresholds = new ArrayList<>(o.minutils);
        List<Long> supports = new ArrayList<>(o.minsups);
        SequenceDatabase db = null;
        long loadMs = 0;
        if (!o.minutilRatios.isEmpty() || !o.minsupRatios.isEmpty()) {
            resetPeakMemory();
            long t0 = System.currentTimeMillis();
            db = SequenceDatabase.load(o.input, o.classes);
            loadMs = System.currentTimeMillis() - t0;
            long total = db.totalUtility();
            for (double r : o.minutilRatios) {
                thresholds.add(Math.max(1L, Math.round(r * total)));
            }
            for (double r : o.minsupRatios) {
                // smallest count with sup/N >= r, as sp_miner tests it (sup >= r * N)
                supports.add(Math.max(1L, (long) Math.ceil(r * db.size() - 1e-9)));
            }
        }
        boolean suffix = thresholds.size() + supports.size() > 1;
        for (long minutil : thresholds) {
            runOnce(o, minutil, 0, suffix ? "_mu" + minutil : "", db, loadMs);
            db = null; // the miner prunes items in place, so every further run loads its own copy
        }
        for (long minsup : supports) {
            runOnce(o, 0, minsup, suffix ? "_ms" + minsup : "", db, loadMs);
            db = null;
        }
    }

    /** One threshold. db is the database if it is already loaded (in loadMs milliseconds), else null. */
    static void runOnce(Options o, long minutil, long minsup, String suffix, SequenceDatabase db, long loadMs)
            throws IOException {
        if (db == null) {
            System.gc(); // what an earlier threshold left on the heap is not part of this run
            resetPeakMemory();
            long t0 = System.currentTimeMillis();
            db = SequenceDatabase.load(o.input, o.classes);
            loadMs = System.currentTimeMillis() - t0;
        }
        long t1 = System.currentTimeMillis();
        int distinctItems = db.distinctItemCount();
        long totalUtility = db.totalUtility();
        int nonEmptySequences = 0;
        long positions = 0;
        int maxItemsets = 0;
        for (Sequence s : db.sequences) {
            if (s.size() > 0) {
                nonEmptySequences++;
            }
            positions += s.size();
            maxItemsets = Math.max(maxItemsets, s.itemsetCount());
        }

        // item tokens are taken from the sequences as loaded; the miner prunes items afterwards
        HUSEmbedder.ItemRows itemRows = o.itemTokens && !o.noEmbed ? HUSEmbedder.itemRows(db) : null;
        long floor = Math.max(o.patternSupport, o.patternSupportRatio > 0
                ? (long) Math.ceil(o.patternSupportRatio * db.size() - 1e-9) : 0);
        HUSPMiner miner = new HUSPMiner(db, minutil, minsup, floor, o.minLength, o.maxLength, o.gap, !o.noEmbed);
        miner.stopAfter(o.maxPatterns);
        miner.useBounds(o.bounds);
        List<Pattern> patterns = miner.mine();
        long t2 = System.currentTimeMillis();

        int[] byLength = new int[Math.max(1, miner.maxDepthReached()) + 1];
        int maxItemsetsInPattern = 0;
        for (Pattern p : patterns) {
            byLength[p.length]++;
            maxItemsetsInPattern = Math.max(maxItemsetsInPattern, p.itemsetCount());
        }

        String prefix = new File(o.outDir, o.name).getPath();
        if (!o.noPatterns) {
            writePatterns(prefix + "_husp" + suffix + ".txt", patterns);
        }

        HUSEmbedder emb = null;
        String embPath = null;
        long t3 = t2;
        if (!o.noEmbed) {
            emb = new HUSEmbedder(db, patterns, o.topK, o.utilityFilter, itemRows);
            embPath = prefix + "_hus2vec_" + o.weight.name().toLowerCase(Locale.ROOT) + suffix
                    + (o.format == HUSEmbedder.Format.DENSE ? ".csv" : ".txt");
            emb.write(embPath, o.weight, o.format, o.dropEmpty);
            emb.writeFeatures(prefix + "_hus2vec_features" + suffix + ".txt");
            t3 = System.currentTimeMillis();
        }
        long peakMb = peakMemoryMb();

        StringBuilder sb = new StringBuilder();
        sb.append("HUS2Vec\n");
        sb.append("input             : ").append(o.input).append('\n');
        sb.append("classes           : ").append(o.classes == null ? "(none)" : o.classes).append('\n');
        sb.append("sequences         : ").append(db.size()).append(" (non-empty ").append(nonEmptySequences)
                .append(")\n");
        sb.append("distinct items    : ").append(distinctItems).append('\n');
        sb.append("item occurrences  : ").append(positions).append('\n');
        sb.append("max itemsets/seq  : ").append(maxItemsets).append('\n');
        sb.append("total utility     : ").append(totalUtility).append('\n');
        if (minsup > 0) {
            sb.append("mode              : frequent (support threshold; utilities not used for selection)\n");
            sb.append("minsup            : ").append(minsup).append(String.format(Locale.ROOT, " (%.4f%% of sequences)\n",
                    db.size() == 0 ? 0.0 : 100.0 * minsup / db.size()));
        } else {
            sb.append("minutil           : ").append(minutil).append(String.format(Locale.ROOT, " (%.4f%% of total)\n",
                    totalUtility == 0 ? 0.0 : 100.0 * minutil / totalUtility));
            if (floor > 0) {
                sb.append("pattern support   : >= ").append(floor).append(String.format(Locale.ROOT,
                        " sequences (%.4f%%)\n", db.size() == 0 ? 0.0 : 100.0 * floor / db.size()));
            }
        }
        sb.append("min/max length    : ").append(o.minLength).append(" / ")
                .append(o.maxLength == 0 ? "unlimited" : String.valueOf(o.maxLength)).append('\n');
        sb.append("gap constraint    : ").append(o.gap == 0 ? "none" : String.valueOf(o.gap)).append('\n');
        sb.append("bounds            : ").append(minsup > 0 ? "support" : miner.bounds().name().toLowerCase(Locale.ROOT)).append('\n');
        sb.append("items pruned      : ").append(miner.itemsRemoved()).append('\n');
        sb.append("candidates        : ").append(miner.candidateCount()).append('\n');
        sb.append("HUSPs             : ").append(patterns.size()).append('\n');
        if (miner.stopped()) {
            sb.append("stopped           : more than ").append(o.maxPatterns).append(" patterns, the rest was not mined\n");
        }
        sb.append("HUSPs by length   :");
        for (int l = 1; l < byLength.length; l++) {
            sb.append(' ').append(l).append('=').append(byLength[l]);
        }
        sb.append('\n');
        sb.append("max itemsets/HUSP : ").append(maxItemsetsInPattern).append('\n');
        if (emb != null) {
            sb.append("embedding         : ").append(embPath).append('\n');
            sb.append("weight / format   : ").append(o.weight.name().toLowerCase(Locale.ROOT)).append(" / ")
                    .append(o.format.name().toLowerCase(Locale.ROOT)).append('\n');
            sb.append("dimension         : ").append(emb.dimension()).append('\n');
            if (o.itemTokens) {
                sb.append("item tokens       : ").append(emb.itemFeatures()).append(" item features after the patterns\n");
            }
            if (o.utilityFilter > 0) {
                sb.append("utility filter    : ").append(o.utilityFilter).append(" x average utility, removed ")
                        .append(emb.filteredOccurrences()).append(" of ").append(emb.occurrences())
                        .append(" pattern occurrences\n");
            }
            sb.append("empty rows        : ").append(emb.emptyRows()).append(String.format(Locale.ROOT, " (%.2f%%)%s\n",
                    db.size() == 0 ? 0.0 : 100.0 * emb.emptyRows() / db.size(), o.dropEmpty ? ", dropped" : ""));
            sb.append("avg non-zeros/row : ").append(String.format(Locale.ROOT, "%.2f",
                    db.size() == 0 ? 0.0 : emb.nonZeros() / (double) db.size())).append('\n');
        }
        sb.append("time load / mine / embed : ").append(loadMs).append(" / ").append(t2 - t1).append(" / ")
                .append(t3 - t2).append(" ms\n");
        sb.append("peak heap         : ").append(peakMb).append(" MB\n");
        String report = sb.toString();
        if (!o.quiet) {
            System.out.print(report);
        }
        try (BufferedWriter w = new BufferedWriter(new FileWriter(prefix + "_hus2vec_stats" + suffix + ".txt"))) {
            w.write(report);
        }
    }

    static void writePatterns(String path, List<Pattern> patterns) throws IOException {
        try (BufferedWriter w = new BufferedWriter(new FileWriter(path, false), 1 << 16)) {
            for (Pattern p : patterns) {
                w.write(p + " #UTIL: " + p.utility + " #SUP: " + p.support + "\n");
            }
        }
    }

    static Options parse(String[] args) {
        Options o = new Options();
        if (args.length == 0) {
            return null;
        }
        for (int i = 0; i < args.length; i++) {
            String a = args[i];
            switch (a) {
                case "-h":
                case "--help":
                    return null;
                case "--input":
                    o.input = need(args, ++i, a);
                    break;
                case "--classes":
                    o.classes = need(args, ++i, a);
                    break;
                case "--out-dir":
                    o.outDir = need(args, ++i, a);
                    break;
                case "--name":
                    o.name = need(args, ++i, a);
                    break;
                case "--minutil":
                    for (String v : need(args, ++i, a).split(",")) {
                        o.minutils.add(Long.parseLong(v.trim()));
                    }
                    break;
                case "--minutil-ratio":
                    for (String v : need(args, ++i, a).split(",")) {
                        double r = Double.parseDouble(v.trim());
                        if (r <= 0 || r > 1) {
                            throw new IllegalArgumentException("--minutil-ratio must be in (0, 1]");
                        }
                        o.minutilRatios.add(r);
                    }
                    break;
                case "--minsup":
                    for (String v : need(args, ++i, a).split(",")) {
                        o.minsups.add(Long.parseLong(v.trim()));
                    }
                    break;
                case "--minsup-ratio":
                    for (String v : need(args, ++i, a).split(",")) {
                        double r = Double.parseDouble(v.trim());
                        if (r <= 0 || r > 1) {
                            throw new IllegalArgumentException("--minsup-ratio must be in (0, 1]");
                        }
                        o.minsupRatios.add(r);
                    }
                    break;
                case "--pattern-support":
                    o.patternSupport = Long.parseLong(need(args, ++i, a));
                    break;
                case "--pattern-support-ratio":
                    o.patternSupportRatio = Double.parseDouble(need(args, ++i, a));
                    break;
                case "--min-length":
                    o.minLength = Integer.parseInt(need(args, ++i, a));
                    break;
                case "--max-length":
                    o.maxLength = Integer.parseInt(need(args, ++i, a));
                    break;
                case "--bounds":
                    try {
                        o.bounds = HUSPMiner.Bounds.valueOf(need(args, ++i, a).toUpperCase(Locale.ROOT));
                    } catch (IllegalArgumentException e) {
                        throw new IllegalArgumentException("--bounds must be reachable, length, window, mrsu or classic");
                    }
                    break;
                case "--gap":
                    o.gap = Integer.parseInt(need(args, ++i, a));
                    break;
                case "--top-k":
                    o.topK = Integer.parseInt(need(args, ++i, a));
                    break;
                case "--max-patterns":
                    o.maxPatterns = Integer.parseInt(need(args, ++i, a));
                    break;
                case "--weight":
                    o.weight = HUSEmbedder.Weight.valueOf(need(args, ++i, a).toUpperCase(Locale.ROOT));
                    break;
                case "--format":
                    o.format = HUSEmbedder.Format.valueOf(need(args, ++i, a).toUpperCase(Locale.ROOT));
                    break;
                case "--drop-empty":
                    o.dropEmpty = true;
                    break;
                case "--item-tokens":
                    o.itemTokens = true;
                    break;
                case "--utility-filter":
                    o.utilityFilter = Double.parseDouble(need(args, ++i, a));
                    if (o.utilityFilter < 0) {
                        throw new IllegalArgumentException("--utility-filter must be >= 0");
                    }
                    break;
                case "--no-embed":
                    o.noEmbed = true;
                    break;
                case "--no-patterns":
                    o.noPatterns = true;
                    break;
                case "--quiet":
                    o.quiet = true;
                    break;
                default:
                    throw new IllegalArgumentException("unknown argument " + a);
            }
        }
        if (o.maxPatterns > 0 && !(o.noEmbed && o.noPatterns)) {
            throw new IllegalArgumentException("--max-patterns only counts: use it with --no-embed --no-patterns");
        }
        if (o.input == null) {
            throw new IllegalArgumentException("--input is required");
        }
        if (o.minutils.isEmpty() && o.minutilRatios.isEmpty() && o.minsups.isEmpty() && o.minsupRatios.isEmpty()) {
            throw new IllegalArgumentException("--minutil, --minutil-ratio, --minsup or --minsup-ratio is required");
        }
        return o;
    }

    private static String need(String[] args, int i, String flag) {
        if (i >= args.length) {
            throw new IllegalArgumentException(flag + " needs a value");
        }
        return args[i];
    }

    static void usage() {
        System.out.println(String.join("\n",
                "HUS2Vec: high-utility sequential pattern mining + sequence embedding",
                "",
                "usage: java -cp out hus2vec.HUS2Vec --input <name>.zip (--minutil N[,N..] | --minutil-ratio R[,R..]) [options]",
                "",
                "  --input <file>         SPMF quantitative sequence file <name>_seq.txt (item[utility] ... -1 ... -2),",
                "                         or <name>.zip with this file in it",
                "  --classes <file>       one label per sequence; default <name>_class.txt next to the sequences",
                "  --minutil <N>          absolute utility threshold(s), comma separated",
                "  --minutil-ratio <R>    threshold(s) as a fraction of the total database utility",
                "  --minsup <N>           frequent mode: support threshold(s) in sequences, utilities ignored for selection",
                "  --minsup-ratio <R>     frequent mode: support threshold(s) as a fraction of the sequence count",
                "  --pattern-support <N>  with --minutil: a pattern must also occur in at least N sequences (default 0 = off)",
                "  --pattern-support-ratio <R>  the same floor as a fraction of the sequence count",
                "  --min-length <n>       shortest pattern emitted (default 1)",
                "  --max-length <n>       longest pattern grown (default unlimited)",
                "  --gap <g>              consecutive pattern itemsets at most g itemsets apart (1 = adjacent; default 0 = no constraint)",
                "  --bounds <b>           upper bounds, same patterns with each: reachable (default, the largest utilities within",
                "                         reach under the gap and the length cap), length or window (only one of the two),",
                "                         mrsu (SWU, PEU, MRSU; also used without --max-length), classic (SWU, PEU, RSU)",
                "  --top-k <k>            keep only the k highest-utility patterns as features (default all)",
                "  --max-patterns <n>     stop once more than n patterns are found; for threshold searches, with",
                "                         --no-embed --no-patterns (the statistics then report n + 1 patterns)",
                "  --weight <w>           binary | utility | share | tfidf | gtfidf (default tfidf); gtfidf is a",
                "                         global weight u(p)/max u * log10(1 + N/sup(p)), the same in every sequence",
                "  --item-tokens          also write every item of a sequence as a feature (ids after the patterns)",
                "  --utility-filter <f>   keep pattern p in sequence s only if u(p,s) >= f * u(p)/sup(p)",
                "                         (default 0 = keep all; 1 = at least the pattern's average utility)",
                "  --format <f>           sparse (label<TAB>fid:val ...) | bag (label<TAB>fid ...) | dense (csv)",
                "  --drop-empty           omit sequences that contain no pattern (default: keep, aligned with labels)",
                "  --out-dir <dir>        output directory (default: directory of the input; for <name>.zip the folder <name> beside it)",
                "  --name <base>          output base name (default derived from the input file name)",
                "  --no-embed             mine patterns only",
                "  --no-patterns          do not write the <name>_husp.txt file",
                "  --quiet                do not print the report",
                "",
                "outputs: <name>_husp.txt, <name>_hus2vec_<weight>.txt, <name>_hus2vec_features.txt, <name>_hus2vec_stats.txt"));
    }

    static void resetPeakMemory() {
        for (MemoryPoolMXBean pool : ManagementFactory.getMemoryPoolMXBeans()) {
            pool.resetPeakUsage();
        }
    }

    static long peakMemoryMb() {
        double total = 0;
        for (MemoryPoolMXBean pool : ManagementFactory.getMemoryPoolMXBeans()) {
            if (pool.getType() == MemoryType.HEAP) {
                total += pool.getPeakUsage().getUsed();
            }
        }
        return Math.round(total / 1024 / 1024);
    }
}
