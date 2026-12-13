"""Автотесты к лабораторной работе №5."""

import hashlib
import os
import sys
import unittest

# Чтобы тесты находили пакет tasks при запуске из любой директории.
LAB_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if LAB_DIR not in sys.path:
    sys.path.insert(0, LAB_DIR)

import array_tasks  # noqa: E402
from tasks import (  # noqa: E402
    task01, task02, task03, task04, task05, task06, task07, task08,
    task09, task10, task11, task12, task13, task14, task15,
)


class ArrayTasksTest(unittest.TestCase):
    def test_hourly_array(self):
        self.assertEqual(array_tasks.hourly_array([30]), [108000])

    def test_max_index(self):
        self.assertEqual(array_tasks.max_index([30, 160, 50000]), (2, 50000))

    def test_moving_average(self):
        self.assertEqual(array_tasks.moving_average([1, 2, 3, 4], 2),
                         [1.5, 2.5, 3.5])
        self.assertEqual(array_tasks.moving_average([1, 2], 5), [])

    def test_frequencies(self):
        self.assertEqual(
            array_tasks.frequencies([("a", 2), ("b", 1), ("a", 3)]),
            {"a": 5, "b": 1})

    def test_reverse_in_place(self):
        data = [1, 2, 3]
        self.assertIs(array_tasks.reverse_in_place(data), data)
        self.assertEqual(data, [3, 2, 1])


class TasksTest(unittest.TestCase):
    def test_task01(self):
        self.assertEqual(task01.throughput({"A": 30}, 3600), {"A": 108000})
        self.assertEqual(task01.leader({"A": 1, "B": 2}), "B")

    def test_task02(self):
        self.assertEqual(task02.reads_per_second(500), (50000, 5000000))

    def test_task03_chain(self):
        chain = task03.build_chain(["genesis", "tx-1"])
        self.assertTrue(task03.is_valid(chain))
        self.assertEqual(chain[1].prev_hash, chain[0].hash)
        chain[0].data = "tampered"
        self.assertFalse(task03.is_valid(chain))

    def test_task04_sha(self):
        self.assertEqual(task04.sha256("blockchain"),
                         hashlib.sha256(b"blockchain").hexdigest())
        self.assertEqual(task04.differing_bits("00", "ff"), 8)

    def test_task05_mining(self):
        nonce, digest, elapsed = task05.mine("block1", 2)
        self.assertIsNotNone(nonce)
        self.assertTrue(digest.startswith("00"))
        self.assertGreaterEqual(elapsed, 0)

    def test_task06_merkle(self):
        self.assertEqual(task06.merkle_root(["tx1"]), task06.sha("tx1"))
        self.assertNotEqual(task06.merkle_root(["a", "b", "c"]),
                            task06.merkle_root(["a", "b", "d"]))

    def test_task07_attack(self):
        self.assertFalse(task07.is_threat(0.5))
        self.assertTrue(task07.is_threat(0.51))

    def test_task08_tangle(self):
        tangle = task08.build_tangle(6)
        self.assertEqual(len(tangle), 6)
        for index, parents in enumerate(tangle):
            for parent in parents:
                self.assertLess(parent, index)
        self.assertEqual(task08.approvals([[], [], [0, 1]])[0], 1)

    def test_task09_time(self):
        self.assertEqual(task09.confirm_time(100), 10.0)
        with self.assertRaises(ValueError):
            task09.confirm_time(0)

    def test_task10_balance(self):
        txs = [("A", "B", 50), ("B", "A", 20)]
        self.assertEqual(task10.balance(txs, "A"), -30)
        self.assertEqual(len(task10.select_by_address(txs, "A")), 2)

    def test_task11_aggregate(self):
        totals = task11.aggregate([("a", 1), ("b", 2), ("a", 3)])
        self.assertEqual(totals, {"a": 4, "b": 2})

    def test_task12_signature(self):
        signature = task12.sign("msg", "key")
        self.assertTrue(task12.verify("msg", signature, "key"))
        self.assertFalse(task12.verify("msg!", signature, "key"))
        self.assertFalse(task12.verify("msg", signature, "other"))

    def test_task13_states(self):
        self.assertEqual(task13.quantum_states(8), 256)
        self.assertEqual(task13.quantum_states(0), 1)

    def test_task14_factorize(self):
        self.assertEqual(task14.factorize(91), [7, 13])
        self.assertEqual(task14.factorize(1121), [19, 59])
        self.assertTrue(task14.is_prime(433))
        self.assertFalse(task14.is_prime(1121))

    def test_task15_forecast(self):
        self.assertEqual(task15.growth_rates([100, 200, 400]), [2.0, 2.0])
        self.assertEqual(task15.average_rate([100, 200, 400]), 2.0)
        self.assertEqual(task15.forecast_next([100, 200, 400]), 800)


if __name__ == "__main__":
    unittest.main(verbosity=2)
