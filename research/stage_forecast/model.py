"""Conditional share forecasts using NumPy."""
from dataclasses import dataclass

import numpy as np


def standardize(x):
    x = np.asarray(x, dtype=float)
    s = x.std(axis=0)
    return (x - x.mean(axis=0)) / np.where(s > 1e-12, s, 1.0)


@dataclass
class Roster:
    site: str
    ids: list
    starts: np.ndarray
    counts: np.ndarray
    features: dict

    def __post_init__(self):
        self.starts = np.asarray(self.starts, dtype=float)
        self.counts = np.asarray(self.counts, dtype=float)
        n = len(self.ids)
        assert len(set(self.ids)) == n and n > 1
        assert self.starts.shape == self.counts.shape == (n,)
        assert np.all(self.starts > 0) and np.all(self.counts >= 0)
        for name, values in self.features.items():
            v = np.asarray(values, dtype=float)
            assert v.shape == (n,) and np.isfinite(v).all(), name
            self.features[name] = standardize(v)

    def matrix(self, columns):
        return np.column_stack([self.features[c] for c in columns])

    def frequencies(self):
        assert self.counts.sum() > 0
        return self.counts / self.counts.sum()


def softmax(z):
    exp = np.exp(z-z.max())
    return exp/exp.sum()


def forecast(roster, columns=(), beta=None):
    """No test outcome or output total enters this function."""
    if not columns:
        return roster.starts / roster.starts.sum()
    return softmax(np.log(roster.starts) + roster.matrix(columns) @ beta)


def fit(training, columns, penalty):
    """Newton steps for penalized cross-entropy with equal weight per site."""
    assert penalty > 0 and training
    arrays = [(r.matrix(columns), np.log(r.starts), r.frequencies()) for r in training]

    def derivatives(beta):
        value = 0.5 * penalty * (beta @ beta)
        grad = penalty * beta
        hess = penalty * np.eye(len(beta))
        for x, offset, y in arrays:
            p = softmax(offset + x @ beta)
            value -= y @ np.log(p) / len(arrays)
            grad += (p - y) @ x / len(arrays)
            centered = x - p @ x
            hess += (centered.T * p) @ centered / len(arrays)
        return value, grad, hess

    beta = np.zeros(len(columns))
    for _ in range(80):
        value, grad, hess = derivatives(beta)
        if max(abs(grad)) < 1e-11:
            return beta
        step = np.linalg.solve(hess, grad)
        while derivatives(beta-step)[0] > value - 1e-4*(grad @ step) + 1e-14:
            step /= 2
        beta -= step
    raise ArithmeticError("Newton iteration did not converge")


def scores(y, p):
    assert np.all(p > 0) and abs(p.sum()-1) < 1e-10
    return np.array([-y @ np.log(p), 1 + p @ p - 2*(y @ p)])
