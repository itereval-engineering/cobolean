"""What the page shows must be what the command line does."""

import io
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from typing import Any

import pytest

from cobolean.web import bank


@pytest.mark.parametrize("name", ["PAYROLL.cbl", "LOAN.cbl", "STOCK.cbl", "BADDATA.cbl"])
def test_the_page_shows_the_text_of_the_command(client: Any, cobolean: Any, folder: Path, tmp_path_factory: Any, name: str) -> None:
    """The proof is about that text: another one would not be covered."""
    # GIVEN a program that the command translates
    output = tmp_path_factory.mktemp("out")
    assert cobolean(folder / name, "-o", output).returncode == 0
    # WHEN the page translates it
    result = client.post("/api/translate", file=f"folder/{name}", target="python")
    # THEN both texts are the same, and every line has its place in the map
    assert result["text"] == (output / result["name"]).read_text(encoding="utf-8")
    assert len(result["lines"]) == len(result["text"].split("\n")) or len(result["lines"]) == len(result["text"].splitlines())


@pytest.mark.parametrize("target", ["python", "java"])
def test_lines_lead_to_the_statement_they_translate(client: Any, target: str) -> None:
    """A wrong link would mislead the reader more than no link."""
    # GIVEN a program where each text is displayed once, WHEN it is translated
    result = client.post("/api/translate", file="folder/PAYROLL.cbl", target=target)
    source = client.server.service.workspace.source("folder/PAYROLL.cbl")["text"].split("\n")
    # THEN the line that displays a text leads to the COBOL line with the same text
    for text in ('"PAY TOO LARGE"', '"PAY "'):
        line = next(n for n, words in zip(result["lines"], result["text"].split("\n"), strict=False) if text in words)
        assert text in source[line - 1]


def test_the_text_on_screen_is_used_and_the_file_is_untouched(client: Any, folder: Path) -> None:
    """People try changes here: their source must not change behind their back."""
    # GIVEN a program changed on the page
    before = (folder / "LOAN.cbl").read_bytes()
    text = before.decode().replace("VALUE 12000", "VALUE 6000")
    # WHEN it runs
    job = client.job("/api/run", file="folder/LOAN.cbl", text=text)
    # THEN the change counts, and the folder is as before
    assert "TOTAL INTEREST    892.50" in job["result"]["stdout"]
    assert (folder / "LOAN.cbl").read_bytes() == before


def test_a_run_works_on_copies(client: Any, folder: Path) -> None:
    """A program that writes its files next to the source could destroy real data."""
    # GIVEN a program that reads one file and writes another
    before = {p.name: p.read_bytes() for p in folder.iterdir()}
    # WHEN it runs
    result = client.job("/api/run", file="folder/STOCK.cbl")["result"]
    # THEN the page shows what it wrote, and the folder is as before
    assert (result["code"], result["stdout"], result["copied"]) == (0, "0005 ITEMS READ, 0003 TO ORDER\n", ["STOCK.DAT"])
    assert [f["name"] for f in result["files"]] == ["ORDERS.TXT"]
    assert {p.name: p.read_bytes() for p in folder.iterdir()} == before


def test_a_run_cannot_leave_its_folder(client: Any, folder: Path) -> None:
    """The file names of a COBOL program are data that nobody checked."""
    # GIVEN a program that writes to a path outside
    text = (folder / "STOCK.cbl").read_text(encoding="utf-8").replace('"ORDERS.TXT"', '"../OUT.TXT"')
    # WHEN it runs
    result = client.job("/api/run", file="folder/STOCK.cbl", text=text)["result"]
    # THEN it is stopped before it creates the file
    assert result["code"] == 78
    assert not list(client.server.service.results.rglob("OUT.TXT"))


def test_a_case_outside_the_model_stops_with_its_code(client: Any) -> None:
    """The page explains code 77, so the code must reach it."""
    # GIVEN a program that adds to a field without digits, WHEN it runs
    result = client.job("/api/run", file="folder/BADDATA.cbl")["result"]
    # THEN it stops and says why
    assert result["code"] == 77
    assert "OUT OF MODEL" in result["stderr"]


def test_a_refused_program_is_explained_and_never_runs(client: Any) -> None:
    """There is no partial translation."""
    # GIVEN a program with a floating-point field, WHEN it is translated and run
    result = client.post("/api/translate", file="folder/REFUSED.cbl")
    job = client.job("/api/run", file="folder/REFUSED.cbl")
    # THEN the page has the exact line, and nothing ran
    assert (result["status"], result["causes"][0]["places"]) == ("refused", [{"file": 0, "line": 6}])
    assert "text" not in result
    assert "refused" in job["error"]


def test_a_survey_has_one_row_for_each_program(client: Any) -> None:
    """A program that is left out would make the total wrong."""
    # GIVEN a folder of six programs, WHEN it is surveyed
    rows = client.job("/api/survey", collection="folder")["rows"]
    # THEN each has a result, and the refused ones a cause
    assert {r["id"].split("/")[1]: r["status"] for r in rows} == {
        **dict.fromkeys(["PAYROLL.cbl", "LOAN.cbl", "STOCK.cbl", "BADDATA.cbl"], "translated"),
        **dict.fromkeys(["REFUSED.cbl", "CUSTOMER.cbl"], "refused"),
    }
    assert all(r["causes"] for r in rows if r["status"] == "refused")


