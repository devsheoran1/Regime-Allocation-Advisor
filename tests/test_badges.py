"""Hand-computed checks of the re-derived tilt-edge badge (v2 T14a). Run: python -m tests.test_badges"""
import pandas as pd

from src.v2_tier2 import tilt_edge_fires, tilt_edge_fires_v1


def frame(ret, turn, n=60):
    return pd.DataFrame({"ret": [ret] * n, "turnover": [turn] * n})


def test():
    # 1) tilt trades more and earns more: gross a = 0.0100 + 0.20*0.001 = 0.0102, gross b = 0.0098 + 0.10*0.001 = 0.0099,
    #    dg = 3 bp, dt = 0.10 -> break-even 30 bp > 25 bp: no fire (both rules)
    a, b = frame(0.0100, 0.20), frame(0.0098, 0.10)
    f, dg, dt = tilt_edge_fires(a, b, 10)
    assert abs(dg - 0.0003) < 1e-12 and abs(dt - 0.10) < 1e-12 and not f and not tilt_edge_fires_v1(a, b, 10)
    # 2) same but dg = 2 bp -> break-even 20 bp < 25: fires (both rules)
    a = frame(0.0099, 0.20)
    assert tilt_edge_fires(a, b, 10)[0] and tilt_edge_fires_v1(a, b, 10)
    # 3) tilt trades LESS (dt = -0.10) and loses 1 bp gross: at 25 bp it saves 2.5 bp -> net +1.5 bp: no fire.
    #    v1 sends dt <= 0 to -inf when dg < 0 -> v1 fired wrongly.
    a = pd.DataFrame({"ret": [0.0099 - 0.0001] * 60, "turnover": [0.10] * 60})
    b = pd.DataFrame({"ret": [0.0100 - 0.0002] * 60, "turnover": [0.20] * 60})
    f, dg, dt = tilt_edge_fires(a, b, 10)      # gross a 0.0099, gross b 0.0100: dg = -1 bp, dt = -0.10
    assert abs(dg + 0.0001) < 1e-12 and abs(dt + 0.10) < 1e-12 and not f and tilt_edge_fires_v1(a, b, 10)
    # 4) tilt trades less and loses 5 bp gross: net -2.5 bp at 25 bp: fires (both rules).
    a = pd.DataFrame({"ret": [0.0095 - 0.0001] * 60, "turnover": [0.10] * 60})
    f, dg, dt = tilt_edge_fires(a, b, 10)
    assert abs(dg + 0.0005) < 1e-12 and f and tilt_edge_fires_v1(a, b, 10)
    # 5) no tilt at all (identical frames): zero edge never survives costs -> fires
    assert tilt_edge_fires(b, b, 10)[0]
    print("test_badges: 5 cases OK")


if __name__ == "__main__":
    test()
