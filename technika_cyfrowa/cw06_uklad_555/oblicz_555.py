"""Ćw. 6 – NE555 jako generator astabilny: obliczenia i symulacja.

Uruchomienie:  python3 oblicz_555.py
Wynik:         wyniki_555.md, schematy/przebiegi_555.png

Wzory z instrukcji:
    f = 1.44 / ((Ra + 2Rb) C)          D = (Ra + Rb) / (Ra + 2Rb)
Pochodzą z czasów ładowania i rozładowania C między 1/3 Vcc a 2/3 Vcc:
    tH = ln2 (Ra + Rb) C   (ładowanie przez Ra + Rb, wyjście = 1)
    tL = ln2 Rb C          (rozładowanie przez Rb i tranzystor DISCH, wyjście = 0)
    T  = tH + tL = ln2 (Ra + 2Rb) C,   1/ln2 ≈ 1.44

Symulacja odtwarza schemat blokowy z instrukcji: dzielnik 3 x 5 kΩ (progi
1/3 i 2/3 Vcc), dwa komparatory, przerzutnik SR i tranzystor rozładowujący.
Napięcie na C liczone jest dokładnie (rozwiązanie równania RC między
przełączeniami), więc wynik nie zależy od kroku całkowania.

ZESTAWY ELEMENTÓW: wpisz w ZESTAWY wartości użyte na zajęciach.
"""
from math import log, exp
from pathlib import Path

VCC = 5.0
ZESTAWY = [  # (Ra [Ω], Rb [Ω], C [F])
    (1e3, 10e3, 10e-6),
    (10e3, 10e3, 10e-6),
    (1e3, 4.7e3, 100e-9),
    (2.2e3, 22e3, 1e-6),
]
TU = Path(__file__).resolve().parent


def wzory(ra, rb, c):
    f = 1.44 / ((ra + 2 * rb) * c)
    d = (ra + rb) / (ra + 2 * rb)
    th = log(2) * (ra + rb) * c
    tl = log(2) * rb * c
    return f, d, th, tl


def symuluj(ra, rb, c, okresy=4):
    """Symulacja zdarzeniowa 555. Zwraca listy (t, Vc, Vout) i zmierzone tH, tL
    z ustalonego cyklu (pierwsze ładowanie od 0 V jest dłuższe i pomijane)."""
    gora, dol = 2 / 3 * VCC, 1 / 3 * VCC          # progi z dzielnika 3 x 5 kΩ
    t, vc, q = 0.0, 0.0, 1                        # start: C rozładowany, TRIG < 1/3 Vcc -> S = 1
    ts, vs, outs, zmiany = [0.0], [0.0], [VCC], []
    while len(zmiany) < 2 * okresy + 1:
        if q:   # ładowanie przez Ra+Rb do Vcc aż do 2/3 Vcc (komparator B -> R)
            tau, v_inf, cel = (ra + rb) * c, VCC, gora
        else:   # rozładowanie przez Rb do 0 V aż do 1/3 Vcc (komparator C -> S)
            tau, v_inf, cel = rb * c, 0.0, dol
        dt = tau * log((vc - v_inf) / (cel - v_inf))
        for k in range(1, 41):                    # punkty krzywej do wykresu
            tt = dt * k / 40
            ts.append(t + tt)
            vs.append(v_inf + (vc - v_inf) * exp(-tt / tau))
            outs.append(VCC * q)
        t += dt
        vc = cel
        q = 1 - q
        zmiany.append(t)
        ts.append(t); vs.append(vc); outs.append(VCC * q)
    th = zmiany[-2] - zmiany[-3] if q == 1 else zmiany[-1] - zmiany[-2]
    tl = zmiany[-1] - zmiany[-2] if q == 1 else zmiany[-2] - zmiany[-3]
    return ts, vs, outs, th, tl


def jednostka(x, j):
    for mn, p in ((1e-9, 'n'), (1e-6, 'µ'), (1e-3, 'm'), (1, ''), (1e3, 'k')):
        if abs(x) < mn * 999.5:
            return f'{x / mn:.4g} {p}{j}'
    return f'{x:.4g} {j}'


