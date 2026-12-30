// GB Studio's slots occupy SRAM banks 0..2. Keep two committed copies in bank 3.
// Two- and five-hole records stay at their original addresses. Only initials carry over.
enum { RANK_COUNT = 5, INITIALS_COUNT = 3, SCORE_BANK = 3, SCORE_TAG = 0xc5, COURSE_SAVE_VERSION = 4 };
typedef struct {
    uint16_t total;
    char name[INITIALS_COUNT];
} record_t;
typedef struct {
    uint8_t tag, version, generation;
    record_t records[RANK_COUNT];
    char last_name[INITIALS_COUNT];
} record_save_t;
static volatile record_save_t * const two_hole = (volatile record_save_t *)0xa040;
static volatile record_save_t * const five_hole = (volatile record_save_t *)0xa100;
static volatile record_save_t * const saves = (volatile record_save_t *)0xa200;
static record_t records[RANK_COUNT];
static char initials[INITIALS_COUNT];
static uint8_t save_slot, generation, rank;

static uint8_t latest_slot(const volatile record_save_t *slots, uint8_t version) {
    uint8_t a = slots[0].tag == SCORE_TAG && slots[0].version == version;
    uint8_t b = slots[1].tag == SCORE_TAG && slots[1].version == version;
    if (!a && !b) return 2;
    return b && (!a || (uint8_t)(slots[1].generation - slots[0].generation) == 1);
}

static void load_records(uint16_t total) {
    uint8_t previous_bank = _current_ram_bank;
    SWITCH_RAM_BANK(SCORE_BANK, RAM_BANKS_ONLY);
    save_slot = latest_slot(saves, COURSE_SAVE_VERSION);
    if (save_slot < 2) {
        generation = saves[save_slot].generation;
        for (uint8_t i = 0; i < RANK_COUNT; ++i) records[i] = saves[save_slot].records[i];
        for (uint8_t j = 0; j < INITIALS_COUNT; ++j) initials[j] = saves[save_slot].last_name[j];
    } else {
        const volatile record_save_t *legacy = five_hole;
        uint8_t old = latest_slot(legacy, 3);
        if (old == 2) {
            legacy = two_hole;
            old = latest_slot(legacy, 2);
        }
        memset(records, 0, sizeof(records));
        memcpy(initials, "AAA", INITIALS_COUNT);
        if (old < 2) for (uint8_t j = 0; j < INITIALS_COUNT; ++j)
            initials[j] = legacy[old].last_name[j];
        generation = 255;
    }
    SWITCH_RAM_BANK(previous_bank, RAM_BANKS_AND_FLAGS);
    // Earlier rounds keep their position on ties.
    for (rank = 0; rank < RANK_COUNT && records[rank].total && records[rank].total <= total; ++rank) {}
}

static void save_record(uint16_t total) {
    for (uint8_t i = RANK_COUNT - 1; i > rank; --i) records[i] = records[i - 1];
    records[rank].total = total;
    memcpy(records[rank].name, initials, INITIALS_COUNT);
    uint8_t previous_bank = _current_ram_bank;
    SWITCH_RAM_BANK(SCORE_BANK, RAM_BANKS_ONLY);
    save_slot = save_slot == 0 ? 1 : 0;
    volatile record_save_t *next = &saves[save_slot];
    next->tag = 0;
    next->version = COURSE_SAVE_VERSION;
    next->generation = ++generation;
    for (uint8_t i = 0; i < RANK_COUNT; ++i) next->records[i] = records[i];
    for (uint8_t j = 0; j < INITIALS_COUNT; ++j) next->last_name[j] = initials[j];
    next->tag = SCORE_TAG;
    SWITCH_RAM_BANK(previous_bank, RAM_BANKS_AND_FLAGS);
}
