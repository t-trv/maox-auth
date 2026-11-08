"""Đánh giá điều kiện chính sách (thuần hàm, không cần DB)."""
from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from app.domains.access.engine import eval_condition, make_ctx

TZ = ZoneInfo("Asia/Ho_Chi_Minh")


def ctx(hm="10:00", ip=None, day=2):  # 2026-11-02 là Thứ 2
    h, m = map(int, hm.split(":"))
    return make_ctx(ip, datetime(2026, 11, day, h, m, tzinfo=TZ))


def rule(attr, op, value):
    return {"attr": attr, "op": op, "value": value}


@pytest.mark.parametrize("hm,op,expected", [("10:00", "between", True), ("08:00", "between", True), ("17:00", "between", False),
                                            ("10:00", "not_between", False), ("20:00", "not_between", True)])
def test_time_range(hm, op, expected):
    assert eval_condition({"all": [rule("time", op, ["08:00", "17:00"])]}, ctx(hm)) is expected


def test_time_range_across_midnight():
    c = {"all": [rule("time", "between", ["22:00", "06:00"])]}
    assert eval_condition(c, ctx("23:30")) and eval_condition(c, ctx("05:59"))
    assert not eval_condition(c, ctx("12:00"))


def test_weekday():
    c = {"all": [rule("weekday", "in", [1, 2, 3, 4, 5])]}
    assert eval_condition(c, ctx(day=2))      # Thứ 2
    assert not eval_condition(c, ctx(day=8))  # Chủ nhật
    assert eval_condition({"all": [rule("weekday", "not_in", [7])]}, ctx(day=2))


def test_ip_cidr_and_missing_ip():
    c = {"all": [rule("ip", "in", ["10.0.0.0/24"])]}
    assert eval_condition(c, ctx(ip="10.0.0.5"))
    assert not eval_condition(c, ctx(ip="10.0.1.5"))
    assert not eval_condition(c, ctx(ip=None))  # thiếu IP -> điều kiện sai
    assert not eval_condition({"all": [rule("ip", "not_in", ["10.0.0.0/24"])]}, ctx(ip=None))


def test_all_vs_any_and_empty():
    yes, no = rule("weekday", "in", [1]), rule("weekday", "in", [7])
    assert eval_condition({"all": [yes, no]}, ctx()) is False
    assert eval_condition({"any": [yes, no]}, ctx()) is True
    assert eval_condition({}, ctx()) is True      # rỗng = luôn đúng
    assert eval_condition({"foo": []}, ctx()) is False


def test_malformed_rule_is_false():
    assert eval_condition({"all": [rule("time", "between", ["bad"])]}, ctx()) is False
    assert eval_condition({"all": [rule("ip", "in", ["not-a-cidr"])]}, ctx(ip="10.0.0.1")) is False
