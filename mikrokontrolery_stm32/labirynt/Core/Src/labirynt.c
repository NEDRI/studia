/*
 * labirynt.c - gra "Labirynt"
 *
 * Sterujesz ludzikiem @ w labiryncie i zbierasz kropki (.).
 * Po labiryncie kraza stworki M - dotkniecie stworka zabiera zycie.
 * Super kulka (o) daje 1 punkt MOCY: przy nastepnym spotkaniu to Ty
 * zjadasz stworka (1 super kulka = 1 zjedzony stworek). Gdy masz moc,
 * stworki uciekaja i sa pokazane jako m.
 * Zebranie wszystkich kropek = nastepny poziom (szybsze stworki).
 *
 * Sterowanie: joystick (obie osie). Po resecie gra prosi o wychylenie
 * joysticka w gore i w prawo - dzieki temu dziala przy dowolnym obrocie
 * joysticka na plytce. Start: wychyl joystick albo B1.
 * Obraz: terminal ANSI (picocom -b 115200 /dev/ttyACM0), wysylane sa tylko zmiany.
 */
#include "labirynt.h"
#include <stdio.h>
#include <string.h>

/* ---------------- ustawienia ---------------- */
#define MW              19      /* szerokosc labiryntu (pola) */
#define MH              11      /* wysokosc labiryntu (pola) */
#define SW              (MW * 2) /* kazde pole rysujemy jako 2 znaki */

#define START_LIVES     3
#define N_ENEMIES       3

#define PLAYER_MS       150     /* co ile ms ludzik robi krok */
#define ENEMY_MS        210     /* co ile ms stworek robi krok (poziom 1) */
#define ENEMY_MS_MIN    120     /* najszybsze stworki */
#define ENEMY_SCARED_MS 300     /* uciekajace stworki sa wolniejsze */
#define ENEMY_RESPAWN_MS 3000   /* zjedzony stworek wraca po tym czasie */

#define JOY_DEADZONE    500     /* wychylenie potrzebne do ruchu */
#define JOY_SETUP_MIN   700     /* wychylenie wymagane przy ustawianiu kierunkow */

#define PTS_DOT         10
#define PTS_ORB         50
#define PTS_ENEMY       200

/* Labirynt (wlasny uklad): # sciana, . kropka, o super kulka, spacja puste.
   Pola (8..10, 6) to domek stworkow. */
static const char *const maze_src[MH] = {
  "###################",
  "#o.......#.......o#",
  "#.##.###.#.###.##.#",
  "#.................#",
  "#.##.#.#####.#.##.#",
  "#....#...#...#....#",
  "####.###   ###.####",
  "#.##...#####...##.#",
  "#o.#.#.......#.#.o#",
  "#.....#.....#.....#",
  "###################",
};

#define PLAYER_START_X  9
#define PLAYER_START_Y  9
#define HOME_Y          6
static const int8_t home_x[N_ENEMIES] = { 8, 9, 10 };

typedef struct {
  int8_t x, y;
  int8_t dx, dy;
  uint8_t active;          /* 0 = czeka w domku */
  uint32_t release_tick;   /* kiedy wyjdzie z domku */
  uint32_t last_step;
} enemy_t;

/* ---------------- stan ---------------- */
static UART_HandleTypeDef *g_uart;
static volatile uint16_t *g_joy;
static int32_t joy_c[2] = { 2048, 2048 };   /* polozenie spoczynkowe osi [VRx, VRy] */
/* Kierunki ustawiane na starcie gry (joystick moze byc obrocony na plytce):
   ktora os i w ktora strone oznacza GORE i PRAWO */
static int8_t up_axis = 1, up_sign = -1, right_axis = 0, right_sign = 1;

static char maze[MH][MW];
static int dots_left;
static int8_t px, py, pdx, pdy, want_dx, want_dy;
static enemy_t enemy[N_ENEMIES];
static uint32_t score, best, lives, power, level;
static uint32_t rng = 777;

static char screen[MH][SW];
static char shown[MH][SW];
static const char *status_text, *shown_status;
static char hud[64], shown_hud[64];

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

static int walkable(int x, int y)
{
  if (x < 0 || x >= MW || y < 0 || y >= MH) return 0;
  return maze[y][x] != '#';
}

