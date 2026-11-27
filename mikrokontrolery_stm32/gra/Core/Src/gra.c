/*
 * gra.c - "Skaczaca kaczka"
 *
 * Kaczka biegnie w prawo, a z prawej strony nadjezdzaja przeszkody (#).
 * Wychyl joystick w gore albo w dol (os Y, VRy) albo wcisnij niebieski
 * przycisk B1, zeby skoczyc. Im dluzej grasz, tym szybciej jedzie plansza.
 *
 * Obraz jest rysowany w terminalu (picocom -b 115200 /dev/ttyACM0)
 * za pomoca kodow sterujacych ANSI. Po pierwszym narysowaniu wysylane sa
 * tylko zmienione znaki, wiec obraz nadaza za joystickiem.
 */
#include "gra.h"
#include <stdio.h>
#include <string.h>

/* ---------------- ustawienia gry ---------------- */
#define W              48     /* szerokosc planszy (kolumny) */
#define H              10     /* wysokosc planszy (wiersze), ostatni wiersz = ziemia */
#define GROUND         (H - 1)

#define PLAYER_X       4      /* kolumna, w ktorej stoi kaczka */
#define SPRITE_W       4
#define SPRITE_H       3

#define JUMP_SPEED     6      /* predkosc poczatkowa skoku (w 1/4 wiersza na klatke) */
#define GRAVITY        1      /* o ile maleje predkosc w kazdej klatce */

#define MAX_OBST       6
#define FRAME_MS_START 48     /* czas klatki na poczatku (ms) - mniej = szybciej */
#define FRAME_MS_MIN   25     /* najszybsze tempo */
#define JUMP_BUFFER_MS 150    /* skok wcisniety tuz przed ladowaniem zostanie wykonany po ladowaniu */

#define JOY_DEADZONE   800    /* tyle trzeba wychylic joystick od polozenia spoczynkowego, zeby skoczyc */

/* Kaczka: 3 wiersze po 4 znaki, spacja = przezroczyste */
static const char *const duck[SPRITE_H] = {
  " __ ",
  "(o >",
  "/__\\",
};

typedef struct {
  int16_t x;      /* kolumna lewej krawedzi */
  uint8_t w;      /* szerokosc 1..3 */
  uint8_t h;      /* wysokosc 1..2 */
  uint8_t used;
} obstacle_t;

/* ---------------- stan gry ---------------- */
static UART_HandleTypeDef *g_uart;
static volatile uint16_t *g_joy;

static char screen[H][W];
static char shown[H][W];      /* to, co jest teraz w terminalu - wysylamy tylko roznice */
static const char *shown_status;
static uint32_t shown_score = 0xFFFFFFFF, shown_best = 0xFFFFFFFF;
static uint32_t jump_req_tick; /* kiedy ostatnio wykryto wychylenie joysticka */
static uint8_t jump_req;       /* zapamietane zadanie skoku */
static obstacle_t obst[MAX_OBST];
static int32_t jump_y;        /* wysokosc nad ziemia w 1/4 wiersza */
static int32_t jump_v;        /* predkosc pionowa */
static uint32_t score;
static uint32_t best;
static int32_t next_spawn;    /* ile kolumn do nastepnej przeszkody */
static uint32_t rng = 12345;
static int32_t joy_center = 2048;   /* polozenie spoczynkowe osi Y, mierzone na starcie */

/* ---------------- pomocnicze ---------------- */
static uint32_t rnd(uint32_t n)
{
  rng = rng * 1103515245u + 12345u;
  return (rng >> 16) % n;
}

static void send(const char *s, uint16_t len)
{
  HAL_UART_Transmit(g_uart, (uint8_t *)s, len, HAL_MAX_DELAY);
}

static void send_str(const char *s)
{
  send(s, (uint16_t)strlen(s));
}

/* Czy gracz chce skoczyc: wychylony joystick w osi Y albo wcisniety B1 */
static int jump_pressed(void)
{
  int32_t dy = (int32_t)g_joy[1] - joy_center;
  if (dy > JOY_DEADZONE || dy < -JOY_DEADZONE) return 1;
  if (HAL_GPIO_ReadPin(B1_GPIO_Port, B1_Pin) == GPIO_PIN_RESET) return 1;
  return 0;
}

