"""Rysuje schemat generatora astabilnego NE555 do sprawozdania (schematy/schemat_555.png).
Wymaga: pip install schemdraw"""
import schemdraw
import schemdraw.elements as elm

# Wyprowadzenia Ic555 w schemdraw: TRG(-1,1) THR(-1,2.5) DIS(-1,4) RST(1,6) Vcc(2.5,6)
# OUT(4.5,3.25) CTL(4.5,1.75) GND(1.75,-1)
with schemdraw.Drawing(file="schematy/schemat_555.png", show=False, dpi=150) as d:
    d.config(fontsize=12)
    elm.Ic555().at((0, 0))
    G = -1.8                                                     # linia masy
    # zasilanie: Vcc (pin 8) i RESET (pin 4) do +Vcc
    elm.Line().at((2.5, 6)).to((2.5, 7.5))
    elm.Line().at((1, 6)).to((1, 7.5)); elm.Dot().at((1, 7.5))
    elm.Line().at((-3.5, 7.5)).to((2.5, 7.5))
    elm.Vdd().at((2.5, 7.5)).label("Vcc = 5 V")
    # Ra: +Vcc -> DIS (pin 7)
    elm.Resistor().at((-3.5, 7.5)).to((-3.5, 4)).label("Ra", loc="bottom")
    elm.Line().at((-3.5, 4)).to((-1, 4)); elm.Dot().at((-3.5, 4))
    # Rb: DIS -> kondensator C
    elm.Resistor().at((-3.5, 4)).to((-3.5, 1.75)).label("Rb", loc="bottom")
    elm.Dot().at((-3.5, 1.75))
    # piny 2 (TRG) i 6 (THR) zwarte i dołączone do C
    elm.Line().at((-1, 2.5)).to((-2, 2.5))
    elm.Line().at((-1, 1)).to((-2, 1))
    elm.Line().at((-2, 2.5)).to((-2, 1))
    elm.Line().at((-3.5, 1.75)).to((-2, 1.75)); elm.Dot().at((-2, 1.75))
    elm.Capacitor().at((-3.5, 1.75)).to((-3.5, G)).label("C", loc="bottom")
    # masa
    elm.Line().at((-3.5, G)).to((5.5, G))
    elm.Line().at((1.75, -1)).to((1.75, G)); elm.Dot().at((1.75, G))
    elm.Ground().at((1.75, G))
    # CTL (pin 5) – kondensator 10 nF do masy
    elm.Line().at((4.5, 1.75)).to((5.5, 1.75))
    elm.Capacitor().at((5.5, 1.75)).to((5.5, G)).label("10 nF", loc="bottom")
    # wyjście (pin 3)
    elm.Line().at((4.5, 3.25)).to((6.5, 3.25))
    elm.Dot(open=True).at((6.5, 3.25)).label("wyjście (pin 3)", loc="right")
