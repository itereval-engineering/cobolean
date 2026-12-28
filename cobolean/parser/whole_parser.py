"""The parser of one program, put together from its parts."""

from __future__ import annotations

from typing import Any

from cobolean.parser.any_length import AnyLengthParser
from cobolean.parser.arithmetic import ArithmeticParser
from cobolean.parser.calls import CallParser
from cobolean.parser.conditions import ConditionParser
from cobolean.parser.console import ConsoleParser
from cobolean.parser.control import ControlParser
from cobolean.parser.data_entries import DataEntryParser
from cobolean.parser.declaratives import DeclarativeParser
from cobolean.parser.environment import EnvironmentParser
from cobolean.parser.expressions import ExpressionParser
from cobolean.parser.file_removal import FileRemovalParser
from cobolean.parser.files import FileParser
from cobolean.parser.initial_values import ValueParser
from cobolean.parser.initialize import InitializeParser
from cobolean.parser.inspection import InspectParser
from cobolean.parser.jumps import JumpParser
from cobolean.parser.links import LinkParser
from cobolean.parser.loops import LoopParser
from cobolean.parser.moves import MoveParser
from cobolean.parser.overlaps import OverlapParser
from cobolean.parser.pages import PageParser
from cobolean.parser.procedure import ProcedureParser
from cobolean.parser.references import ReferenceParser
from cobolean.parser.relative_files import RelativeFileParser
from cobolean.parser.renames import RenamesParser
from cobolean.parser.screen_section import ScreenSectionParser
from cobolean.parser.searches import SearchParser
from cobolean.parser.sentences import SentenceParser
from cobolean.parser.set_statement import SetParser
from cobolean.parser.several_targets import SeveralTargetsParser
from cobolean.parser.sorting import SortParser
from cobolean.parser.strings import StringParser
from cobolean.parser.table_start import TableStartParser
from cobolean.parser.variable_records import VariableRecordParser


class Parser(
    EnvironmentParser,
    DataEntryParser,
    ValueParser,
    TableStartParser,
    AnyLengthParser,
    RenamesParser,
    OverlapParser,
    SeveralTargetsParser,
    ReferenceParser,
    ExpressionParser,
    ConditionParser,
    ProcedureParser,
    DeclarativeParser,
    SentenceParser,
    MoveParser,
    ArithmeticParser,
    ControlParser,
    LoopParser,
    JumpParser,
    ConsoleParser,
    ScreenSectionParser,
    SearchParser,
    InitializeParser,
    SetParser,
    StringParser,
    InspectParser,
    FileParser,
    FileRemovalParser,
    PageParser,
    RelativeFileParser,
    VariableRecordParser,
    SortParser,
    CallParser,
    LinkParser,
):
    """The whole parser: one mixin for each part of the language."""

    unit: str
    outer: Any
    calls: Any
