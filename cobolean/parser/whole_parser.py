"""The parser of one program, put together from its parts."""

from __future__ import annotations

from typing import Any

from cobolean.parser.arithmetic import ArithmeticParser
from cobolean.parser.calls import CallParser
from cobolean.parser.conditions import ConditionParser
from cobolean.parser.console import ConsoleParser
from cobolean.parser.control import ControlParser
from cobolean.parser.data_entries import DataEntryParser
from cobolean.parser.declaratives import DeclarativeParser
from cobolean.parser.environment import EnvironmentParser
from cobolean.parser.expressions import ExpressionParser
from cobolean.parser.files import FileParser
from cobolean.parser.initial_values import ValueParser
from cobolean.parser.initialize import InitializeParser
from cobolean.parser.inspection import InspectParser
from cobolean.parser.jumps import JumpParser
from cobolean.parser.links import LinkParser
from cobolean.parser.loops import LoopParser
from cobolean.parser.moves import MoveParser
from cobolean.parser.overlaps import OverlapParser
from cobolean.parser.procedure import ProcedureParser
from cobolean.parser.references import ReferenceParser
from cobolean.parser.screen_section import ScreenSectionParser
from cobolean.parser.searches import SearchParser
from cobolean.parser.sentences import SentenceParser
from cobolean.parser.set_statement import SetParser
from cobolean.parser.sorting import SortParser
from cobolean.parser.strings import StringParser
from cobolean.parser.table_start import TableStartParser


class Parser(
    EnvironmentParser,
    DataEntryParser,
    ValueParser,
    TableStartParser,
    OverlapParser,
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
    SortParser,
    CallParser,
    LinkParser,
):
    """The whole parser: one mixin for each part of the language."""

    unit: str
    outer: Any
    calls: Any
