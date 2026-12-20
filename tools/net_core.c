/* The inner loop of tools/train.py: one pass of stochastic gradient descent (AdaGrad) over the
   training sentences, and a forward pass for scoring.  Plain C so that training takes seconds
   and needs nothing installed beyond a C compiler.

   The network (see src/net.py):
     z[k] = sum of W[feature][k] over the features of a line
     up[k]   = clip(z[k] - a[k], 0, 1)      a[k] >= 0
     down[k] = clip(-z[k] - b[k], 0, 1)     b[k] >= 0
     out[j]  = clip(c[j] + sum_k vp[j][k] * up[k] + vn[j][k] * down[k], 0, 1)
*/
#include <math.h>
#include <stdlib.h>

static unsigned int state;
static double rnd(void) { state = state * 1664525u + 1013904223u; return (state >> 8) / 16777216.0; }
static double clip(double v, double lo, double hi) { return v < lo ? lo : (v > hi ? hi : v); }

static void hidden(const int *feat, int m, int K, const double *W, const double *a, const double *b,
                   double *z, double *up, double *down)
{
    for (int k = 0; k < K; k++) z[k] = 0;
    for (int t = 0; t < m; t++) {
        const double *w = W + (long)feat[t] * K;
        for (int k = 0; k < K; k++) z[k] += w[k];
    }
    for (int k = 0; k < K; k++) {
        up[k] = clip(z[k] - a[k], 0, 1);
        down[k] = clip(-z[k] - b[k], 0, 1);
    }
}

void forward(int n, const int *indptr, const int *indices, int K, int J, const double *W, const double *a,
             const double *b, const double *vp, const double *vn, const double *c, double *out)
{
    double z[64], up[64], down[64];
    for (int i = 0; i < n; i++) {
        hidden(indices + indptr[i], indptr[i + 1] - indptr[i], K, W, a, b, z, up, down);
        for (int j = 0; j < J; j++) {
            double s = c[j];
            for (int k = 0; k < K; k++) s += vp[j * K + k] * up[k] + vn[j * K + k] * down[k];
            out[(long)i * J + j] = clip(s, 0, 1);
        }
    }
}

/* G holds the AdaGrad sums for a, b, vp, vn, c in that order; GW those for W. */
double epoch(int n, const int *order, const int *indptr, const int *indices, const float *targets,
             int K, int J, double *W, double *GW, double *a, double *b, double *vp, double *vn, double *c,
             double *G, double lr, double l2, double drop, double wmax, unsigned int seed)
{
    double z[64], up[64], down[64], dz[64], err[16], total = 0;
    int *kept = malloc(sizeof(int) * 4096);
    double *Ga = G, *Gb = G + K, *Gp = G + 2 * K, *Gn = G + 2 * K + J * K, *Gc = G + 2 * K + 2 * J * K;
    state = seed;
    for (int e = 0; e < n; e++) {
        int i = order[e], m = 0;
        for (int t = indptr[i]; t < indptr[i + 1] && m < 4096; t++)
            if (drop <= 0 || rnd() >= drop) kept[m++] = indices[t];
        hidden(kept, m, K, W, a, b, z, up, down);
        for (int j = 0; j < J; j++) {
            double s = c[j];
            for (int k = 0; k < K; k++) s += vp[j * K + k] * up[k] + vn[j * K + k] * down[k];
            /* the clip is ignored for the gradient: an output stuck below 0 must still be able to rise */
            /* a target below 0 is "nobody said": that output passes no error back for this line */
            err[j] = targets[(long)i * J + j] < 0 ? 0 : clip(s, 0, 1) - targets[(long)i * J + j];
            total += err[j] * err[j];
        }
        for (int k = 0; k < K; k++) {
            double gu = 0, gd = 0, u = z[k] - a[k], v = -z[k] - b[k];
            for (int j = 0; j < J; j++) { gu += err[j] * vp[j * K + k]; gd += err[j] * vn[j * K + k]; }
            if (!(u > 0 && u < 1)) gu = 0;              /* a ramp passes no gradient where it is flat */
            if (!(v > 0 && v < 1)) gd = 0;
            dz[k] = gu - gd;
            Ga[k] += gu * gu; a[k] = clip(a[k] + lr * gu / (sqrt(Ga[k]) + 1e-8), 0, 50);
            Gb[k] += gd * gd; b[k] = clip(b[k] + lr * gd / (sqrt(Gb[k]) + 1e-8), 0, 50);
        }
        for (int j = 0; j < J; j++) {
            for (int k = 0; k < K; k++) {
                double g1 = err[j] * up[k], g2 = err[j] * down[k];
                Gp[j * K + k] += g1 * g1; vp[j * K + k] = clip(vp[j * K + k] - lr * g1 / (sqrt(Gp[j * K + k]) + 1e-8), -1.9, 1.9);
                Gn[j * K + k] += g2 * g2; vn[j * K + k] = clip(vn[j * K + k] - lr * g2 / (sqrt(Gn[j * K + k]) + 1e-8), -1.9, 1.9);
            }
            (void)Gc;   /* c stays 0: a line with no evidence must read as exactly nothing */
        }
        for (int t = 0; t < m; t++) {
            double *w = W + (long)kept[t] * K, *g = GW + (long)kept[t] * K;
            for (int k = 0; k < K; k++) {
                double gr = dz[k] + l2 * w[k];
                g[k] += gr * gr;
                w[k] = clip(w[k] - lr * gr / (sqrt(g[k]) + 1e-8), -wmax, wmax);
            }
        }
    }
    free(kept);
    return total / ((double)n * J);
}
