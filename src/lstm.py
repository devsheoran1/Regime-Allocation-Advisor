"""Deep-learning volatility forecaster: an LSTM that reads the last 63 trading days.

As in the Session 8 lab, the network reads a sequence in order. Each day carries two
numbers: the log absolute return of the asset and the log VIX. The 16-unit hidden state
after the last day, joined with a one-hot code of the asset, goes to a dense layer that
outputs next month's log volatility. One network is trained on all nine assets.

Training follows the same walk-forward rules as the other models: refit each January,
embargoed targets, inputs standardised with training statistics only, early stopping
on the last two years of the training window, fixed seeds.
If PyTorch is not installed the forecaster is skipped and the rest of the study runs.
"""
import numpy as np
import pandas as pd

from . import config as C

try:
    import torch
    from torch import nn
    HAVE_TORCH = True
except ImportError:          # the study still runs without the LSTM
    HAVE_TORCH = False

SEQ = 63


class _Net(nn.Module if HAVE_TORCH else object):
    def __init__(self, n_assets, units=16):
        super().__init__()
        self.lstm = nn.LSTM(input_size=2, hidden_size=units, batch_first=True)
        self.head = nn.Linear(units + n_assets, 1)

    def forward(self, x, a):
        _, (h, _) = self.lstm(x)
        return self.head(torch.cat([h[-1], a], dim=1)).squeeze(1)


class LSTMForecaster:
    def __init__(self, rets, state):
        self.assets = list(rets.columns)
        self.days = rets.index
        self.lr = np.log(np.abs(rets.values) + 1e-4)            # (days, assets)
        self.vix = np.log(state["vix"].reindex(self.days).ffill().bfill().values)
        self.pos = pd.Series(np.arange(len(self.days)), index=self.days)

    def _seq(self, dates, assets):
        p = self.pos.reindex(dates).values
        k = np.array([self.assets.index(a) for a in assets])
        idx = p[:, None] + np.arange(-SEQ + 1, 1)[None, :]
        x = np.stack([self.lr[idx, k[:, None]], self.vix[idx]], axis=2)
        onehot = np.eye(len(self.assets))[k]
        return x, onehot

    def fit_predict(self, train, test, split_date):
        """train/test: panels indexed by (date, asset); train has column y."""
        torch.manual_seed(C.SEED)
        np.random.seed(C.SEED)
        torch.set_num_threads(2)
        ok = self.pos.reindex(train.index.get_level_values("date")).values >= SEQ
        train = train[ok]
        d_tr = train.index.get_level_values("date")
        x, a = self._seq(d_tr, train.index.get_level_values("asset"))
        y = train["y"].values.astype(np.float32)
        mu, sd = x.reshape(-1, 2).mean(0), x.reshape(-1, 2).std(0)
        ym, ys = y.mean(), y.std()
        xs = ((x - mu) / sd).astype(np.float32)
        yz = (y - ym) / ys
        va = np.asarray(d_tr >= split_date)
        T = lambda z: torch.tensor(z, dtype=torch.float32)
        Xtr, Atr, Ytr = T(xs[~va]), T(a[~va]), T(yz[~va])
        Xva, Ava, Yva = T(xs[va]), T(a[va]), T(yz[va])

        net = _Net(len(self.assets))
        opt = torch.optim.Adam(net.parameters(), lr=3e-3)
        best, best_state, wait = np.inf, None, 0
        gen = torch.Generator().manual_seed(C.SEED)
        for epoch in range(40):
            net.train()
            perm = torch.randperm(len(Xtr), generator=gen)
            for i in range(0, len(perm), 256):
                b = perm[i:i + 256]
                opt.zero_grad()
                loss = ((net(Xtr[b], Atr[b]) - Ytr[b]) ** 2).mean()
                loss.backward()
                opt.step()
            net.eval()
            with torch.no_grad():
                v = ((net(Xva, Ava) - Yva) ** 2).mean().item()
            if v < best - 1e-4:
                best, best_state, wait = v, {k: t.clone() for k, t in net.state_dict().items()}, 0
            else:
                wait += 1
                if wait >= 6:
                    break
        net.load_state_dict(best_state)
        net.eval()
        with torch.no_grad():
            fit_tr = net(T(xs), T(a)).numpy() * ys + ym
            xt, at = self._seq(test.index.get_level_values("date"), test.index.get_level_values("asset"))
            pred = net(T(((xt - mu) / sd).astype(np.float32)), T(at)).numpy() * ys + ym
        s2 = np.var(y - fit_tr)
        return np.exp(pred + s2 / 2), epoch + 1, best * ys ** 2
