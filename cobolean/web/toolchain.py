"""Says which languages and proofs this computer can offer, in plain words."""

from cobolean.installed import installed

LABELS = {"python": "Python", "java": "Java", "rust": "Rust"}
LEAN = "Lean 4 is not installed. Get it from https://lean-lang.org/install, then restart Cobolean."
JAVA = "A Java 21 JDK is not installed."
RUST = "Rust is not installed."
#: programs that a proof needs, by target, and what to say when one is missing
NEEDS = {"python": {"lake": LEAN}, "java": {"lake": LEAN, "javac": JAVA, "java": JAVA}, "rust": {"lake": LEAN, "cargo": RUST, "rustc": RUST}}


def languages() -> list[dict[str, object]]:
    """Writing a program needs nothing more than Python; only the proof needs other programs."""
    return [
        {
            "id": target,
            "label": label,
            "experimental": target == "rust",
            "proof_missing": next((reason for program, reason in NEEDS[target].items() if not installed(program)), ""),
        }
        for target, label in LABELS.items()
    ]
