#pragma once
enum { INTC_USB };
#define GINT_CALL(f) f
static inline void intc_handler_function(int, void (*)(void)) {}
static inline void intc_priority(int, int) {}
