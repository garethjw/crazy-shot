#pragma bank 255

#include "closing_rails.h"
#include <stdint.h>

#define Q(v) ((int16_t)((v) * 128))

// These outlines can have several playable spans on one scanline. Test the
// swept centre against finite segments, in perimeter order for joint ties.
// Q7 endpoint distances are only evaluated inside the two-pixel bounding box.
static uint8_t near_tip(int16_t dx, int16_t dy) {
    if (dx <= -256 || dx >= 256 || dy <= -256 || dy >= 256) return FALSE;
    uint16_t xx = (uint16_t)dx * (uint16_t)dx;
    uint16_t yy = (uint16_t)dy * (uint16_t)dy;
    return !xx || yy <= UINT16_MAX - xx;
}

// Slope is ±1 except for the short 4:5 bevel at the head of the bridge.
static uint8_t near_bevel(int16_t dx, int16_t dy, uint8_t width, uint8_t tangent) {
    if (tangent == 135) dy = -dy;
    if (tangent == 51) {
        int16_t along = 4*dx + 5*dy;
        if (along < 0) return near_tip(dx, dy);
        if (along > Q(82)) return near_tip(dx-Q(8), dy-Q(10));
        int16_t across = 5*dx - 4*dy;
        return across > -1640 && across < 1640; // 256 * sqrt(41)
    }
    if (dx + dy < 0) return near_tip(dx, dy);
    if (dx + dy > 2*Q(width)) return near_tip(dx-Q(width), dy-Q(width));
    return dx-dy > -363 && dx-dy < 363; // 256 * sqrt(2)
}

#define IN_SPAN(v, lo, hi) ((v) > Q((lo)-2) && (v) < Q((hi)+2))
#define FLAT(v, lo, hi, offset) \
    ((v) < Q(lo) ? near_tip((v)-Q(lo), offset) : (v) <= Q(hi) || near_tip((v)-Q(hi), offset))
#define H(y0, x0, x1) if (IN_SPAN(y,y0,y0) && FLAT(x,x0,x1,y-Q(y0))) return 0
#define V(x0, y0, y1) if (IN_SPAN(x,x0,x0) && FLAT(y,y0,y1,x-Q(x0))) return 90
#define BEVEL(x0, y0, x1, y1, t) \
    if (IN_SPAN(x,x0,x1) && IN_SPAN(y,(t)==135 ? y1 : y0,(t)==135 ? y0 : y1) && \
        near_bevel(x-Q(x0),y-Q(y0),(x1)-(x0),t)) return t

uint8_t closing_face(uint8_t hole_index, int16_t x, int16_t y) BANKED {
    switch (hole_index) {
    case BOATHOUSE:
        H(29, 30, 101);
        BEVEL(101, 29, 118, 46, 45);
        V(118, 46, 57);
        H(57, 89, 118);
        BEVEL(70, 76, 89, 57, 135);
        V(70, 76, 95);
        BEVEL(70, 95, 79, 104, 45);
        H(104, 79, 118);
        V(118, 104, 133);
        H(133, 30, 118);
        V(30, 29, 133);
        break;
    case TWIN_FALLS:
        H(29, 15, 79);
        BEVEL(79, 29, 87, 39, 51);
        BEVEL(68, 58, 87, 39, 135);
        BEVEL(68, 58, 104, 94, 45);
        H(94, 104, 143);
        V(143, 94, 132);
        H(132, 56, 143);
        V(56, 108, 132);
        H(108, 56, 88);
        BEVEL(40, 60, 88, 108, 45);
        H(60, 15, 40);
        V(15, 29, 60);
        break;
    case SUNDIAL:
        BEVEL(18, 73, 60, 31, 135);
        H(31, 60, 129);
        BEVEL(129, 31, 144, 46, 45);
        V(144, 46, 94);
        BEVEL(105, 133, 144, 94, 135);
        H(133, 32, 105);
        BEVEL(18, 119, 32, 133, 45);
        V(18, 73, 119);
        BEVEL(59, 78, 76, 61, 135);
        BEVEL(76, 61, 93, 78, 45);
        BEVEL(76, 95, 93, 78, 135);
        BEVEL(59, 78, 76, 95, 45);
        break;
    case CASTLE_GATES:
        H(29, 40, 122);
        V(122, 29, 99);
        H(99, 122, 145);
        V(145, 99, 132);
        H(132, 15, 145);
        V(15, 99, 132);
        H(99, 15, 40);
        V(40, 29, 99);
        H(62, 61, 97);
        V(97, 62, 93);
        BEVEL(86, 104, 97, 93, 135);
        H(104, 72, 86);
        BEVEL(61, 93, 72, 104, 45);
        V(61, 62, 93);
        break;
    }
    return NO_RAIL;
}
