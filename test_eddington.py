import unittest
from datetime import date
from eddington_core import calculate_eddington_number, calculate_needed_for_next

class TestEddington(unittest.TestCase):
    def test_calculate_needed_for_next(self):
        # E=3. Next is 4. We have [10, 10, 10]. 3 days >= 4. Needed = 4 - 3 = 1.
        self.assertEqual(calculate_needed_for_next([10, 10, 10], 3), 1)
        
        # E=3. Next is 4. We have [4, 4, 4, 4]. 4 days >= 4. Needed = 0 (actually E would be 4 here, but logic holds)
        self.assertEqual(calculate_needed_for_next([4, 4, 4, 4], 3), 0)

        # E=3. Next is 4. We have [3, 3, 3]. 0 days >= 4. Needed = 4 - 0 = 4.
        self.assertEqual(calculate_needed_for_next([3, 3, 3], 3), 4)

    def test_calculate_eddington_number(self):
        # Case 1: Simple case
        # Distances: 10, 10, 10 -> E=3 (3 days >= 3 miles)
        self.assertEqual(calculate_eddington_number([10, 10, 10]), 3)
        
        # Case 2: Mixed
        # Distances: 5, 1, 2, 10, 4
        # Sorted: 10, 5, 4, 2, 1
        # i=0: 10 >= 1 -> E=1
        # i=1: 5 >= 2 -> E=2
        # i=2: 4 >= 3 -> E=3
        # i=3: 2 < 4 -> Stop
        self.assertEqual(calculate_eddington_number([5, 1, 2, 10, 4]), 3)
        
        # Case 3: Exact boundary
        # Distances: 4, 4, 4, 4
        self.assertEqual(calculate_eddington_number([4, 4, 4, 4]), 4)
        
        # Case 4: One large ride
        self.assertEqual(calculate_eddington_number([100]), 1)
        
        # Case 5: Many small rides
        self.assertEqual(calculate_eddington_number([0.5, 0.5, 0.5]), 0)

        # Case 6: Empty
        self.assertEqual(calculate_eddington_number([]), 0)

if __name__ == '__main__':
    unittest.main()
