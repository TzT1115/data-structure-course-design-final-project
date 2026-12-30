from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Callable, Iterable, Optional
import re
import unicodedata


PENDING = "待取件"
PICKED_UP = "已取件"


@dataclass
class Parcel:
    pickup_code: str
    recipient: str
    phone: str
    courier: str
    shelf: str
    inbound_time: str
    status: str = PENDING

    def clone(self) -> "Parcel":
        return Parcel(
            self.pickup_code,
            self.recipient,
            self.phone,
            self.courier,
            self.shelf,
            self.inbound_time,
            self.status,
        )


class ParcelNode:
    def __init__(self, data: Parcel) -> None:
        self.data = data
        self.next: Optional["ParcelNode"] = None


class ParcelLinkedList:
    """Singly linked list used as the primary parcel collection."""

    def __init__(self) -> None:
        self.head: Optional[ParcelNode] = None
        self.tail: Optional[ParcelNode] = None
        self.size = 0

    def is_empty(self) -> bool:
        return self.head is None

    def append(self, parcel: Parcel) -> None:
        node = ParcelNode(parcel)
        if self.tail is None:
            self.head = node
            self.tail = node
        else:
            self.tail.next = node
            self.tail = node
        self.size += 1

    def find(self, pickup_code: str) -> Optional[Parcel]:
        current = self.head
        while current is not None:
            if current.data.pickup_code == pickup_code:
                return current.data
            current = current.next
        return None

    def remove(self, pickup_code: str) -> Optional[Parcel]:
        previous: Optional[ParcelNode] = None
        current = self.head
        while current is not None:
            if current.data.pickup_code == pickup_code:
                if previous is None:
                    self.head = current.next
                else:
                    previous.next = current.next
                if current is self.tail:
                    self.tail = previous
                self.size -= 1
                current.next = None
                return current.data
            previous = current
            current = current.next
        return None

    def to_list(self) -> list[Parcel]:
        result: list[Parcel] = []
        current = self.head
        while current is not None:
            result.append(current.data)
            current = current.next
        return result


class StackNode:
    def __init__(
        self, action: "UndoAction", next_node: Optional["StackNode"] = None
    ) -> None:
        self.action = action
        self.next = next_node


class OperationStack:
    """Linked stack that stores undoable operations."""

    def __init__(self) -> None:
        self.top: Optional[StackNode] = None
        self.size = 0

    def is_empty(self) -> bool:
        return self.top is None

    def push(self, action: "UndoAction") -> None:
        self.top = StackNode(action, self.top)
        self.size += 1

    def pop(self) -> "UndoAction":
        if self.top is None:
            raise IndexError("操作栈为空")
        node = self.top
        self.top = node.next
        self.size -= 1
        return node.action

    def actions_top_first(self) -> list["UndoAction"]:
        actions: list[UndoAction] = []
        current = self.top
        while current is not None:
            actions.append(current.action)
            current = current.next
        return actions


@dataclass
class UndoAction:
    action_type: str
    pickup_code: str
    description: str
    parcel_snapshot: Optional[Parcel] = None
    previous_location: Optional[str] = None


class QueueNode:
    def __init__(self, pickup_code: str) -> None:
        self.pickup_code = pickup_code
        self.next: Optional["QueueNode"] = None


class PickupQueue:
    """Linked FIFO queue for pickup requests."""

    def __init__(self) -> None:
        self.front_node: Optional[QueueNode] = None
        self.rear: Optional[QueueNode] = None
        self.size = 0

    def is_empty(self) -> bool:
        return self.front_node is None

    def enqueue(self, pickup_code: str) -> None:
        node = QueueNode(pickup_code)
        if self.rear is None:
            self.front_node = node
            self.rear = node
        else:
            self.rear.next = node
            self.rear = node
        self.size += 1

    def enqueue_front(self, pickup_code: str) -> None:
        node = QueueNode(pickup_code)
        if self.front_node is None:
            self.front_node = node
            self.rear = node
        else:
            node.next = self.front_node
            self.front_node = node
        self.size += 1

    def dequeue(self) -> str:
        if self.front_node is None:
            raise IndexError("取件队列为空")
        node = self.front_node
        self.front_node = node.next
        if self.front_node is None:
            self.rear = None
        self.size -= 1
        node.next = None
        return node.pickup_code

    def contains(self, pickup_code: str) -> bool:
        current = self.front_node
        while current is not None:
            if current.pickup_code == pickup_code:
                return True
            current = current.next
        return False

    def remove(self, pickup_code: str) -> bool:
        previous: Optional[QueueNode] = None
        current = self.front_node
        while current is not None:
            if current.pickup_code == pickup_code:
                if previous is None:
                    self.front_node = current.next
                else:
                    previous.next = current.next
                if current is self.rear:
                    self.rear = previous
                self.size -= 1
                current.next = None
                return True
            previous = current
            current = current.next
        return False

    def to_list(self) -> list[str]:
        result: list[str] = []
        current = self.front_node
        while current is not None:
            result.append(current.pickup_code)
            current = current.next
        return result


