/*
 * labirynt.h - gra "Labirynt": zbieraj kropki, uciekaj przed stworkami,
 * a po zjedzeniu super kulki zjedz stworka. Sterowanie joystickiem.
 */
#ifndef LABIRYNT_H
#define LABIRYNT_H

#include "main.h"

/* Uruchamia gre (funkcja nigdy nie wraca).
   uart     - UART podlaczony do terminala (picocom, 115200)
   joystick - tablica [VRx, VRy] wypelniana przez ADC + DMA */
void labirynt_run(UART_HandleTypeDef *uart, volatile uint16_t *joystick);

#endif /* LABIRYNT_H */