/* Odczyt joysticka: ustawia kierunek -1/0/1 (dy > 0 = w dol); zwraca 1, gdy wychylony */
static int read_joy(int8_t *dx, int8_t *dy)
{
  int32_t v[2] = { (int32_t)g_joy[0] - joy_c[0], (int32_t)g_joy[1] - joy_c[1] };
  int32_t jx = v[right_axis] * right_sign;        /* > 0 = w prawo */
  int32_t jy = -v[up_axis] * up_sign;             /* > 0 = w dol   */
  int32_t ax = jx < 0 ? -jx : jx;
  int32_t ay = jy < 0 ? -jy : jy;
  *dx = 0; *dy = 0;
  if (ax < JOY_DEADZONE && ay < JOY_DEADZONE) return 0;
  if (ax >= ay) *dx = jx > 0 ? 1 : -1;
  else          *dy = jy > 0 ? 1 : -1;
  return 1;
}

static int any_input(void)
{
  int8_t dx, dy;
  if (read_joy(&dx, &dy)) return 1;
  return HAL_GPIO_ReadPin(B1_GPIO_Port, B1_Pin) == GPIO_PIN_RESET;
}

static void wait_release(void)
{
  while (any_input()) HAL_Delay(10);
  HAL_Delay(50);
}

static void wait_press(void)
{
  while (!any_input()) {
    rng += g_joy[0] + g_joy[1] + HAL_GetTick();
    HAL_Delay(5);
  }
}

/* ---------------- rysowanie ---------------- */
static void build_screen(void)
{
  for (int y = 0; y < MH; y++) {
    for (int x = 0; x < MW; x++) {
      char c = maze[y][x];
      char a = ' ', b = ' ';
      if (c == '#')      { a = '#'; b = '#'; }
      else if (c == '.') { a = '.'; }
      else if (c == 'o') { a = 'o'; }
      screen[y][2 * x]     = a;
      screen[y][2 * x + 1] = b;
    }
  }
  for (int i = 0; i < N_ENEMIES; i++) {
    screen[enemy[i].y][2 * enemy[i].x] = power ? 'm' : 'M';
  }
  screen[py][2 * px] = '@';

  snprintf(hud, sizeof(hud), " PUNKTY: %-6lu ZYCIA: %lu  MOC: %lu  POZIOM: %lu  REKORD: %lu",
           (unsigned long)score, (unsigned long)lives, (unsigned long)power,
           (unsigned long)level, (unsigned long)best);
}

static void redraw_all(void)
{
  send_str("\x1b[2J\x1b[?25l\x1b[H\r\n");   /* wyczysc, ukryj kursor, wiersz 1 na HUD */
  for (int y = 0; y < MH; y++) {
    send(screen[y], SW);
    send_str("\r\n");
  }
  memcpy(shown, screen, sizeof(screen));
  shown_status = NULL;
  shown_hud[0] = 0;
}

/* Wysyla tylko zmienione znaki */
static void present(void)
{
  static char out[1024];
  int n = 0;

  if (strcmp(hud, shown_hud) != 0) {
    n += snprintf(out + n, sizeof(out) - n, "\x1b[1;1H%s\x1b[K", hud);
    strcpy(shown_hud, hud);
  }
  for (int y = 0; y < MH; y++) {
    int x = 0;
    while (x < SW) {
      if (screen[y][x] == shown[y][x]) { x++; continue; }
      n += snprintf(out + n, sizeof(out) - n, "\x1b[%d;%dH", y + 2, x + 1);
      int same = 0;
      while (x < SW && same < 4) {
        if (screen[y][x] == shown[y][x]) same++; else same = 0;
        out[n++] = screen[y][x];
        shown[y][x] = screen[y][x];
        x++;
      }
      if (n > (int)sizeof(out) - 96) { send(out, (uint16_t)n); n = 0; }
    }
  }
  if (status_text != shown_status) {
    n += snprintf(out + n, sizeof(out) - n, "\x1b[%d;1H %s\x1b[K", MH + 2, status_text);
    shown_status = status_text;
  }
  if (n > 0) send(out, (uint16_t)n);
}

static void show(const char *status)
{
  status_text = status;
  build_screen();
  present();
}

/* ---------------- logika ---------------- */
static void load_maze(void)
{
  dots_left = 0;
  for (int y = 0; y < MH; y++) {
    for (int x = 0; x < MW; x++) {
      maze[y][x] = maze_src[y][x];
      if (maze[y][x] == '.' || maze[y][x] == 'o') dots_left++;
    }
  }
}