class BSTNode:
    def __init__(self, parcel: Parcel) -> None:
        self.parcel = parcel
        self.left: Optional["BSTNode"] = None
        self.right: Optional["BSTNode"] = None


class ParcelBST:
    """Binary search tree keyed by pickup code."""

    def __init__(self) -> None:
        self.root: Optional[BSTNode] = None
        self.size = 0

    def insert(self, parcel: Parcel) -> None:
        if self.root is None:
            self.root = BSTNode(parcel)
            self.size = 1
            return
        current = self.root
        while True:
            if parcel.pickup_code < current.parcel.pickup_code:
                if current.left is None:
                    current.left = BSTNode(parcel)
                    self.size += 1
                    return
                current = current.left
            elif parcel.pickup_code > current.parcel.pickup_code:
                if current.right is None:
                    current.right = BSTNode(parcel)
                    self.size += 1
                    return
                current = current.right
            else:
                raise ValueError("二叉搜索树中已存在相同取件码")

    def search(self, pickup_code: str) -> Optional[Parcel]:
        current = self.root
        while current is not None:
            if pickup_code == current.parcel.pickup_code:
                return current.parcel
            if pickup_code < current.parcel.pickup_code:
                current = current.left
            else:
                current = current.right
        return None

    def delete(self, pickup_code: str) -> bool:
        self.root, removed = self._delete(self.root, pickup_code)
        if removed:
            self.size -= 1
        return removed

    def _delete(
        self, node: Optional[BSTNode], pickup_code: str
    ) -> tuple[Optional[BSTNode], bool]:
        if node is None:
            return None, False
        if pickup_code < node.parcel.pickup_code:
            node.left, removed = self._delete(node.left, pickup_code)
            return node, removed
        if pickup_code > node.parcel.pickup_code:
            node.right, removed = self._delete(node.right, pickup_code)
            return node, removed
        if node.left is None:
            return node.right, True
        if node.right is None:
            return node.left, True
        successor = node.right
        while successor.left is not None:
            successor = successor.left
        node.parcel = successor.parcel
        node.right, _ = self._delete(node.right, successor.parcel.pickup_code)
        return node, True

    def inorder(self) -> list[Parcel]:
        result: list[Parcel] = []
        stack: list[BSTNode] = []
        current = self.root
        while current is not None or stack:
            while current is not None:
                stack.append(current)
                current = current.left
            current = stack.pop()
            result.append(current.parcel)
            current = current.right
        return result


def merge_sort_parcels(
    parcels: Iterable[Parcel], key: Callable[[Parcel], str]
) -> list[Parcel]:
    """Stable recursive merge sort used before binary search."""

    items = list(parcels)
    if len(items) <= 1:
        return items
    middle = len(items) // 2
    left = merge_sort_parcels(items[:middle], key)
    right = merge_sort_parcels(items[middle:], key)
    merged: list[Parcel] = []
    left_index = 0
    right_index = 0
    while left_index < len(left) and right_index < len(right):
        if key(left[left_index]) <= key(right[right_index]):
            merged.append(left[left_index])
            left_index += 1
        else:
            merged.append(right[right_index])
            right_index += 1
    merged.extend(left[left_index:])
    merged.extend(right[right_index:])
    return merged


def binary_search_by_code(parcels: Iterable[Parcel], pickup_code: str) -> Optional[Parcel]:
    ordered = merge_sort_parcels(parcels, key=lambda parcel: parcel.pickup_code)
    low = 0
    high = len(ordered) - 1
    while low <= high:
        middle = (low + high) // 2
        current_code = ordered[middle].pickup_code
        if current_code == pickup_code:
            return ordered[middle]
        if current_code < pickup_code:
            low = middle + 1
        else:
            high = middle - 1
    return None


def insertion_sort_recent(parcels: Iterable[Parcel]) -> list[Parcel]:
    """Insertion sort that orders parcels from newest to oldest."""

    items = list(parcels)
    for index in range(1, len(items)):
        current = items[index]
        position = index - 1
        while position >= 0 and items[position].inbound_time < current.inbound_time:
            items[position + 1] = items[position]
            position -= 1
        items[position + 1] = current
    return items


