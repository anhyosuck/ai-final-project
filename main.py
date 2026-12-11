# -*- coding: utf-8 -*-
"""기록 CSV를 읽고 분류별 집계, 검색, CSV 내보내기를 제공한다.

실행 예:
    py -3 main.py
    py -3 main.py --category 쇼핑
    py -3 main.py --export 분류별_요약.csv
"""
import argparse
import csv

import config


def 읽기(경로):
    """CSV 파일을 읽어 사전 목록으로 돌려준다."""
    행들 = []
    with open(경로, encoding="utf-8") as f:
        for 행 in csv.DictReader(f):
            행들.append(행)
    return 행들


def 정제(행들, 설정):
    """쓸 수 없는 행을 걸러 내고 (날짜, 분류, 수치) 목록으로 바꾼다."""
    남김 = []
    버림 = {"수치가 비어 있음": 0, "숫자가 아님": 0, "범위 밖": 0}

    for 행 in 행들:
        분류 = 행[설정["분류열"]]
        원값 = 행[설정["수치열"]]

        if 원값 is None or 원값.strip() == "":
            버림["수치가 비어 있음"] += 1
            continue

        try:
            값 = int(원값)
        except ValueError:
            버림["숫자가 아님"] += 1
            continue

        if 값 > 설정["최댓값"]:
            버림["범위 밖"] += 1
            continue

        남김.append((행[설정["날짜열"]], 분류, 값))

    return 남김, 버림


def 묶기(남김):
    """분류별 합계, 건수, 최댓값을 한 번에 구한다."""
    결과 = {}
    for 날짜, 분류, 값 in 남김:
        if 분류 not in 결과:
            결과[분류] = [0, 0, 값]
        결과[분류][0] += 값
        결과[분류][1] += 1
        if 값 > 결과[분류][2]:
            결과[분류][2] = 값
    return 결과


def 분류_찾기(남김, 검색어):
    """분류 이름에 검색어가 포함된 행만 돌려준다."""
    return [행 for 행 in 남김 if 검색어 in 행[1]]


def 결과_내보내기(남김, 경로):
    """분류별 집계 결과를 UTF-8 CSV 파일로 저장한다."""
    묶음 = 묶기(남김)
    with open(경로, "w", encoding="utf-8-sig", newline="") as 파일:
        쓰기 = csv.writer(파일)
        쓰기.writerow(["분류", "합계", "건수", "최댓값"])
        for 분류 in sorted(묶음, key=lambda k: -묶음[k][0]):
            합계, 건수, 최댓값 = 묶음[분류]
            쓰기.writerow([분류, 합계, 건수, 최댓값])


def 표_찍기(제목, 표, 단위=""):
    """분류별 값을 큰 순서로 출력한다."""
    print()
    print("[%s]" % 제목)
    for 분류 in sorted(표, key=lambda k: -표[k]):
        print("  %-12s %10s %s" % (
            분류, format(표[분류], ","), 단위))


def 분석하고_출력하기(남김, 설정):
    """분류별 합계 · 건수 · 최댓값과 전체 평균을 화면에 찍는다."""
    단위 = 설정["단위"]
    묶음 = 묶기(남김)

    표_찍기("분류별 합계", {k: v[0] for k, v in 묶음.items()}, 단위)
    표_찍기("분류별 건수", {k: v[1] for k, v in 묶음.items()}, "건")
    표_찍기("분류별 최댓값", {k: v[2] for k, v in 묶음.items()}, 단위)

    print()
    if len(남김) > 0:
        전체합 = 0
        for 날짜, 분류, 값 in 남김:
            전체합 += 값
        print("전체 평균: %.1f %s" % (전체합 / len(남김), 단위))
    else:
        print("전체 평균: 분석할 행이 없습니다")


def main(argv=None):
    parser = argparse.ArgumentParser(description="분류별 기록을 분석합니다.")
    parser.add_argument(
        "--category",
        metavar="검색어",
        help="분류 이름에 포함된 문자열로 결과를 찾습니다.",
    )
    parser.add_argument(
        "--export",
        metavar="파일",
        help="전체 분류별 집계를 지정한 CSV 파일로 저장합니다.",
    )
    args = parser.parse_args(argv)
    if args.category is not None and not args.category.strip():
        parser.error("--category 검색어는 비워 둘 수 없습니다.")
    if args.export is not None and not args.export.strip():
        parser.error("--export 파일 경로는 비워 둘 수 없습니다.")

    설정 = config.설정()
    print("=== %s 분석 ===" % 설정["이름"])

    행들 = 읽기(설정["파일"])
    print("읽은 행 수: %d" % len(행들))

    남김, 버림 = 정제(행들, 설정)
    print("분석할 행 수: %d" % len(남김))
    print("버린 행 수: %d  (%s)" % (
        sum(버림.values()),
        " · ".join("%s %d" % (k, v) for k, v in 버림.items())))

    if args.category is None:
        분석하고_출력하기(남김, 설정)
    else:
        찾은_행 = 분류_찾기(남김, args.category.strip())
        if 찾은_행:
            분석하고_출력하기(찾은_행, 설정)
        else:
            print("일치하는 분류가 없습니다: %s" % args.category)

    if args.export is not None:
        결과_내보내기(남김, args.export)
        print("분류별 요약을 저장했습니다: %s" % args.export)


if __name__ == "__main__":
    main()