static void send_home(enemy_t *e, uint32_t delay_ms, int idx)
{
  e->x = home_x[idx];
  e->y = HOME_Y;
  e->dx = 0; e->dy = -1;
  e->active = 0;
  e->release_tick = HAL_GetTick() + delay_ms;
}

static void reset_positions(void)
{
  px = PLAYER_START_X; py = PLAYER_START_Y;
  pdx = pdy = want_dx = want_dy = 0;
  for (int i = 0; i < N_ENEMIES; i++) {
    send_home(&enemy[i], 1000 + 2000 * (uint32_t)i, i);
  }
}

static uint32_t enemy_period(void)
{
  if (power) return ENEMY_SCARED_MS;
  int32_t t = ENEMY_MS - 15 * ((int32_t)level - 1);
  return t < ENEMY_MS_MIN ? ENEMY_MS_MIN : (uint32_t)t;
}

static void enemy_step(enemy_t *e)
{
  static const int8_t dirs[4][2] = { {0,-1}, {-1,0}, {0,1}, {1,0} };
  int best_i = -1;
  int32_t best_score = 0;
  int options[4], n_opt = 0;

  for (int i = 0; i < 4; i++) {
    int8_t dx = dirs[i][0], dy = dirs[i][1];
    if (dx == -e->dx && dy == -e->dy) continue;          /* bez zawracania */
    if (!walkable(e->x + dx, e->y + dy)) continue;
    options[n_opt++] = i;
  }
  if (n_opt == 0) {                                      /* slepy zaulek: zawroc */
    e->dx = -e->dx; e->dy = -e->dy;
    if (walkable(e->x + e->dx, e->y + e->dy)) { e->x += e->dx; e->y += e->dy; }
    return;
  }

  if (rnd(100) < 25) {
    best_i = options[rnd((uint32_t)n_opt)];              /* czasem losowo */
  } else {
    for (int k = 0; k < n_opt; k++) {
      int i = options[k];
      int32_t nx = e->x + dirs[i][0], ny = e->y + dirs[i][1];
      int32_t d = (nx - px) * (nx - px) + (ny - py) * (ny - py);
      int32_t sc = power ? d : -d;                       /* moc: uciekaj, bez mocy: gon */
      if (best_i < 0 || sc > best_score) { best_i = i; best_score = sc; }
    }
  }
  e->dx = dirs[best_i][0];
  e->dy = dirs[best_i][1];
  e->x += e->dx;
  e->y += e->dy;
}

/* Sprawdza spotkania ze stworkami. Zwraca 1, jesli gracz stracil zycie. */
static int check_hits(void)
{
  for (int i = 0; i < N_ENEMIES; i++) {
    if (enemy[i].x != px || enemy[i].y != py) continue;
    if (!enemy[i].active) continue;
    if (power > 0) {
      power--;                                           /* 1 super kulka = 1 stworek */
      score += PTS_ENEMY;
      send_home(&enemy[i], ENEMY_RESPAWN_MS, i);
    } else {
      return 1;
    }
  }
  return 0;
}

static void player_step(void)
{
  if ((want_dx || want_dy) && walkable(px + want_dx, py + want_dy)) {
    pdx = want_dx; pdy = want_dy;                        /* skret, gdy tylko sie da */
  }
  if (walkable(px + pdx, py + pdy)) {
    px += pdx; py += pdy;
  }
  char *c = &maze[py][px];
  if (*c == '.') { *c = ' '; score += PTS_DOT; dots_left--; }
  else if (*c == 'o') { *c = ' '; score += PTS_ORB; power++; dots_left--; }
}

