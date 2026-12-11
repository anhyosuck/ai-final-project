import csv

import pytest

import config
from main import 결과_내보내기, 분류_찾기, main, 읽기, 정제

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


def test_분류_찾기는_부분문자열에_맞는_행만_반환한다():
    남김 = [
        ("2026-03-02", "쇼핑", 15000),
        ("2026-03-03", "교육", 2000),
        ("2026-03-04", "쇼핑", 3000),
    ]
    assert 분류_찾기(남김, "쇼") == [
        ("2026-03-02", "쇼핑", 15000),
        ("2026-03-04", "쇼핑", 3000),
    ]


def test_결과_내보내기는_분류별_집계를_합계순_csv로_저장한다(tmp_path):
    남김 = [
        ("2026-03-02", "쇼핑", 15000),
        ("2026-03-03", "교육", 2000),
        ("2026-03-04", "쇼핑", -5000),
    ]
    경로 = tmp_path / "summary.csv"

    결과_내보내기(남김, 경로)

    with open(경로, encoding="utf-8-sig", newline="") as 파일:
        저장된_행들 = list(csv.reader(파일))
    assert 저장된_행들 == [
        ["분류", "합계", "건수", "최댓값"],
        ["쇼핑", "10000", "2", "15000"],
        ["교육", "2000", "1", "2000"],
    ]


def test_명령행에서_분류찾기와_csv내보내기를_함께_사용한다(tmp_path, capsys):
    경로 = tmp_path / "summary.csv"

    main(["--category", "쇼핑", "--export", str(경로)])

    출력 = capsys.readouterr().out
    assert "쇼핑" in 출력
    assert "교육" not in 출력
    assert 경로.exists()


def test_없는_분류를_찾으면_안내한다(capsys):
    main(["--category", "없는분류"])
    assert "일치하는 분류가 없습니다: 없는분류" in capsys.readouterr().out