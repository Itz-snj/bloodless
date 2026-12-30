"""Kills a real `bloodless undo` partway, then the next undo too, and checks a third restores every file.

Usage: python3 kill_test.py [path to bloodless] [rounds]
"""
import os, random, signal, subprocess, sys, tempfile

BIN = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "bloodless")
ROUNDS = int(sys.argv[2]) if len(sys.argv) > 2 else 10
N = 5000


def parked(d): return sum(n.endswith(".tmp") for n in os.listdir(d))
def starting(d, letter): return sum(n.startswith(letter) for n in os.listdir(d))


def kill_when(args, ready):
    """Starts bloodless and kills it with SIGKILL once `ready()`. Returns whether the kill landed."""
    p = subprocess.Popen([BIN, *args], stdout=subprocess.DEVNULL)
    while p.poll() is None and not ready():
        pass
    p.kill()
    return p.wait() == -signal.SIGKILL


landed = failed = 0
for i in range(ROUNDS):
    with tempfile.TemporaryDirectory() as d:
        want = {f"f{n:04}.txt": str(n) for n in range(N)}
        for name, text in want.items():
            with open(os.path.join(d, name), "w") as f:
                f.write(text)
        rename = [d, "--find", "f", "--replace", "g", "--apply"]
        at = [random.randrange(1, N) for _ in range(3)]
        if i % 2:  # in every other round the rename is killed as well
            kill_when(rename, lambda: starting(d, "g") >= at[0])
        else:
            subprocess.run([BIN, *rename], stdout=subprocess.DEVNULL, check=True)
        goal = parked(d) + max(1, (N - parked(d)) * at[1] // N)
        first = kill_when(["undo", d], lambda: parked(d) >= goal or starting(d, "f")) and parked(d) > 0
        second = kill_when(["undo", d], lambda: starting(d, "f") >= at[2]) and parked(d) > 0
        landed += first and second
        done = subprocess.run([BIN, "undo", d], stdout=subprocess.DEVNULL).returncode == 0
        got = {n: open(os.path.join(d, n)).read() for n in os.listdir(d)}
        failed += not (done and got == want)
print(f"{ROUNDS} rounds of {N} files: undo was killed twice in {landed}, and failed to restore every file in {failed}")
sys.exit(1 if failed or not landed else 0)
