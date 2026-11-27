/*
 * gra.h - "Skaczaca kaczka": gra zrecznosciowa w terminalu (UART), sterowana joystickiem
 */
#ifndef GRA_H
#define GRA_H

#include "main.h"

/* Uruchamia gre (funkcja nigdy nie wraca).
   uart     - UART podlaczony do terminala (picocom, 115200)
   joystick - tablica [VRx, VRy] wypelniana przez ADC + DMA */
void gra_run(UART_HandleTypeDef *uart, volatile uint16_t *joystick);

#endif /* GRA_H */
