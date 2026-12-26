package hus2vec;

import java.io.BufferedWriter;
import java.io.File;
import java.io.FileWriter;
import java.io.IOException;
import java.util.ArrayList;
import java.util.List;
import java.util.Random;
import java.util.TreeMap;

/**
 * Generates a labeled quantitative sequence database with planted, class-specific
 * sequential patterns whose items carry high unit profits. Used to validate that
 * HUS2Vec recovers discriminative structure.
 *
 * java -cp out hus2vec.SyntheticSequenceGenerator --out datasets/synth --name synth
 * With --order-classes all classes share the planted itemsets and differ only in their order.
 */
public final class SyntheticSequenceGenerator {

    public static void main(String[] args) throws IOException {
        String outDir = null;
        String name = "synth";
        int sequences = 3000;
        int classes = 3;
        int items = 300;
        double avgItemsets = 8;
        double avgItems = 3;
        int patternsPerClass = 3;
        double plantProb = 0.7;
        double crossPlantProb = 0.1;
        long seed = 42;
        boolean orderClasses = false;
        for (int i = 0; i < args.length; i++) {
            switch (args[i]) {
                case "--out": outDir = args[++i]; break;
                case "--name": name = args[++i]; break;
                case "--sequences": sequences = Integer.parseInt(args[++i]); break;
                case "--classes": classes = Integer.parseInt(args[++i]); break;
                case "--items": items = Integer.parseInt(args[++i]); break;
                case "--avg-itemsets": avgItemsets = Double.parseDouble(args[++i]); break;
                case "--avg-items": avgItems = Double.parseDouble(args[++i]); break;
                case "--patterns-per-class": patternsPerClass = Integer.parseInt(args[++i]); break;
                case "--plant-prob": plantProb = Double.parseDouble(args[++i]); break;
                case "--cross-plant-prob": crossPlantProb = Double.parseDouble(args[++i]); break;
                case "--seed": seed = Long.parseLong(args[++i]); break;
                case "--order-classes": orderClasses = true; break;
                default:
                    System.err.println("unknown argument " + args[i]);
                    System.exit(2);
            }
        }
        Random rnd = new Random(seed);
        outDir = outDir == null ? "datasets/" + name : outDir;
        new File(outDir).mkdirs();

        // Unit profits: background items 1..5; pattern items 6..15 so planted patterns are high-utility.
        int[] profit = new int[items + 1];
        for (int i = 1; i <= items; i++) {
            profit[i] = 1 + rnd.nextInt(5);
        }
        // Planted patterns: per class, patternsPerClass patterns of 2..3 itemsets with 1..2 items each,
        // drawn from a disjoint pool of items per class.
        List<List<int[][]>> planted = new ArrayList<>();
        int poolSize = Math.max(6, items / (classes * 4));
        for (int c = 0; c < classes; c++) {
            List<int[][]> list = new ArrayList<>();
            int poolStart = 1 + c * poolSize;
            for (int p = 0; p < patternsPerClass; p++) {
                int nSets = 2 + rnd.nextInt(2);
                int[][] pat = new int[nSets][];
                for (int k = 0; k < nSets; k++) {
                    int nItems = 1 + rnd.nextInt(2);
                    TreeMap<Integer, Boolean> set = new TreeMap<>();
                    while (set.size() < nItems) {
                        int it = poolStart + rnd.nextInt(poolSize);
                        set.put(Math.min(it, items), true);
                    }
                    pat[k] = set.keySet().stream().mapToInt(Integer::intValue).toArray();
                    for (int it : pat[k]) {
                        profit[it] = Math.max(profit[it], 6 + rnd.nextInt(10));
                    }
                }
                list.add(pat);
            }
            planted.add(list);
        }
        if (orderClasses) {
            // Every class plants the same itemsets, in a class-specific order: the classes
            // cannot be told apart by which items occur, only by the order of the itemsets.
            if (classes > 6) {
                throw new IllegalArgumentException("--order-classes supports at most 6 classes");
            }
            int[][] perms = {{0, 1, 2}, {2, 1, 0}, {1, 0, 2}, {0, 2, 1}, {1, 2, 0}, {2, 0, 1}};
            planted.clear();
            List<int[][]> base = new ArrayList<>();
            int next = 1;
            for (int p = 0; p < patternsPerClass; p++) {
                int[][] pat = new int[3][];
                for (int k = 0; k < 3; k++) {
                    pat[k] = new int[1 + rnd.nextInt(2)];
                    for (int j = 0; j < pat[k].length; j++) {
                        pat[k][j] = Math.min(next++, items);
                        profit[pat[k][j]] = 6 + rnd.nextInt(10);
                    }
                }
                base.add(pat);
            }
            for (int c = 0; c < classes; c++) {
                List<int[][]> list = new ArrayList<>();
                for (int[][] pat : base) {
                    list.add(new int[][] {pat[perms[c][0]], pat[perms[c][1]], pat[perms[c][2]]});
                }
                planted.add(list);
            }
        }

        try (BufferedWriter seqW = new BufferedWriter(new FileWriter(new File(outDir, name + "_seq.txt")));
             BufferedWriter clsW = new BufferedWriter(new FileWriter(new File(outDir, name + "_class.txt")));
             BufferedWriter infoW = new BufferedWriter(new FileWriter(new File(outDir, name + "_planted.txt")))) {
            infoW.write("# planted patterns (class: itemsets), unit profits of pattern items are 6..15\n");
            for (int c = 0; c < classes; c++) {
                for (int[][] pat : planted.get(c)) {
                    StringBuilder sb = new StringBuilder("class" + c + "\t");
                    for (int[] set : pat) {
                        for (int it : set) {
                            sb.append(it).append(' ');
                        }
                        sb.append("-1 ");
                    }
                    infoW.write(sb.toString().trim() + "\n");
                }
            }
            for (int s = 0; s < sequences; s++) {
                int cls = s % classes;
                int nSets = Math.max(2, poisson(rnd, avgItemsets));
                List<TreeMap<Integer, Integer>> seq = new ArrayList<>();
                for (int k = 0; k < nSets; k++) {
                    TreeMap<Integer, Integer> set = new TreeMap<>();
                    int nItems = Math.max(1, poisson(rnd, avgItems));
                    for (int j = 0; j < nItems; j++) {
                        int it = 1 + rnd.nextInt(items);
                        set.merge(it, 1 + rnd.nextInt(5), Integer::sum);
                    }
                    seq.add(set);
                }
                if (rnd.nextDouble() < plantProb) {
                    plant(seq, planted.get(cls).get(rnd.nextInt(patternsPerClass)), rnd);
                }
                if (classes > 1 && rnd.nextDouble() < crossPlantProb) {
                    int other = (cls + 1 + rnd.nextInt(classes - 1)) % classes;
                    plant(seq, planted.get(other).get(rnd.nextInt(patternsPerClass)), rnd);
                }
                StringBuilder sb = new StringBuilder();
                long su = 0;
                for (TreeMap<Integer, Integer> set : seq) {
                    for (var e : set.entrySet()) {
                        int u = e.getValue() * profit[e.getKey()];
                        su += u;
                        sb.append(e.getKey()).append('[').append(u).append("] ");
                    }
                    sb.append("-1 ");
                }
                sb.append("-2 SUtility:").append(su).append('\n');
                seqW.write(sb.toString());
                clsW.write("class" + cls + "\n");
            }
        }
        System.out.println("wrote " + sequences + " sequences, " + classes + " classes, " + items + " items to " + outDir
                + "/" + name + "_{seq,class,planted}.txt");
    }

    /** Inserts the pattern's itemsets into distinct, increasing itemsets of the sequence. */
    private static void plant(List<TreeMap<Integer, Integer>> seq, int[][] pat, Random rnd) {
        int n = seq.size();
        // choose pat.length distinct positions, sorted
        int[] pos = new int[pat.length];
        if (n >= pat.length) {
            boolean[] used = new boolean[n];
            for (int k = 0; k < pat.length; k++) {
                int p;
                do {
                    p = rnd.nextInt(n);
                } while (used[p]);
                used[p] = true;
                pos[k] = p;
            }
            java.util.Arrays.sort(pos);
        } else {
            for (int k = 0; k < pat.length; k++) {
                seq.add(new TreeMap<>());
                pos[k] = n + k;
            }
        }
        for (int k = 0; k < pat.length; k++) {
            TreeMap<Integer, Integer> set = seq.get(pos[k]);
            for (int it : pat[k]) {
                set.merge(it, 1 + rnd.nextInt(5), Integer::sum);
            }
        }
    }

    private static int poisson(Random rnd, double lambda) {
        double l = Math.exp(-lambda);
        int k = 0;
        double p = 1;
        do {
            k++;
            p *= rnd.nextDouble();
        } while (p > l);
        return k - 1;
    }
}
