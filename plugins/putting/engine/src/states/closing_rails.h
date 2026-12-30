#ifndef CLOSING_RAILS_H
#define CLOSING_RAILS_H

#include <gb/gb.h>
enum { NO_RAIL = 255 };
enum { MILL, AQUEDUCT, ORCHARD, STATION, BANDSTAND, BOATHOUSE, TWIN_FALLS, SUNDIAL, CASTLE_GATES };
uint8_t closing_face(uint8_t hole_index, int16_t x, int16_t y) BANKED;

#endif