def main():
    wiersze, sym = [], []
    for ra, rb, c in ZESTAWY:
        f, d, th, tl = wzory(ra, rb, c)
        _, _, _, th_s, tl_s = symuluj(ra, rb, c)
        f_s, d_s = 1 / (th_s + tl_s), th_s / (th_s + tl_s)
        wiersze.append((ra, rb, c, f, d, th, tl))
        sym.append((f_s, d_s, th_s, tl_s))

    md = ['# Wyniki – NE555 jako generator astabilny\n',
          f'Vcc = {VCC:g} V. Wartości teoretyczne ze wzorów z instrukcji, '
          'symulacja według schematu blokowego 555 (progi 1/3 i 2/3 Vcc).\n',
          '## Obliczenia i symulacja\n',
          '| Lp. | Ra | Rb | C | f wzór | D wzór | tH = 0,693(Ra+Rb)C | tL = 0,693·Rb·C | f symulacja | D symulacja | różnica f |',
          '|---|---|---|---|---|---|---|---|---|---|---|']
    for i, ((ra, rb, c, f, d, th, tl), (f_s, d_s, _, _)) in enumerate(zip(wiersze, sym), 1):
        md.append(f'| {i} | {jednostka(ra, "Ω")} | {jednostka(rb, "Ω")} | {jednostka(c, "F")} | '
                  f'{jednostka(f, "Hz")} | {100 * d:.1f} % | {jednostka(th, "s")} | {jednostka(tl, "s")} | '
                  f'{jednostka(f_s, "Hz")} | {100 * d_s:.1f} % | {100 * (f - f_s) / f_s:+.2f} % |')
    md += ['',
           'Wzór daje częstotliwość niższą o ok. 0,2 % od symulacji. Różnica wynika tylko z zaokrąglenia '
           '1/ln 2 = 1,4427 do 1,44 we wzorze z instrukcji.',
           '',
           '## Pomiary (do uzupełnienia na zajęciach)',
           '',
           'Odczyt z oscyloskopu na pinie 3: okres T, czas stanu wysokiego tH. '
           'f = 1/T, D = tH/T, błąd względny δ = (pomiar − wzór)/wzór · 100 %.',
           '',
           '| Lp. | Ra | Rb | C | T zmierzone | tH zmierzone | f = 1/T | D = tH/T | f wzór | δf | D wzór | δD |',
           '|---|---|---|---|---|---|---|---|---|---|---|---|']
    for i, (ra, rb, c, f, d, _, _) in enumerate(wiersze, 1):
        md.append(f'| {i} | {jednostka(ra, "Ω")} | {jednostka(rb, "Ω")} | {jednostka(c, "F")} | '
                  f' |  |  |  | {jednostka(f, "Hz")} |  | {100 * d:.1f} % |  |')
    (TU / 'wyniki_555.md').write_text('\n'.join(md) + '\n', encoding='utf-8')

    # wykres dla zestawu 1
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    ra, rb, c = ZESTAWY[0]
    ts, vs, outs, th_s, tl_s = symuluj(ra, rb, c, okresy=4)
    ms = [x * 1e3 for x in ts]
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(9, 5.5), sharex=True)
    a1.plot(ms, vs, lw=1.6)
    for v, et in ((2 / 3 * VCC, '2/3 Vcc'), (1 / 3 * VCC, '1/3 Vcc')):
        a1.axhline(v, ls='--', lw=1, color='gray')
        a1.text(ms[-1], v, ' ' + et, va='center', fontsize=9)
    a1.set_ylabel('U_C [V]'); a1.set_ylim(-0.2, VCC + 0.2); a1.grid(alpha=.3)
    a2.step(ms, outs, where='post', lw=1.6, color='C1')
    a2.set_ylabel('U_OUT (pin 3) [V]'); a2.set_xlabel('t [ms]')
    a2.set_ylim(-0.3, VCC + 0.5); a2.grid(alpha=.3)
    fig.suptitle(f'NE555 astabilny: Ra = {jednostka(ra, "Ω")}, Rb = {jednostka(rb, "Ω")}, '
                 f'C = {jednostka(c, "F")}  →  f = {jednostka(1 / (th_s + tl_s), "Hz")}, '
                 f'D = {100 * th_s / (th_s + tl_s):.1f} %')
    fig.tight_layout()
    (TU / 'schematy').mkdir(exist_ok=True)
    fig.savefig(TU / 'schematy' / 'przebiegi_555.png', dpi=150)
    print((TU / 'wyniki_555.md').read_text(encoding='utf-8'))


if __name__ == '__main__':
    main()