class ParcelStation:
    """Coordinates the list, BST, queue, stack, searching, and sorting."""

    def __init__(self) -> None:
        self.parcels = ParcelLinkedList()
        self.code_index = ParcelBST()
        self.pickup_queue = PickupQueue()
        self.undo_stack = OperationStack()

    def add_parcel(self, parcel: Parcel, record_undo: bool = True) -> None:
        parcel.pickup_code = parcel.pickup_code.upper()
        if self.parcels.find(parcel.pickup_code) is not None:
            raise ValueError(f"取件码 {parcel.pickup_code} 已存在")
        self.parcels.append(parcel)
        self.code_index.insert(parcel)
        if record_undo:
            self.undo_stack.push(
                UndoAction(
                    "add",
                    parcel.pickup_code,
                    f"添加快递 {parcel.pickup_code}（{parcel.recipient}）",
                )
            )

    def delete_parcel(self, pickup_code: str) -> Parcel:
        code = pickup_code.upper()
        parcel = self.parcels.find(code)
        if parcel is None:
            raise ValueError("未找到该快递")
        if self.pickup_queue.contains(code):
            raise ValueError("该快递仍在取件队列中，请先处理取件请求")
        removed = self.parcels.remove(code)
        self.code_index.delete(code)
        assert removed is not None
        self.undo_stack.push(
            UndoAction(
                "delete",
                code,
                f"删除快递 {code}（{removed.recipient}）",
                parcel_snapshot=removed.clone(),
            )
        )
        return removed

    def request_pickup(self, pickup_code: str) -> int:
        code = pickup_code.upper()
        parcel = self.parcels.find(code)
        if parcel is None:
            raise ValueError("未找到该快递")
        if parcel.status != PENDING:
            raise ValueError("该快递已取件，不能重复登记")
        if self.pickup_queue.contains(code):
            raise ValueError("该快递已经在取件队列中")
        self.pickup_queue.enqueue(code)
        self.undo_stack.push(
            UndoAction("queue_add", code, f"登记取件请求 {code}")
        )
        return self.pickup_queue.size

    def process_next_pickup(self) -> Parcel:
        if self.pickup_queue.is_empty():
            raise ValueError("当前没有等待处理的取件请求")
        code = self.pickup_queue.dequeue()
        parcel = self.parcels.find(code)
        if parcel is None or parcel.status != PENDING:
            self.pickup_queue.enqueue_front(code)
            raise ValueError("队列记录与快递状态不一致，操作已取消")
        previous = parcel.clone()
        parcel.status = PICKED_UP
        self.undo_stack.push(
            UndoAction(
                "pickup",
                code,
                f"处理取件 {code}（{parcel.recipient}）",
                parcel_snapshot=previous,
            )
        )
        return parcel

    def update_location(self, pickup_code: str, new_location: str) -> Parcel:
        code = pickup_code.upper()
        parcel = self.parcels.find(code)
        if parcel is None:
            raise ValueError("未找到该快递")
        previous_location = parcel.shelf
        parcel.shelf = new_location
        self.undo_stack.push(
            UndoAction(
                "location",
                code,
                f"修改货架位置 {code}：{previous_location} -> {new_location}",
                previous_location=previous_location,
            )
        )
        return parcel

    def undo(self) -> str:
        action = self.undo_stack.pop()
        code = action.pickup_code
        if action.action_type == "add":
            self.parcels.remove(code)
            self.code_index.delete(code)
            return f"已撤销：{action.description}"
        if action.action_type == "delete":
            if action.parcel_snapshot is None:
                raise RuntimeError("删除操作缺少快照")
            if self.parcels.find(code) is not None:
                raise RuntimeError("无法撤销，取件码已再次出现")
            restored = action.parcel_snapshot.clone()
            self.parcels.append(restored)
            self.code_index.insert(restored)
            return f"已撤销：{action.description}，快递已恢复"
        if action.action_type == "queue_add":
            self.pickup_queue.remove(code)
            return f"已撤销：{action.description}"
        if action.action_type == "pickup":
            parcel = self.parcels.find(code)
            if parcel is None or action.parcel_snapshot is None:
                raise RuntimeError("无法撤销取件操作")
            parcel.status = action.parcel_snapshot.status
            self.pickup_queue.enqueue_front(code)
            return f"已撤销：{action.description}，并恢复到队首"
        if action.action_type == "location":
            parcel = self.parcels.find(code)
            if parcel is None or action.previous_location is None:
                raise RuntimeError("无法撤销货架修改")
            parcel.shelf = action.previous_location
            return f"已撤销：{action.description}"
        raise RuntimeError("未知的撤销操作")

    def search_in_bst(self, pickup_code: str) -> Optional[Parcel]:
        return self.code_index.search(pickup_code.upper())

    def linear_search(self, keyword: str) -> list[Parcel]:
        needle = keyword.strip().casefold()
        if not needle:
            return []
        matches: list[Parcel] = []
        for parcel in self.parcels.to_list():
            searchable = " ".join(
                (
                    parcel.pickup_code,
                    parcel.recipient,
                    parcel.phone,
                    parcel.courier,
                    parcel.shelf,
                    parcel.status,
                )
            ).casefold()
            if needle in searchable:
                matches.append(parcel)
        return matches

    def sorted_recent(self) -> list[Parcel]:
        return insertion_sort_recent(self.parcels.to_list())


