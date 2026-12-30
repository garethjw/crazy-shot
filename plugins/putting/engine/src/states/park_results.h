#ifndef PARK_RESULTS_H
#define PARK_RESULTS_H

#include <gb/gb.h>
enum { COURSE_HOLES = 9 };
typedef struct { uint16_t strokes; uint8_t par; } hole_score_t;
void park_results_open(const hole_score_t *scorecard, uint16_t total) BANKED;
uint8_t park_results_update(void) BANKED;

#endif
