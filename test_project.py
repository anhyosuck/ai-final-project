import pytest

import config
from main import 읽기, 정제

설정 = config.DOMAINS["소비기록"]


def 행(금액, 분류="쇼핑"):
    return {"날짜": "2026-03-02", "분류": 분류, "금액": 금액}


def test_정상_행은_남는다():
    남김, 버림 = 정제([행("15000")], 설정)
    assert 남김 == [("2026-03-02", "쇼핑", 15000)]


def test_빈_금액은_버린다():
    남김, 버림 = 정제([행("")], 설정)
    assert 남김 == []
    assert 버림["수치가 비어 있음"] == 1


@pytest.mark.parametrize("값, 남는가", [
    ("0", True), ("1", True), ("499999", True), ("500000", True), ("500001", False),
])
def test_경계값_500000은_유효하다(값, 남는가):
    남김, 버림 = 정제([행(값)], 설정)
    assert (len(남김) == 1) == 남는가


def test_환불_음수는_버리지_않고_합계에_들어간다():
    남김, 버림 = 정제([행("10000"), 행("-3000")], 설정)
    assert len(남김) == 2
    assert sum(값 for 날짜, 분류, 값 in 남김) == 7000
    assert 버림["범위 밖"] == 0


def test_없는_파일은_오류를_낸다():
    with pytest.raises(FileNotFoundError):
        읽기("data/없는파일.csv")