def display_width(text: str) -> int:
    return sum(
        2 if unicodedata.east_asian_width(character) in ("W", "F") else 1
        for character in text
    )


def pad_text(text: str, width: int) -> str:
    return text + " " * max(0, width - display_width(text))


def format_parcels(parcels: Iterable[Parcel], empty_text: str = "暂无记录") -> str:
    items = list(parcels)
    widths = (18, 10, 14, 10, 10, 8, 18)
    headers = ("取件码", "收件人", "手机号", "快递公司", "货架", "状态", "入库时间")
    lines = ["  ".join(pad_text(value, width) for value, width in zip(headers, widths))]
    lines.append("-" * display_width(lines[0]))
    if not items:
        lines.append(empty_text)
        return "\n".join(lines)
    for parcel in items:
        values = (
            parcel.pickup_code,
            parcel.recipient,
            parcel.phone,
            parcel.courier,
            parcel.shelf,
            parcel.status,
            parcel.inbound_time,
        )
        lines.append(
            "  ".join(pad_text(value, width) for value, width in zip(values, widths))
        )
    return "\n".join(lines)


def validate_pickup_code(value: str) -> str:
    code = value.strip().upper()
    if not re.fullmatch(r"[A-Z0-9-]{4,20}", code):
        raise ValueError("取件码只能包含字母、数字和连字符，长度为 4～20 位")
    return code


def validate_phone(value: str) -> str:
    phone = value.strip()
    if not re.fullmatch(r"\d{7,15}", phone):
        raise ValueError("手机号应为 7～15 位数字")
    return phone


def validate_time(value: str) -> str:
    text = value.strip()
    try:
        parsed = datetime.strptime(text, "%Y-%m-%d %H:%M")
    except ValueError as error:
        raise ValueError("时间格式应为 YYYY-MM-DD HH:MM") from error
    return parsed.strftime("%Y-%m-%d %H:%M")


def ask_nonempty(prompt: str) -> str:
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("输入不能为空，请重新输入。")


def ask_optional(prompt: str, default: str) -> str:
    value = input(f"{prompt}（直接回车使用 {default}）：").strip()
    return value or default


def add_demo_data(station: ParcelStation) -> tuple[int, int]:
    demo_rows = [
        ("SF2026001", "张晨", "13800000001", "顺丰", "A-01", "2026-12-30 09:10"),
        ("YT2026002", "李雨", "13800000002", "圆通", "B-02", "2026-12-30 09:25"),
        ("JD2026003", "王浩", "13800000003", "京东", "C-03", "2026-12-30 10:05"),
        ("ZT2026004", "陈欣", "13800000004", "中通", "A-04", "2026-12-30 10:40"),
        ("SF2026005", "赵宁", "13800000005", "顺丰", "B-05", "2026-12-30 11:15"),
        ("YD2026006", "周然", "13800000006", "韵达", "C-06", "2026-12-30 11:50"),
    ]
    added = 0
    skipped = 0
    for row in demo_rows:
        if station.parcels.find(row[0]) is not None:
            skipped += 1
            continue
        station.add_parcel(Parcel(*row), record_undo=False)
        added += 1
    return added, skipped


def command_add(station: ParcelStation) -> None:
    print("\n【添加快递】")
    pickup_code = validate_pickup_code(ask_nonempty("取件码："))
    recipient = ask_nonempty("收件人：")
    phone = validate_phone(ask_nonempty("手机号："))
    courier = ask_nonempty("快递公司：")
    shelf = ask_nonempty("货架位置：")
    default_time = datetime.now().strftime("%Y-%m-%d %H:%M")
    inbound_time = validate_time(ask_optional("入库时间", default_time))
    parcel = Parcel(pickup_code, recipient, phone, courier, shelf, inbound_time)
    station.add_parcel(parcel)
    print(f"添加成功：{pickup_code}，{recipient}，货架 {shelf}")


