"""Two proofs launched together do not compile the Lean model at the same time."""

import threading
import time
from pathlib import Path

from cobolean.proving import alone


def test_the_second_waits_for_the_first(tmp_path: Path) -> None:
    events = []

    def second() -> None:
        with alone(tmp_path):
            events.append("second")

    # GIVEN a proof that compiles the model
    with alone(tmp_path):
        other = threading.Thread(target=second)
        # WHEN another one starts
        other.start()
        time.sleep(0.2)
        events.append("first")
    other.join(timeout=30)
    # THEN it waits for its turn
    assert events == ["first", "second"]
