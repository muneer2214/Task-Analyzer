from django.test import TestCase
from .scoring import compute_scores, CircularDependencyError

class ScoringTests(TestCase):
    def test_sorting(self):
        tasks=[
            {'id':'1','title':'A','due_date':'2025-12-01','estimated_hours':4,'importance':8,'dependencies':[]},
            {'id':'2','title':'B','due_date':'2025-11-20','estimated_hours':1,'importance':5,'dependencies':[]},
        ]
        scored=compute_scores(tasks)
        self.assertGreaterEqual(scored[0]['score'], scored[1]['score'])

    def test_cycle(self):
        tasks=[{'id':'1','title':'A','dependencies':['2']}, {'id':'2','title':'B','dependencies':['1']}]
        with self.assertRaises(CircularDependencyError):
            compute_scores(tasks)

    def test_fastest(self):
        tasks=[
            {'id':'1','title':'Big','estimated_hours':10,'importance':9,'dependencies':[]},
            {'id':'2','title':'Small','estimated_hours':0.5,'importance':4,'dependencies':[]},
        ]
        scored=compute_scores(tasks,strategy='fastest')
        self.assertEqual(scored[0]['id'],'2')
