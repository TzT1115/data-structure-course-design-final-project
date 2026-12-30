from __future__ import annotations

import sys
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from main import (  # noqa: E402
    PENDING,
    PICKED_UP,
    Parcel,
    ParcelBST,
    ParcelLinkedList,
    ParcelStation,
    PickupQueue,
    binary_search_by_code,
    insertion_sort_recent,
    merge_sort_parcels,
)


def parcel(code: str, name: str = "测试用户", time: str = "2026-12-30 09:00") -> Parcel:
    return Parcel(code, name, "13800000000", "顺丰", "A-01", time)


class LinearStructureTests(unittest.TestCase):
    def test_linked_list_append_find_and_remove(self) -> None:
        linked_list = ParcelLinkedList()
        linked_list.append(parcel("SF0001"))
        linked_list.append(parcel("YT0002"))
        linked_list.append(parcel("JD0003"))

        self.assertEqual(linked_list.size, 3)
        self.assertEqual(linked_list.find("YT0002").pickup_code, "YT0002")
        removed = linked_list.remove("YT0002")
        self.assertEqual(removed.pickup_code, "YT0002")
        self.assertEqual(
            [item.pickup_code for item in linked_list.to_list()],
            ["SF0001", "JD0003"],
        )
        self.assertEqual(linked_list.size, 2)
        self.assertEqual(linked_list.tail.data.pickup_code, "JD0003")

    def test_queue_is_fifo_and_supports_front_restore(self) -> None:
        queue = PickupQueue()
        queue.enqueue("SF0001")
        queue.enqueue("YT0002")
        queue.enqueue("JD0003")
        queue.enqueue_front("SF0001")

        self.assertEqual(queue.to_list(), ["SF0001", "SF0001", "YT0002", "JD0003"])
        self.assertEqual(queue.dequeue(), "SF0001")
        self.assertEqual(queue.dequeue(), "SF0001")
        self.assertEqual(queue.to_list(), ["YT0002", "JD0003"])
        self.assertTrue(queue.remove("YT0002"))
        self.assertEqual(queue.to_list(), ["JD0003"])
        self.assertEqual(queue.dequeue(), "JD0003")
        self.assertTrue(queue.is_empty())


class TreeTests(unittest.TestCase):
    def test_bst_search_and_delete_node_with_two_children(self) -> None:
        tree = ParcelBST()
        for code in ("M0001", "D0002", "Q0003", "B0004", "J0005", "N0006", "S0007"):
            tree.insert(parcel(code))

        self.assertEqual(tree.search("N0006").pickup_code, "N0006")
        self.assertIsNone(tree.search("X9999"))
        self.assertTrue(tree.delete("M0001"))
        self.assertEqual(
            [item.pickup_code for item in tree.inorder()],
            ["B0004", "D0002", "J0005", "N0006", "Q0003", "S0007"],
        )
        self.assertEqual(tree.size, 6)


class SearchSortTests(unittest.TestCase):
    def setUp(self) -> None:
        self.items = [
            parcel("SF0005", time="2026-12-30 11:50"),
            parcel("YT0001", time="2026-12-30 09:10"),
            parcel("JD0003", time="2026-12-30 10:05"),
            parcel("ZT0002", time="2026-12-30 09:25"),
            parcel("YD0004", time="2026-12-30 10:40"),
        ]

    def test_merge_sort_and_binary_search(self) -> None:
        ordered = merge_sort_parcels(self.items, key=lambda item: item.pickup_code)
        self.assertEqual(
            [item.pickup_code for item in ordered],
            ["JD0003", "SF0005", "YD0004", "YT0001", "ZT0002"],
        )
        self.assertEqual(binary_search_by_code(self.items, "YD0004").pickup_code, "YD0004")
        self.assertIsNone(binary_search_by_code(self.items, "AA0000"))

    def test_insertion_sort_by_recent_time(self) -> None:
        ordered = insertion_sort_recent(self.items)
        self.assertEqual(
            [item.pickup_code for item in ordered],
            ["SF0005", "YD0004", "JD0003", "ZT0002", "YT0001"],
        )


class StationIntegrationTests(unittest.TestCase):
    def test_pickup_processing_and_lifo_undo(self) -> None:
        station = ParcelStation()
        station.add_parcel(parcel("SF0001", "张晨"))
        station.add_parcel(parcel("YT0002", "李雨"))
        station.request_pickup("SF0001")
        station.request_pickup("YT0002")

        picked = station.process_next_pickup()
        self.assertEqual(picked.pickup_code, "SF0001")
        self.assertEqual(picked.status, PICKED_UP)
        self.assertEqual(station.pickup_queue.to_list(), ["YT0002"])

        message = station.undo()
        self.assertIn("恢复", message)
        self.assertEqual(station.search_in_bst("SF0001").status, PENDING)
        self.assertEqual(station.pickup_queue.to_list(), ["SF0001", "YT0002"])

        station.undo()
        self.assertEqual(station.pickup_queue.to_list(), ["SF0001"])

    def test_delete_restore_and_linear_search(self) -> None:
        station = ParcelStation()
        station.add_parcel(parcel("SF0001", "张晨"))
        station.add_parcel(parcel("YT0002", "李雨"))
        station.delete_parcel("SF0001")
        self.assertIsNone(station.search_in_bst("SF0001"))
        self.assertEqual([item.pickup_code for item in station.linear_search("李雨")], ["YT0002"])

        station.undo()
        self.assertEqual(station.search_in_bst("SF0001").recipient, "张晨")
        self.assertEqual(len(station.linear_search("张晨")), 1)


if __name__ == "__main__":
    unittest.main()
