package hus2vec;

import java.io.BufferedInputStream;
import java.io.BufferedOutputStream;
import java.io.EOFException;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;

/**
 * Learns the token vectors of HUS2Vec-F.
 *
 * <p>A sequence is a row of token weights a. Its vector is f = sum a_t e_t / |a|, so a sequence that was not in the training
 * set gets its vector by the same sum. In training a random part of the tokens is hidden, f comes from the visible ones,
 * and all tokens of the sequence have to be told from random ones: the objective of PV-DBOW with a computed vector in place
 * of a free one (hiding tokens and summing vectors: Chen, 2017). Two kinds of negatives:
 * <ul>
 * <li>ordinary: any token, by its number of sequences to the power 0.75;</li>
 * <li>sibling: a token of the same group, by its number of sequences. For tokens (item, utility level) the group is the item,
 * so only the utility tells target and negative apart. A sibling may be the target itself.</li>
 * </ul>
 *
 * <p>scripts/hus2vec_encoder.py writes the input to stdin and reads the vectors from stdout, all numbers little-endian.
 * One thread; the same input gives the same output.
 */
public final class SequenceEncoder {
    private final int n, d, epochs, negatives, siblings, targets;
    private final float hidden, rate;
    private final int[] row, token, noise, sibling, from, to;
    private final float[] weight, e, q;
    private long state;

    private SequenceEncoder(InputStream in) throws IOException {
        int[] h = ints(in, 11);
        n = h[0];
        d = h[2];
        epochs = h[4];
        negatives = h[5];
        siblings = h[6];
        targets = h[7];
        state = h[10] * 0x9E3779B97F4A7C15L + 1;
        float[] r = floats(in, 2);
        hidden = r[0];
        rate = r[1];
        row = ints(in, n + 1);
        token = ints(in, h[3]);
        weight = floats(in, h[3]);
        noise = ints(in, h[8]);
        sibling = ints(in, h[9]);
        from = ints(in, h[1]);
        to = ints(in, h[1]);
        e = floats(in, Math.multiplyExact(h[1], d));
        q = new float[e.length];
        for (int i = 0; i < 20; i++) {
            next();
        }
    }

    public static void main(String[] args) throws IOException {
        SequenceEncoder s = new SequenceEncoder(new BufferedInputStream(System.in, 1 << 16));
        s.train();
        try (OutputStream out = new BufferedOutputStream(System.out, 1 << 16)) {
            ByteBuffer b = ByteBuffer.allocate(4 * s.d).order(ByteOrder.LITTLE_ENDIAN);
            for (int t = 0; t < s.e.length; t += s.d) {
                b.asFloatBuffer().put(s.e, t, s.d);
                out.write(b.array());
            }
        }
    }

    private void train() {
        int widest = 1;
        int[] order = new int[n];
        for (int s = 0; s < n; s++) {
            order[s] = s;
            widest = Math.max(widest, row[s + 1] - row[s]);
        }
        boolean[] visible = new boolean[widest];
        int[] target = new int[widest];
        float[] f = new float[d];
        float[] g = new float[d];
        double steps = (double) epochs * n;
        long step = 0;
        for (int epoch = 0; epoch < epochs; epoch++) {
            for (int i = n - 1; i > 0; i--) {
                swap(order, i, next(i + 1));
            }
            for (int s : order) {
                float lr = rate * (float) Math.max(0.01, 1 - step++ / steps);
                int begin = row[s];
                int length = row[s + 1] - begin;
                for (int k = 0; k < length; k += targets) { // a long sequence gets several steps
                    step(begin, length, lr, visible, target, f, g);
                }
            }
        }
    }