static void wait_release(void)
{
  while (jump_pressed()) HAL_Delay(10);
  HAL_Delay(50);
}

static void wait_press(void)
{
  while (!jump_pressed()) {
    rng += g_joy[0] + g_joy[1] + HAL_GetTick();   /* losowosc z szumu ADC */
    HAL_Delay(5);
  }
}

/* ---------------- rysowanie ---------------- */
static void clear_screen_buf(void)
{
  memset(screen, ' ', sizeof(screen));
  for (int x = 0; x < W; x++) {
    screen[GROUND][x] = '=';
  }
}

static void draw_obstacles(void)
{
  for (int i = 0; i < MAX_OBST; i++) {
    if (!obst[i].used) continue;
    for (int dx = 0; dx < obst[i].w; dx++) {
      int x = obst[i].x + dx;
      if (x < 0 || x >= W) continue;
      for (int dy = 1; dy <= obst[i].h; dy++) {
        screen[GROUND - dy][x] = '#';
      }
    }
  }
}

/* Rysuje kaczke; zwraca 1, jesli zachodzi na przeszkode (zderzenie) */
static int draw_duck(void)
{
  int hit = 0;
  int bottom = GROUND - 1 - (int)(jump_y / 4);   /* wiersz stop kaczki */
  for (int r = 0; r < SPRITE_H; r++) {
    int y = bottom - (SPRITE_H - 1) + r;
    if (y < 0) continue;
    for (int c = 0; c < SPRITE_W; c++) {
      char ch = duck[r][c];
      if (ch == ' ') continue;
      if (screen[y][PLAYER_X + c] == '#') hit = 1;
      screen[y][PLAYER_X + c] = hit ? 'X' : ch;
    }
  }
  return hit;
}

/* Pelne narysowanie ekranu (na starcie): wiersz 1 = punkty, potem plansza w ramce */
static void redraw_all(void)
{
  send_str("\x1b[2J\x1b[?25l\x1b[H\r\n");   /* wyczysc ekran, ukryj kursor, zostaw wiersz na punkty */
  char line[W + 4];
  for (int y = 0; y < H; y++) {
    line[0] = '|';
    memcpy(line + 1, screen[y], W);
    line[W + 1] = '|';
    line[W + 2] = '\r';
    line[W + 3] = '\n';
    send(line, W + 4);
  }
  memcpy(shown, screen, sizeof(screen));
  shown_status = NULL;
  shown_score = shown_best = 0xFFFFFFFF;
}

/* Wysyla do terminala tylko to, co sie zmienilo od poprzedniej klatki.
   Dzieki temu klatka ma kilkadziesiat bajtow zamiast ~600 i nie ma opoznienia. */
static void present(const char *status)
{
  static char out[1024];
  int n = 0;

  if (score != shown_score || best != shown_best) {
    n += snprintf(out + n, sizeof(out) - n, "\x1b[1;1H PUNKTY: %-6lu  REKORD: %-6lu",
                  (unsigned long)score, (unsigned long)best);
    shown_score = score;
    shown_best = best;
  }

  for (int y = 0; y < H; y++) {
    int x = 0;
    while (x < W) {
      if (screen[y][x] == shown[y][x]) { x++; continue; }
      /* poczatek zmienionego fragmentu: ustaw kursor (wiersz y+2, kolumna x+2 - za ramka) */
      n += snprintf(out + n, sizeof(out) - n, "\x1b[%d;%dH", y + 2, x + 2);
      int same = 0;
      while (x < W && same < 4) {           /* krotkie niezmienione przerwy wysylamy, zamiast skakac kursorem */
        if (screen[y][x] == shown[y][x]) same++; else same = 0;
        out[n++] = screen[y][x];
        shown[y][x] = screen[y][x];
        x++;
      }
      if (n > (int)sizeof(out) - 64) { send(out, (uint16_t)n); n = 0; }
    }
  }

  if (status != shown_status) {
    n += snprintf(out + n, sizeof(out) - n, "\x1b[%d;1H %s\x1b[K", H + 2, status);
    shown_status = status;
  }

  if (n > 0) send(out, (uint16_t)n);
}

