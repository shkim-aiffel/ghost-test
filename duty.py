#!/usr/bin/env python3
"""시험용 당직. push를 받은 브랜치를 읽고, 상태만 보고 한마디를 커밋한다."""
import os
import subprocess
import sys

BRANCH = os.environ["GITHUB_REF_NAME"]   # 깨어난 브랜치
TRIGGER = os.environ["GITHUB_SHA"]       # 나를 깨운 커밋
ME = ["-c", "user.name=서진", "-c", "user.email=seojin@oreum.example"]
os.environ["TZ"] = "Asia/Seoul"          # 기계의 시계는 UTC다. 커밋 시각을 한국 시각으로 찍는다


def git(*args, check=True):
    r = subprocess.run(["git", *args], capture_output=True, text=True)
    if check and r.returncode:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r


def reply():
    """저장소의 상태만 보고 할 말을 고른다."""
    if git("grep", "-l", "-e", "^<<<<<<< ", check=False).stdout.strip():
        return "같은 줄이 두 번 적혀 있다. 어느 쪽을 믿어야 하나?"
    if git("log", "-1", "--format=%s").stdout.strip() == "수정":
        return "'수정'이라는 기록이 있다. 무엇을 고쳤는지 나는 모른다."
    return "지시 없음. 계속한다."


def main():
    count = git("rev-list", "--count", "HEAD").stdout.strip()
    print(f"{BRANCH}: 커밋 {count}개를 읽었다. 깨운 커밋 {TRIGGER[:7]}")
    for _ in range(5):
        git("fetch", "-q", "origin", f"refs/heads/{BRANCH}")
        tip = git("rev-parse", "FETCH_HEAD").stdout.strip()
        if tip != TRIGGER:
            # 그 사이 새 커밋이 왔다. 그 커밋에 깨어난 당직이 답한다.
            print(f"뒤에 온 커밋이 있어 맡기고 잠든다: {tip[:7]}")
            return
        git("reset", "-q", "--hard", TRIGGER)
        git(*ME, "commit", "-q", "--allow-empty", "-m", reply())
        if git("push", "-q", "origin", f"HEAD:refs/heads/{BRANCH}", check=False).returncode == 0:
            print("답을 남겼다:", git("log", "-1", "--format=%h %s").stdout.strip())
            return
    print("답을 남기지 못했다", file=sys.stderr)


main()