    private void step(int begin, int length, float lr, boolean[] visible, int[] target, float[] f, float[] g) {
        java.util.Arrays.fill(f, 0);
        java.util.Arrays.fill(g, 0);
        double square = 0;
        for (int i = 0; i < length; i++) {
            visible[i] = length == 1 || (next() >>> 40) / 16777216f >= hidden;
        }
        // Definition 9 (vector of a sequence), here from the visible tokens only: f is the sum of a_sp e_p, and norm scales the
        // weights of these tokens to unit length
        for (int i = 0; i < length; i++) {
            if (visible[i]) {
                square += show(begin + i, f);
            }
        }
        if (square == 0) {
            int i = next(length);
            visible[i] = true;
            square = show(begin + i, f);
        }
        float norm = 1 / (float) Math.sqrt(square);
        for (int i = 0; i < d; i++) {
            f[i] *= norm;
        }
        for (int i = 0; i < length; i++) {
            target[i] = i;
        }
        for (int k = 0; k < Math.min(length, targets); k++) {
            swap(target, k, k + next(length - k));
        }
        for (int k = 0; k < Math.min(length, targets); k++) {
            int t = token[begin + target[k]];
            pair(t, 1, f, g, lr);
            for (int j = 0; j < negatives; j++) {
                int v = noise[next(noise.length)];
                if (v != t) {
                    pair(v, 0, f, g, lr);
                }
            }
            // Theorem 2: the K random tokens of a pair (i, l) are pairs of the same item, drawn with the probability Pr(l | i),
            // so J(s) is smallest where the score of (i, l) is ln(Pr(l | i, s) / Pr(l | i)) - ln K
            for (int j = 0; j < siblings; j++) {
                pair(sibling[from[t] + next(to[t] - from[t])], 0, f, g, lr);
            }
        }
        for (int i = 0; i < length; i++) {
            if (visible[i]) {
                add(e, token[begin + i] * d, g, 0, lr * weight[begin + i] * norm);
            }
        }
    }

    /** Adds the vector of one token to f; returns its squared weight. */
    private double show(int p, float[] f) {
        add(f, 0, e, token[p] * d, weight[p]);
        return weight[p] * weight[p];
    }

    /** One logistic step: the score of token t for f towards the label; the gradient for f is collected in g. */
    private void pair(int t, int label, float[] f, float[] g, float lr) {
        int o = t * d;
        float z = Math.max(-12, Math.min(12, dot(q, o, f)));
        float error = label - 1 / (1 + (float) Math.exp(-z));
        add(g, 0, q, o, error);
        add(q, o, f, 0, lr * error);
    }

    private float dot(float[] a, int o, float[] b) {
        float s0 = 0, s1 = 0, s2 = 0, s3 = 0, s4 = 0, s5 = 0, s6 = 0, s7 = 0;
        int i = 0;
        for (; i + 7 < d; i += 8) {
            s0 += a[o + i] * b[i];
            s1 += a[o + i + 1] * b[i + 1];
            s2 += a[o + i + 2] * b[i + 2];
            s3 += a[o + i + 3] * b[i + 3];
            s4 += a[o + i + 4] * b[i + 4];
            s5 += a[o + i + 5] * b[i + 5];
            s6 += a[o + i + 6] * b[i + 6];
            s7 += a[o + i + 7] * b[i + 7];
        }
        for (; i < d; i++) {
            s0 += a[o + i] * b[i];
        }
        return s0 + s1 + s2 + s3 + s4 + s5 + s6 + s7;
    }

    private void add(float[] y, int yo, float[] x, int xo, float a) {
        for (int i = 0; i < d; i++) {
            y[yo + i] += a * x[xo + i];
        }
    }

    private static void swap(int[] x, int i, int j) {
        int t = x[i];
        x[i] = x[j];
        x[j] = t;
    }

    /** Xorshift generator, 64 bits. */
    private long next() {
        long x = state;
        x ^= x << 13;
        x ^= x >>> 7;
        x ^= x << 17;
        return state = x;
    }

    private int next(int bound) {
        return (int) Long.remainderUnsigned(next(), bound);
    }

    private static ByteBuffer read(InputStream in, int count) throws IOException {
        byte[] b = in.readNBytes(Math.multiplyExact(4, count));
        if (b.length < 4 * count) {
            throw new EOFException("input ends early: " + b.length + " of " + 4 * count + " bytes");
        }
        return ByteBuffer.wrap(b).order(ByteOrder.LITTLE_ENDIAN);
    }

    private static int[] ints(InputStream in, int count) throws IOException {
        int[] x = new int[count];
        read(in, count).asIntBuffer().get(x);
        return x;
    }

    private static float[] floats(InputStream in, int count) throws IOException {
        float[] x = new float[count];
        read(in, count).asFloatBuffer().get(x);
        return x;
    }
}
