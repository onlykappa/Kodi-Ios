// r79: a downloaded subtitle file (.srt or .vtt) served to a TV as WebVTT segments (owner, 2026-12-05: "when I press download and
// apply it should work for AirPlay"). Cue times are the file's own media times, the same as the embedded tracks' WebVTT.
#ifndef KR_EXTSUB_H
#define KR_EXTSUB_H
// Parses the file (at most 4 MB) and replaces any earlier one. 0 when at least one cue was read.
int kr_extsub_load(const char *path);
void kr_extsub_clear(void);
int kr_extsub_count(void);
// True for a file name this module reads (.srt, .vtt; any letter case).
int kr_extsub_supported(const char *path);
// The WebVTT text (with the time-map header) of the cues overlapping [start,end): malloc'd, *len bytes. 0 on success.
int kr_extsub_segment(double start, double end, char **out, int *len);
// Parses text in memory (tests): replaces any earlier cues.
int kr_extsub_parse(const char *text, int len);
#endif