/* Jedna gra (az do utraty wszystkich zyc) */
static void play(void)
{
  score = 0; lives = START_LIVES; power = 0; level = 1;
  load_maze();
  reset_positions();
  show("Zbieraj kropki! Super kulka (o) = mozesz zjesc 1 stworka");

  uint32_t last_player = HAL_GetTick();

  for (;;) {
    uint32_t now = HAL_GetTick();
    int8_t jdx, jdy;
    if (read_joy(&jdx, &jdy)) { want_dx = jdx; want_dy = jdy; }

    int changed = 0, died = 0;

    if (now - last_player >= PLAYER_MS) {
      last_player = now;
      player_step();
      died |= check_hits();
      changed = 1;
    }

    uint32_t ep = enemy_period();
    for (int i = 0; i < N_ENEMIES; i++) {
      enemy_t *e = &enemy[i];
      if (!e->active) {
        if ((int32_t)(now - e->release_tick) >= 0) { e->active = 1; e->last_step = now; }
        continue;
      }
      if (now - e->last_step >= ep) {
        e->last_step = now;
        enemy_step(e);
        died |= check_hits();
        changed = 1;
      }
    }

    if (died) {
      lives--;
      if (score > best) best = score;
      if (lives == 0) {
        show("KONIEC GRY! Wychyl joystick lub B1, aby zagrac ponownie");
        return;
      }
      show("Zlapal Cie stworek! Uwaga...");
      HAL_Delay(1200);
      power = 0;
      reset_positions();
      show("Zbieraj kropki! Super kulka (o) = mozesz zjesc 1 stworka");
      last_player = HAL_GetTick();
      continue;
    }

    if (dots_left == 0) {
      level++;
      if (score > best) best = score;
      show("Poziom zaliczony! Stworki beda szybsze...");
      HAL_Delay(1500);
      load_maze();
      power = 0;
      reset_positions();
      show("Zbieraj kropki! Super kulka (o) = mozesz zjesc 1 stworka");
      last_player = HAL_GetTick();
      continue;
    }

    if (changed) show(status_text);
    HAL_Delay(2);
  }
}

/* ---------------- ustawianie kierunkow joysticka ---------------- */
static void measure_center(void)
{
  int32_t sx = 0, sy = 0;
  for (int i = 0; i < 32; i++) { sx += g_joy[0]; sy += g_joy[1]; HAL_Delay(3); }
  joy_c[0] = sx / 32;
  joy_c[1] = sy / 32;
}

static int raw_deflected(void)
{
  for (int a = 0; a < 2; a++) {
    int32_t d = (int32_t)g_joy[a] - joy_c[a];
    if (d > JOY_SETUP_MIN || d < -JOY_SETUP_MIN) return 1;
  }
  return 0;
}

/* Czeka na wychylenie; zwraca os (0/1) i znak (+1/-1) najwiekszego wychylenia */
static void capture_direction(int8_t *axis, int8_t *sign)
{
  while (raw_deflected()) HAL_Delay(10);       /* najpierw puszczony */
  HAL_Delay(100);
  while (!raw_deflected()) HAL_Delay(5);
  HAL_Delay(80);                               /* chwila na pelne wychylenie */
  int32_t d0 = (int32_t)g_joy[0] - joy_c[0];
  int32_t d1 = (int32_t)g_joy[1] - joy_c[1];
  int32_t a0 = d0 < 0 ? -d0 : d0, a1 = d1 < 0 ? -d1 : d1;
  if (a0 >= a1) { *axis = 0; *sign = d0 > 0 ? 1 : -1; }
  else          { *axis = 1; *sign = d1 > 0 ? 1 : -1; }
  while (raw_deflected()) HAL_Delay(10);       /* i puszczony */
}

static void setup_joystick(void)
{
  send_str("\x1b[2J\x1b[H\x1b[?25l");
  send_str(" USTAWIANIE JOYSTICKA\r\n\r\n Pusc joystick...\r\n");
  HAL_Delay(600);
  measure_center();

  for (;;) {
    send_str(" Wychyl joystick w GORE i pusc\r\n");
    capture_direction(&up_axis, &up_sign);
    send_str(" Wychyl joystick w PRAWO i pusc\r\n");
    capture_direction(&right_axis, &right_sign);
    if (up_axis != right_axis) break;
    send_str(" Gora i prawo wyszly na tej samej osi - jeszcze raz.\r\n\r\n");
  }
  send_str(" OK!\r\n");
  HAL_Delay(400);
}

void labirynt_run(UART_HandleTypeDef *uart, volatile uint16_t *joystick)
{
  g_uart = uart;
  g_joy = joystick;

  HAL_Delay(200);
  setup_joystick();

  load_maze();
  reset_positions();
  status_text = "LABIRYNT - wychyl joystick lub B1, aby zaczac";
  build_screen();
  redraw_all();
  present();

  for (;;) {
    wait_release();
    wait_press();
    wait_release();
    play();
    HAL_Delay(800);
  }
}