def test_the_download_runs_on_its_own(client: Any, tmp_path_factory: Any) -> None:
    """Its user may not have Cobolean."""
    # GIVEN the downloaded archive
    _, _, data = client.raw("POST", "/api/export", {"file": "folder/LOAN.cbl", "target": "python", "proof": "prove-1"})
    place = tmp_path_factory.mktemp("zip")
    zipfile.ZipFile(io.BytesIO(data)).extractall(place)
    # WHEN the program runs from there
    done = subprocess.run([sys.executable, "loan.py"], cwd=place / "loan", capture_output=True, text=True, encoding="utf-8", check=False)
    # THEN it works, and nothing claims a proof that was not made
    assert "TOTAL INTEREST  1,785.00" in done.stdout
    assert "Not proved" in (place / "loan" / "READ-ME.txt").read_text(encoding="utf-8")
    assert not list(place.rglob("*.lean"))


@pytest.mark.skipif(not shutil.which("lake"), reason="Lean is not installed")
@pytest.mark.timeout(1200)
def test_the_proof_is_about_the_text_on_screen(client: Any) -> None:
    """The green verdict must never cover another text."""
    # GIVEN a translation, WHEN Lean checks it
    shown = client.post("/api/translate", file="folder/PAYROLL.cbl")
    job = client.job("/api/prove", file="folder/PAYROLL.cbl")
    # THEN it is accepted, for that very text, and the archive holds the proof
    assert (job["result"]["status"], job["result"]["sha256"]) == ("proved", shown["sha256"])
    _, _, data = client.raw("POST", "/api/export", {"file": "folder/PAYROLL.cbl", "proof": job["id"]})
    assert "payroll/payroll.lean" in zipfile.ZipFile(io.BytesIO(data)).namelist()


@pytest.mark.skipif(not shutil.which("lake"), reason="Lean is not installed")
@pytest.mark.timeout(1200)
@pytest.mark.parametrize("changed", ["screen", "copybook"])
def test_a_proof_does_not_cover_other_sources(client: Any, folder: Path, changed: str) -> None:
    """Two sources can give the same translation: the verdict must still name the one that Lean checked."""
    # GIVEN a program with a copybook, translated
    text = (folder / "LOAN.cbl").read_text(encoding="utf-8").replace("01 WORK.", "01 WORK. COPY PART.", 1)
    text = text.replace("   05 PART         PIC 9(7)V99  COMP-3.\n", "\n").replace("COPY PART.\n", "\n           COPY PARTS.\n")
    book = folder / "PARTS.cpy"
    book.write_text("          05 PART  PIC 9(7)V99 COMP-3.\n", encoding="utf-8")
    shown = client.post("/api/translate", file="folder/LOAN.cbl", text=text)
    assert shown["status"] == "translated", shown
    # WHEN one of its sources changes, without any effect on the translation, and Lean checks it
    if changed == "screen":
        text = text.replace("Repays", "Pays back")
    else:
        book.write_text("          05 PART  PIC 9(07)V9(2) COMP-3.\n", encoding="utf-8")
    result = client.job("/api/prove", file="folder/LOAN.cbl", text=text)["result"]
    # THEN the text is the same, but the page can see that the proof is about something else
    assert (result["status"], result["sha256"]) == ("proved", shown["sha256"])
    assert result["covers"] != shown["covers"]


@pytest.mark.parametrize("name", ["/{outside}/HID.cpy", "../{folder}/HID.cpy", "LINK.cpy"])
def test_copybooks_outside_the_folder_are_not_read(client: Any, folder: Path, tmp_path_factory: Any, name: str) -> None:
    """An untrusted source could otherwise show any file of the computer."""
    # GIVEN a copybook outside, reached by its path or by a link
    outside = tmp_path_factory.mktemp("o")
    (outside / "HID.cpy").write_text("       01 HIDDEN-FIELD PIC X.\n", encoding="utf-8")
    (folder / "LINK.cpy").symlink_to(outside / "HID.cpy")
    path = name.format(outside=str(outside).lstrip("/"), folder=f"../{outside.parent.name}/{outside.name}")
    text = f'IDENTIFICATION DIVISION.\nPROGRAM-ID. A.\nDATA DIVISION.\nWORKING-STORAGE SECTION.\nCOPY "{path}".\nPROCEDURE DIVISION.\nSTOP RUN.\n'
    # WHEN a program copies it
    result = client.post("/api/translate", file="folder/LOAN.cbl", text=text, options={"format": "free"})
    # THEN it is treated as missing, and nothing of it is shown
    assert result["status"] == "refused"
    assert "not found" in result["causes"][0]["title"]
    assert "HIDDEN" not in str(result).upper().replace(path.upper(), "")