/* Sprawdza joystick; zapamietuje zadanie skoku (bufor), zeby zaden ruch nie przepadl */
static void poll_input(void)
{
  if (jump_pressed()) {
    jump_req = 1;
    jump_req_tick = HAL_GetTick();
  } else if (jump_req && HAL_GetTick() - jump_req_tick > JUMP_BUFFER_MS) {
    jump_req = 0;
  }
}

/* ---------------- logika ---------------- */
static void spawn_obstacle(void)
{
  for (int i = 0; i < MAX_OBST; i++) {
    if (!obst[i].used) {
      obst[i].used = 1;
      obst[i].x = W;
      obst[i].w = (uint8_t)(1 + rnd(3));
      obst[i].h = (uint8_t)(1 + rnd(2));
      return;
    }
  }
}

static void reset_game(void)
{
  memset(obst, 0, sizeof(obst));
  jump_y = 0;
  jump_v = 0;
  jump_req = 0;
  score = 0;
  next_spawn = 20;
}

/* Jedna rozgrywka; wraca po zderzeniu */
static void play(void)
{
  reset_game();
  uint32_t frame_start = HAL_GetTick();

  for (;;) {
    /* skok tylko z ziemi */
    poll_input();
    if (jump_y == 0 && jump_v == 0 && jump_req) {
      jump_v = JUMP_SPEED;
      jump_req = 0;
    }
    if (jump_v != 0 || jump_y > 0) {
      jump_y += jump_v;
      jump_v -= GRAVITY;
      if (jump_y <= 0) { jump_y = 0; jump_v = 0; }
    }

    /* przesuniecie przeszkod */
    for (int i = 0; i < MAX_OBST; i++) {
      if (!obst[i].used) continue;
      obst[i].x--;
      if (obst[i].x + obst[i].w < 0) obst[i].used = 0;
    }
    if (--next_spawn <= 0) {
      spawn_obstacle();
      int32_t min_gap = 16 - (int32_t)(score / 300);   /* z czasem przeszkody gesciej */
      if (min_gap < 11) min_gap = 11;
      next_spawn = min_gap + (int32_t)rnd(18);
    }

    score++;

    clear_screen_buf();
    draw_obstacles();
    int hit = draw_duck();

    if (hit) {
      if (score > best) best = score;
      present("KONIEC! Wychyl joystick (os Y) lub B1, aby zagrac ponownie");
      return;
    }
    present("Skok: joystick gora/dol (os Y) albo niebieski przycisk B1");

    /* tempo: z czasem coraz szybciej */
    uint32_t frame_ms = FRAME_MS_START - score / 40;
    if (frame_ms < FRAME_MS_MIN) frame_ms = FRAME_MS_MIN;
    while (HAL_GetTick() - frame_start < frame_ms) {
      poll_input();                          /* joystick sprawdzany caly czas, nie tylko raz na klatke */
    }
    frame_start = HAL_GetTick();
  }
}

void gra_run(UART_HandleTypeDef *uart, volatile uint16_t *joystick)
{
  g_uart = uart;
  g_joy = joystick;

  HAL_Delay(200);   /* pierwsze pomiary ADC */

  /* Kalibracja: srednia z 32 odczytow, gdy joystick jest puszczony */
  int32_t sum = 0;
  for (int i = 0; i < 32; i++) { sum += g_joy[1]; HAL_Delay(2); }
  joy_center = sum / 32;

  reset_game();
  clear_screen_buf();
  draw_duck();
  redraw_all();
  present("SKACZACA KACZKA - wychyl joystick (os Y) lub B1, aby zaczac");

  for (;;) {
    wait_release();
    wait_press();
    wait_release();
    play();
    HAL_Delay(800);   /* zeby przypadkiem nie zaczac od razu nowej gry */
  }
}
