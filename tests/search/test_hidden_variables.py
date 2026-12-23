import unittest
from operator import itemgetter
from simpleai.search import CspProblem, backtrack, convert_to_binary

fst = itemgetter(0)


class TestHiddenVariableRepr(unittest.TestCase):

    def setUp(self):
        alldiff = lambda vars_, values_: len(set(values_)) == len(values_)
        const = lambda vars_, values_: True

        self.variables = ('A', 'B', 'C')

        self.domains = {
            'A': [1, 2, 3],
            'B': [1, 3, 4],
            'C': [1, 2],
        }

        self.constraints = [
            (('A', 'B', 'C'), alldiff),
            (('A', 'C'), const),
            (('A', 'C'), const),
            (('A',), lambda _vars, _value: _value[0] % 2 == 0)
        ]

    def test_conver_to_binary_adds_variables(self):
        v, d, c = convert_to_binary(self.variables, self.domains, self.constraints)
        self.assertNotEqual(v, self.variables)
        self.assertIn('hidden0', v)
        self.assertIn('hidden1', v)

    def test_conver_to_binary_constraints_variables(self):
        v, d, c = convert_to_binary(self.variables, self.domains, self.constraints)
        var_tuples = map(fst, c)
        self.assertIn(('hidden0', 'A'), var_tuples)
        self.assertIn(('hidden0', 'B'), var_tuples)
        self.assertIn(('hidden0', 'C'), var_tuples)
        self.assertIn(('hidden1', 'A'), var_tuples)

    def test_hidden_variable__domains_is_constraint_by_the_constraint_on_the_variable_it_hides(self):
        v, d, c = convert_to_binary(self.variables, self.domains, self.constraints)
        # hidden0 hides A, B, C
        domain = sorted(d['hidden0'])
        self.assertEqual(domain, [(1, 3, 2), (1, 4, 2), (2, 3, 1), (2, 4, 1), (3, 1, 2), (3, 4, 1), (3, 4, 2)])

        domain = sorted(d['hidden1'])
        self.assertEqual(domain, [(2,)])

    def test_repeated_variables_cannot_create_a_solution(self):
        # No integer A satisfies A + A = 3, even though 1 + 2 = 3.
        domains = {'A': [1, 2], 'B': [3]}
        constraints = [(('A', 'A', 'B'), lambda _, t: t[0] + t[1] == t[2])]
        original = CspProblem(('A', 'B'), domains, constraints)
        binary = CspProblem(*convert_to_binary(('A', 'B'), domains, constraints))
        self.assertIsNone(backtrack(original))
        self.assertIsNone(backtrack(binary))
        self.assertEqual(binary.domains['hidden0'], [])

    def test_repeated_positions_share_one_domain_choice(self):
        scope = ('B', 'A', 'B', 'A')
        domains = {'A': [1, 2], 'B': [2, 4, 6]}
        calls = []

        def twice(variables, values):
            self.assertEqual(variables, scope)
            calls.append(values)
            return values[0] == values[1] + values[3]

        variables, converted, constraints = convert_to_binary(
            ('A', 'B'), domains, [(scope, twice)])
        self.assertEqual(len(calls), 6)
        self.assertTrue(all(b == b2 and a == a2 for b, a, b2, a2 in calls))
        self.assertEqual(converted['hidden0'], [(2, 1, 2, 1), (4, 2, 4, 2)])
        self.assertEqual(len(constraints), 2)
        result = backtrack(CspProblem(variables, converted, constraints))
        self.assertEqual(result['B'], 2 * result['A'])