def command_bst_search(station: ParcelStation) -> None:
    code = validate_pickup_code(input("\n请输入要查询的取件码："))
    parcel = station.search_in_bst(code)
    print()
    if parcel is None:
        print("二叉搜索树中未找到该取件码。")
    else:
        print(format_parcels([parcel]))
        binary_result = binary_search_by_code(station.parcels.to_list(), code)
        print("二分查找交叉验证：", "找到" if binary_result else "未找到")


def command_linear_search(station: ParcelStation) -> None:
    keyword = ask_nonempty("\n请输入姓名、手机号、快递公司、货架或状态关键字：")
    matches = station.linear_search(keyword)
    print()
    print(format_parcels(matches, "没有匹配的快递。"))
    print(f"共找到 {len(matches)} 条记录。")


def command_queue(station: ParcelStation) -> None:
    print("\n【当前取件队列（队首在前）】")
    codes = station.pickup_queue.to_list()
    if not codes:
        print("队列为空。")
        return
    for order, code in enumerate(codes, start=1):
        parcel = station.parcels.find(code)
        recipient = parcel.recipient if parcel else "记录缺失"
        print(f"{order:>2}. {code}  {recipient}")


def command_history(station: ParcelStation) -> None:
    actions = station.undo_stack.actions_top_first()
    print("\n【操作历史（最近操作在前）】")
    if not actions:
        print("暂无操作记录。")
        return
    for index, action in enumerate(actions, start=1):
        print(f"{index:>2}. {action.description}")


def print_menu() -> None:
    print(
        """
================ 校园快递驿站管理系统 ================
 1. 添加快递                  2. 查看全部（按入库时间排序）
 3. 按取件码查询（BST）       4. 综合查找（线性查找）
 5. 登记取件请求（入队）      6. 查看取件队列
 7. 处理下一件取件（出队）    8. 修改货架位置
 9. 撤销最近操作              10. 查看操作历史
11. 删除快递                  12. 载入演示数据
 0. 退出
======================================================"""
    )


def main() -> None:
    station = ParcelStation()
    print("欢迎使用校园快递驿站管理系统。首次演示可先选择 12 载入演示数据。")
    while True:
        print_menu()
        choice = input("请选择功能：").strip()
        try:
            if choice == "0":
                print("已退出系统。")
                break
            if choice == "1":
                command_add(station)
            elif choice == "2":
                print("\n【全部快递（最新入库在前，插入排序）】")
                print(format_parcels(station.sorted_recent()))
            elif choice == "3":
                command_bst_search(station)
            elif choice == "4":
                command_linear_search(station)
            elif choice == "5":
                code = validate_pickup_code(input("\n请输入要登记取件的快递码："))
                position = station.request_pickup(code)
                print(f"登记成功，{code} 当前排在第 {position} 位。")
            elif choice == "6":
                command_queue(station)
            elif choice == "7":
                parcel = station.process_next_pickup()
                print(
                    f"\n取件完成：{parcel.pickup_code}，{parcel.recipient}，"
                    f"状态更新为“{parcel.status}”。"
                )
                print("如需撤销本次取件，可选择功能 9。")
            elif choice == "8":
                code = validate_pickup_code(input("\n请输入取件码："))
                new_location = ask_nonempty("新货架位置：")
                parcel = station.update_location(code, new_location)
                print(f"修改成功：{parcel.pickup_code} 已移至 {parcel.shelf}。")
            elif choice == "9":
                print("\n" + station.undo())
            elif choice == "10":
                command_history(station)
            elif choice == "11":
                code = validate_pickup_code(input("\n请输入要删除的取件码："))
                parcel = station.delete_parcel(code)
                print(f"已删除 {parcel.pickup_code}（{parcel.recipient}），可撤销恢复。")
            elif choice == "12":
                added, skipped = add_demo_data(station)
                print(f"\n演示数据载入完成：新增 {added} 条，跳过 {skipped} 条。")
            else:
                print("没有该菜单项，请输入 0～12。")
        except (ValueError, IndexError, RuntimeError) as error:
            print(f"操作失败：{error}")
        except (KeyboardInterrupt, EOFError):
            print("\n输入已结束，系统退出。")
            break


if __name__ == "__main__":
    main()
