//! INSPECT ... TRAILING, ported from CoboleanInspect.lean and cobolean_inspect.py of the same
//! folder, and from nothing else. See SOURCES.md.

use crate::value::{Res, Stop};
use std::ops::Range;

/// The pattern ends just before `end`, as far as `s` goes to the left.
fn ends_at(s: &[u8], pattern: &[u8], end: usize) -> bool {
    s[..end].iter().rev().zip(pattern.iter().rev()).all(|(a, b)| a == b)
}

/// Where `pattern`, not empty, stands repeated at the end of `s[area]`. Positions already
/// `taken` are passed over, one character at a time; those kept are marked in turn.
///
/// Measured: when the repeated pattern reaches the beginning of the area, the compiled program
/// compares once more, before the area, unless exactly one character is missing there. What it
/// finds depends on the neighbouring memory, so a comparison that could succeed stops here.
pub(crate) fn trailing(s: &[u8], taken: &mut [bool], pattern: &[u8], area: Range<usize>) -> Res<Vec<usize>> {
    let size = pattern.len();
    let first = area.start + size; // where the leftmost occurrence can end
    let mut kept = Vec::new();
    let mut end = area.end;
    if end < first {
        return Ok(kept);
    }
    while end >= first && ends_at(s, pattern, end) {
        if taken[end - size..end].contains(&true) {
            end -= 1;
        } else {
            end -= size;
            kept.push(end);
        }
    }
    if end + 1 < first && ends_at(s, pattern, end) {
        return Err(Stop::Model("INSPECT TRAILING whose pattern fills the area"));
    }
    for &at in &kept {
        taken[at..at + size].fill(true);
    }
    Ok(kept)
}
