// See kr_extsub.h.
#include "kr_extsub.h"
#include <ctype.h>
#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>

#define MAX_FILE (4 * 1024 * 1024)
#define MAX_CUES 20000
#define VTT_HEADER "WEBVTT\nX-TIMESTAMP-MAP=MPEGTS:0,LOCAL:00:00:00.000\n\n"   // the same time map as gm_stream.h's GM_VTT_HEADER

typedef struct { double start, end; char *text; } cue;
static struct { pthread_mutex_t lock; cue *cues; int n; } X = { PTHREAD_MUTEX_INITIALIZER, NULL, 0 };

static void drop(void) {
    for (int i = 0; i < X.n; i++) free(X.cues[i].text);
    free(X.cues); X.cues = NULL; X.n = 0;
}

void kr_extsub_clear(void) { pthread_mutex_lock(&X.lock); drop(); pthread_mutex_unlock(&X.lock); }
int kr_extsub_count(void) { pthread_mutex_lock(&X.lock); int n = X.n; pthread_mutex_unlock(&X.lock); return n; }

int kr_extsub_supported(const char *path) {
    const char *dot = path ? strrchr(path, '.') : NULL;
    return dot && (!strcasecmp(dot, ".srt") || !strcasecmp(dot, ".vtt"));
}

// "00:01:02,345", "00:01:02.345" or "01:02.345" -> seconds, or -1.
static double stamp(const char *s, const char **end) {
    int a = 0, b = 0, c = 0, n = 0;
    double ms = 0;
    while (*s == ' ' || *s == '\t') s++;
    if (sscanf(s, "%d:%d:%d%n", &a, &b, &c, &n) == 3) { /* h:m:s */ }
    else if (sscanf(s, "%d:%d%n", &b, &c, &n) == 2) a = 0;
    else return -1;
    s += n;
    if (*s == ',' || *s == '.') {
        s++;
        double scale = 100;
        while (isdigit((unsigned char)*s)) { ms += (*s - '0') * scale; scale /= 10; s++; }
    }
    if (end) *end = s;
    return a * 3600.0 + b * 60.0 + c + ms / 1000.0;
}

// Drops <i>-style tags and {\an8}-style overrides; keeps the text and its line breaks.
static void clean(char *t) {
    char *w = t;
    for (const char *r = t; *r; r++) {
        if (*r == '<') { while (*r && *r != '>') r++; if (!*r) break; continue; }
        if (*r == '{') { const char *q = strchr(r, '}'); if (q) { r = q; continue; } }
        *w++ = *r;
    }
    *w = 0;
    while (w > t && (w[-1] == '\n' || w[-1] == ' ')) *--w = 0;
}

int kr_extsub_parse(const char *text, int len) {
    pthread_mutex_lock(&X.lock);
    drop();
    int cap = 0;
    const char *p = text, *stop = text + len;
    if (len >= 3 && !memcmp(p, "\xEF\xBB\xBF", 3)) p += 3;
    while (p < stop && X.n < MAX_CUES) {
        const char *eol = memchr(p, '\n', (size_t)(stop - p));
        const char *next = eol ? eol + 1 : stop;
        if (!eol) eol = stop;
        const char *arrow = NULL;
        for (const char *q = p; q + 3 <= eol; q++) if (!memcmp(q, "-->", 3)) { arrow = q; break; }
        if (!arrow) { p = next; continue; }
        char line[160];
        size_t n = (size_t)(eol - p) < sizeof line - 1 ? (size_t)(eol - p) : sizeof line - 1;
        memcpy(line, p, n); line[n] = 0;
        char *a = strstr(line, "-->");
        double from = stamp(line, NULL), to = a ? stamp(a + 3, NULL) : -1;
        p = next;
        if (from < 0 || to < 0 || to < from) continue;
        // The text: the lines up to the next blank one.
        const char *t0 = p;
        while (p < stop) {
            const char *e = memchr(p, '\n', (size_t)(stop - p));
            const char *line_end = e ? e : stop;
            const char *trim = line_end;
            if (trim > p && trim[-1] == '\r') trim--;
            if (trim == p) { p = e ? e + 1 : stop; break; }
            p = e ? e + 1 : stop;
        }
        size_t tl = (size_t)(p - t0);
        char *text_copy = malloc(tl + 1);
        if (!text_copy) break;
        size_t w = 0;
        for (size_t i = 0; i < tl; i++) if (t0[i] != '\r') text_copy[w++] = t0[i];
        text_copy[w] = 0;
        clean(text_copy);
        if (!*text_copy) { free(text_copy); continue; }
        if (X.n == cap) {
            cap = cap ? cap * 2 : 256;
            cue *g = realloc(X.cues, sizeof *g * (size_t)cap);
            if (!g) { free(text_copy); break; }
            X.cues = g;
        }
        X.cues[X.n++] = (cue){ from, to, text_copy };
    }
    // Sorted by start; each cue ends where the next one starts, so a new line replaces the old one instead of stacking above it.
    for (int i = 1; i < X.n; i++) {
        cue c = X.cues[i];
        int j = i - 1;
        while (j >= 0 && X.cues[j].start > c.start) { X.cues[j + 1] = X.cues[j]; j--; }
        X.cues[j + 1] = c;
    }
    for (int i = 0; i + 1 < X.n; i++)
        if (X.cues[i + 1].start > X.cues[i].start + 0.05 && X.cues[i].end > X.cues[i + 1].start) X.cues[i].end = X.cues[i + 1].start;
    int count = X.n;
    pthread_mutex_unlock(&X.lock);
    return count > 0 ? 0 : -1;
}

int kr_extsub_load(const char *path) {
    if (!kr_extsub_supported(path)) return -1;
    FILE *f = fopen(path, "rb");
    if (!f) return -1;
    char *data = malloc(MAX_FILE + 1);
    if (!data) { fclose(f); return -1; }
    size_t n = fread(data, 1, MAX_FILE, f);
    fclose(f);
    int r = n > 0 ? kr_extsub_parse(data, (int)n) : -1;
    free(data);
    return r;
}

static void put_time(char *out, double t) {
    if (t < 0) t = 0;
    long ms = (long)(t * 1000.0 + 0.5);
    int h = (int)(ms / 3600000); ms -= (long)h * 3600000;
    int m = (int)(ms / 60000); ms -= (long)m * 60000;
    int s = (int)(ms / 1000); ms -= (long)s * 1000;
    sprintf(out, "%02d:%02d:%02d.%03d", h, m, s, (int)ms);
}

int kr_extsub_segment(double start, double end, char **out, int *len) {
    if (!out || !len) return -1;
    pthread_mutex_lock(&X.lock);
    size_t need = sizeof VTT_HEADER + 1;
    for (int i = 0; i < X.n; i++)
        if (X.cues[i].start < end && X.cues[i].end > start) need += strlen(X.cues[i].text) + 40;
    char *b = malloc(need);
    if (!b) { pthread_mutex_unlock(&X.lock); return -1; }
    size_t w = (size_t)sprintf(b, "%s", VTT_HEADER);
    for (int i = 0; i < X.n; i++) {
        const cue *c = &X.cues[i];
        if (!(c->start < end && c->end > start)) continue;
        char a[16], z[16];
        put_time(a, c->start); put_time(z, c->end);
        w += (size_t)sprintf(b + w, "%s --> %s\n%s\n\n", a, z, c->text);
    }
    pthread_mutex_unlock(&X.lock);
    *out = b; *len = (int)w;
    return 0;
}
