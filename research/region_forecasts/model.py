"""Country holdouts with nested training-only reference rates."""
import numpy as np


def unit(x):
    return x / x.sum(axis=-1,keepdims=True)


def scale(x):
    s = x.std(axis=0)
    return (x-x.mean(axis=0))/np.where(s>1e-12,s,1.)


def softmax(x):
    return unit(np.exp(x-x.max(axis=-1,keepdims=True)))


def fit(x, y, penalty, offset=0.):
    """One training array per country. Each row of y is a mean composition."""
    n, k = y.shape
    assert x.shape[:2] == (n,k) and n>0 and penalty>0
    def objective(b):
        p = softmax(offset + x @ b)
        value = -(y*np.log(p)).sum()/n + penalty*(b@b)/2
        grad = ((p-y)[:,:,None]*x).sum(axis=(0,1))/n + penalty*b
        z = x - (p[:,:,None]*x).sum(axis=1, keepdims=True)
        hess = np.einsum('ij,ijm,ijk->mk',p,z,z)/n + penalty*np.eye(len(b))
        return value,grad,hess
    beta = np.zeros(x.shape[-1])
    for _ in range(75):
        v,g,h = objective(beta)
        if np.max(abs(g)) < 1e-11:
            return beta
        step = np.linalg.solve(h,g)
        for _ in range(50):
            if objective(beta-step)[0] <= v-1e-4*(g@step)+1e-14:
                break
            step /= 2
        else:
            raise ArithmeticError('line search failed')
        beta -= step
    raise ArithmeticError('fit did not converge')


def country_mean(x, labels):
    return np.array([x[labels==c].mean(axis=0) for c in sorted(set(labels))])


def centered(x,group):
    return np.array([v-x[group==g].mean() for g,v in zip(group,x)])


def predictions(d,country,penalty):
    training = d.countries!=country
    has_output = training & (d.output.sum(axis=1)>0)
    labels = d.countries[has_output]
    train_countries = sorted(set(labels))
    y = country_mean(unit(d.output[has_output]),labels)
    k = len(d.ids)
    result = dict(start=np.ones(k)/k)
    x = {'weight':scale(d.weight), 'geo':scale(d.geo),
         'centered':scale(centered(d.weight,d.groups))}
    models = dict(weight=['weight'], geo=['geo'], geo_weight=['geo','weight'],
                  centered=['centered'])
    if d.name=='birch':
        assert len(y)==1
        result['raw'] = (y[0]+result['start'])/2
    else:
        def rates(exclude):
            mask = training & (d.countries!=exclude)
            assert mask.sum()>0 and country not in d.countries[mask]
            return (d.output[mask].sum(axis=0)+.5)/(mask.sum()*d.starts+1.)
        result['raw'] = unit(rates(country))
        models.update(history=['history'],history_weight=['history','weight'])
    def design(exclude,cols):
        return np.column_stack([scale(np.log(rates(exclude))) if col=='history'
                                else x[col] for col in cols])
    for model, cols in models.items():
        train = np.array([design(c,cols) for c in train_countries])
        b = fit(train,y,penalty)
        result[model] = softmax(design(country,cols)@b)
    return result


def constrain(p,q,g):
    f = p.copy()
    for group in sorted(set(g)):
        j = g==group
        f[j] *= q[j].sum()/p[j].sum()
    return f


def gain(y,p,q,g):
    """Reference q, new model p. Positive values favor p."""
    for a in (y,p,q):
        assert abs(a.sum()-1)<1e-10 and a.min()>=0
    assert min(p.min(),q.min())>0
    f = constrain(p,q,g)
    total = y @ np.log(p/q)
    within = y @ np.log(f/q)
    between = 0.
    for group in sorted(set(g)):
        j = g==group
        between += y[j].sum()*np.log(p[j].sum()/q[j].sum())
    assert abs(total-between-within)<1e-11
    brier = ((y-q)**2).sum()-((y-p)**2).sum()
    fixed_brier = ((y-q)**2).sum()-((y-f)**2).sum()
    return np.array([within,between,total,brier,fixed_brier])
