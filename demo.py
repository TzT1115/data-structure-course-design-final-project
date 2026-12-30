from __future__ import annotations

from main import ParcelStation, add_demo_data, format_parcels


def section(title: str) -> None:
    print(f"\n[{title}]")


def main() -> None:
    station = ParcelStation()
    added, _ = add_demo_data(station)
    print(f"校园快递驿站管理系统演示：已载入 {added} 条快递记录")

    section("链表 + 插入排序：全部快递按入库时间从新到旧")
    print(format_parcels(station.sorted_recent()))

    section("队列：登记取件请求（先进先出）")
    station.request_pickup("SF2026001")
    station.request_pickup("YT2026002")
    station.request_pickup("JD2026003")
    print("队列顺序：", " -> ".join(station.pickup_queue.to_list()))

    section("出队并更新状态")
    parcel = station.process_next_pickup()
    print(
        f"已处理：{parcel.pickup_code}，收件人：{parcel.recipient}，"
        f"状态：{parcel.status}"
    )
    print("剩余队列：", " -> ".join(station.pickup_queue.to_list()))

    section("栈：撤销最近一次取件")
    print(station.undo())
    restored = station.search_in_bst("SF2026001")
    print(
        f"恢复结果：{restored.pickup_code}，状态：{restored.status}，"
        f"队列首位：{station.pickup_queue.to_list()[0]}"
    )

    section("二叉搜索树 + 二分查找：按取件码查询")
    found = station.search_in_bst("SF2026005")
    print(
        f"BST 查询：{found.pickup_code}，收件人：{found.recipient}，"
        f"货架：{found.shelf}"
    )

    section("线性查找：按快递公司综合筛选")
    matches = station.linear_search("顺丰")
    print(format_parcels(matches))
    print(f"匹配记录数：{len(matches)}")

    section("删除与撤销恢复")
    removed = station.delete_parcel("YD2026006")
    print(f"已删除：{removed.pickup_code}，当前记录数：{station.parcels.size}")
    print(station.undo())
    print(f"恢复后记录数：{station.parcels.size}")


if __name__ == "__main__":
    main()