def test_a_run_and_a_download_say_which_sources_they_used(client: Any, folder: Path) -> None:
    """A copybook that changes on the disk changes them, but not yet the verdict on the screen."""
    # GIVEN a translation on the screen, whose copybook then changes
    text = (folder / "LOAN.cbl").read_text(encoding="utf-8").replace("       MAIN-LINE.\n", "       MAIN-LINE.\n           COPY HELLO.\n")
    book = folder / "HELLO.cpy"
    book.write_text('           DISPLAY "GOOD".\n', encoding="utf-8")
    shown = client.post("/api/translate", file="folder/LOAN.cbl", text=text)
    book.write_text('           DISPLAY "BAD".\n', encoding="utf-8")
    # WHEN the program runs and is downloaded
    result = client.job("/api/run", file="folder/LOAN.cbl", text=text)["result"]
    status, _, _ = client.raw("POST", "/api/export", {"file": "folder/LOAN.cbl", "text": text, "covers": shown["covers"]})
    # THEN the page can see that the output is about other sources, and the archive is refused
    assert "BAD" in result["stdout"] and result["covers"] != shown["covers"]
    assert status == 400


def test_links_that_leave_the_folder_are_ignored(client: Any, folder: Path, tmp_path_factory: Any) -> None:
    """Data files and programs behind a link are outside too."""
    # GIVEN a data file and a program that are links to files outside
    outside = tmp_path_factory.mktemp("o")
    for name in ("STOCK.DAT", "LOAN.cbl"):
        (folder / name).rename(outside / name)
        (folder / name).symlink_to(outside / name)
    # WHEN the folder is surveyed, and the program that reads the data runs
    rows = client.job("/api/survey", collection="folder")["rows"]
    result = client.job("/api/run", file="folder/STOCK.cbl")["result"]
    # THEN neither is read
    assert "folder/LOAN.cbl" not in [r["id"] for r in rows]
    assert (result["copied"], result["code"]) == ([], 8)


def test_the_bank_runs_on_its_own_data(client: Any) -> None:
    """It is the first program that people see, and its files come from a mainframe."""
    # GIVEN the program that opens first, with the settings of its collection
    state = json.loads(client.raw("GET", "/api/state")[2])
    first = f"bank/{bank.FIRST}"
    assert first in [p["id"] for p in state["programs"]["bank"]]
    # WHEN it runs
    result = client.job("/api/run", file=first, options=state["defaults"]["bank"])["result"]
    # THEN it posts 262 of the 300 transactions, and code 4 says that it rejected the others
    files = {f["name"]: f for f in result["files"]}
    assert (result["code"], files["TRANFILE"]["size"], files["DALYREJS"]["size"]) == (4, 262 * 350, 38 * 430)
    # THEN the records can be read on the screen
    assert files["TRANFILE"]["ebcdic"] and "Purchase at" in files["TRANFILE"]["preview"].split("\n")[0]


@pytest.mark.parametrize(("name", "target", "system"), [("CUSTOMER.cbl", "python", "EXEC SQL"), ("LOAN.cbl", "rust", "Rust")])
def test_experimental_parts_are_named_beside_the_verdict_and_in_the_download(client: Any, name: str, target: str, system: str) -> None:
    """A green verdict alone would hide that nothing was compared with the real system."""
    # GIVEN a program that uses an experimental part
    asked = {"file": f"folder/{name}", "target": target, "options": {"dialect": "ibm-compat"}}
    # WHEN it is translated and downloaded
    notices = client.post("/api/translate", **asked)["notices"]
    archive = zipfile.ZipFile(io.BytesIO(client.raw("POST", "/api/export", asked)[2]))
    # THEN the page and the archive carry the warning of the command
    assert [system in text for text in notices] == [True]
    assert notices[0] in archive.read(next(n for n in archive.namelist() if n.endswith("READ-ME.txt"))).decode()


@pytest.mark.skipif(not shutil.which("cargo"), reason="Rust is not installed")
def test_the_rust_download_has_the_layout_of_the_command(client: Any, cobolean: Any, folder: Path, tmp_path_factory: Any) -> None:
    """Two layouts would need two explanations, and one of them would break first."""
    # GIVEN what the command writes
    output = tmp_path_factory.mktemp("out")
    assert cobolean(folder / "LOAN.cbl", "-o", output, "--target", "rust").returncode == 0
    # WHEN the same program is downloaded from the page
    data = client.raw("POST", "/api/export", {"file": "folder/LOAN.cbl", "target": "rust"})[2]
    # THEN every file of the archive is the one of the command, except the note
    archive = zipfile.ZipFile(io.BytesIO(data))
    names = [n.partition("/")[2] for n in archive.namelist()]
    assert {"src/main.rs", "Cargo.toml", "cobol/Cargo.toml", "cobol/Cargo.lock", "cobol/src/lib.rs"} < set(names)
    for name in set(names) - {"READ-ME.txt"}:
        assert archive.read(f"loan/{name}") == (output / name).read_bytes(), name
