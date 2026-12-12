"""Independent checks of endpoint construction, held-out predictions and sensitivity."""
from collections import Counter
from fractions import Fraction
import unittest

from analyze_fox import ROOT, HET, LOF, SYN, run, samples


def exact_ols(training, outcome, features, test):
    """Solve the normal equations by elimination with rational numbers."""
    def design(row):
        return [Fraction(1)] + [Fraction(row[k]) for k in features]

    columns = list(zip(*(design(r) for r in training)))
    target = [Fraction(r[outcome]) for r in training]
    matrix = [[sum(a * b for a, b in zip(left, right)) for right in columns + [target]]
              for left in columns]
    for i, row in enumerate(matrix):
        matrix[i] = [v / row[i] for v in row]
        for j, other in enumerate(matrix):
            if i != j:
                matrix[j] = [a - other[i] * b for a, b in zip(other, matrix[i])]
    return float(sum(x*r[-1] for x, r in zip(design(test), matrix)))


class CheckFox(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.results = run()
        cls.data = {s: (o, r) for s, o, r in samples(ROOT/'fox.csv')}

    def test_endpoints(self):
        rows = self.data['focal_tagged'][1]
        self.assertEqual(Counter(r['survival'] for r in rows), {'0':14, '1':14})
        self.assertTrue(all(r['lrs'] == '' and r['from_tagging'] == '0'
                            for r in rows if r['survival'] == '0'))
        self.assertEqual(sum(r['from_tagging'] == '0' for r in rows), 17)
        self.assertEqual(sum(int(r['from_tagging']) for r in rows), 111)
        self.assertEqual(sum(int(r['lrs']) for r in self.data['pooled_adults'][1]), 124)
        self.assertEqual(Counter(r[HET] for r in rows).most_common(2), [('1.81',2),('1.41',2)])

    def test_every_fold(self):
        features = {'mean': (), 'LoF': (LOF,), 'Syn': (SYN,), 'H': (HET,),
                    'H+LoF': (HET, LOF), 'H+Syn': (HET, SYN)}
        for fold in self.results['folds.csv']:
            outcome, rows = self.data[fold['sample']]
            train = [r for r in rows if r['id'] != fold['held_out']]
            test, = [r for r in rows if r['id'] == fold['held_out']]
            raw = exact_ols(train, outcome, features[fold['model']], test)
            self.assertAlmostEqual(raw, fold['raw'], places=9)
            expected = max(0., raw)
            if outcome == 'survival':
                expected = min(1., expected)
            self.assertAlmostEqual(expected, fold['prediction'], places=9)

    def test_sensitivity(self):
        for rec in self.results['summary.csv']:
            sample, name = rec['sample'], rec['model']
            subset = [r for r in self.results['deletions.csv']
                      if r['sample'] == sample and r['model'] == name]
            self.assertEqual({r['removed'] for r in subset}, {r['id'] for r in self.data[sample][1]})
            self.assertEqual(sum(r['gain'] > 0 for r in subset), rec['drop_positive'])
            checks = [r for r in self.results['syn_ties.csv']
                      if r['sample'] == sample and r['baseline'] == rec['baseline']]
            if name.endswith('Syn'):
                self.assertEqual(len(checks), 4)
                self.assertAlmostEqual(rec['gain'], checks[0]['gain'])
                self.assertTrue(all(r['gain'] * rec['gain'] > 0 for r in checks))


if __name__ == '__main__':
    unittest.main()
