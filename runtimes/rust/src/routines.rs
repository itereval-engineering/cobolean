//! The system routines that a program calls: CBL_RENAME_FILE and the like.
use crate::numbers::file_path;
use crate::outside::Answer;
use crate::value::*;
use crate::ws::Ws;
use chrono::{Datelike, Timelike};
use std::path::{Path, PathBuf};

/// The file named in the CALL: the name ends at a zero byte, or at the spaces that end the field.
fn path(field: &[u8]) -> Result<PathBuf, Stop> {
    let end = field.iter().position(|&c| c == 0).unwrap_or_else(|| field.iter().rposition(|&c| c != b' ').map_or(0, |i| i + 1));
    let name = &field[..end];
    if name.is_empty() || name.len() > 255 || name.ends_with(b" ") || name.iter().any(|c| b"\"'\\".contains(c)) {
        return bad("file name of a system routine");
    }
    file_path(name)
}

fn end<T>(done: std::io::Result<T>) -> i128 {
    if done.is_ok() {
        0
    } else {
        128
    }
}

fn copy(a: &Path, b: &Path) -> Result<i128, Stop> {
    if a == b || a.is_dir() || b.is_dir() {
        return bad("copy of a file to itself, or of a directory");
    }
    let copied = std::fs::File::open(a).and_then(|mut source| std::io::copy(&mut source, &mut std::fs::File::create(b)?));
    Ok(if copied.is_ok() { 0 } else { -1 })
}

impl Ws {
    /// CBL_CHECK_FILE_EXIST: how it ended, then the size of the file and when it was changed, in binary.
    pub(crate) fn file_details(&self, name: &[u8]) -> Res<Answer> {
        let absent = || Answer { ends: false, areas: vec![Some(b"000000035".to_vec()), None] };
        if name.split(|&c| c == 0).next().is_none_or(|n| n.iter().all(|&c| c == b' ')) {
            return Ok(absent());
        }
        let file = path(name)?;
        if self.has_open_file_at(&file) {
            return bad("details of an open file");
        }
        let Ok((found, changed)) = std::fs::metadata(file).and_then(|m| Ok((m.len(), m.modified()?))) else {
            return Ok(absent());
        };
        let t = chrono::DateTime::<chrono::Local>::from(changed);
        let mut details = found.to_be_bytes().to_vec();
        details.extend([t.day() as u8, t.month() as u8]);
        details.extend((t.year() as u16).to_be_bytes());
        details.extend([t.hour() as u8, t.minute() as u8, t.second() as u8, 0]);
        Ok(Answer { ends: false, areas: vec![Some(b"000000000".to_vec()), Some(details)] })
    }

    /// Stores in `l` how the routine ended.
    pub fn system_routine<'a, 'b, 'c>(
        &mut self,
        l: Loc,
        name: impl Into<Val<'a>>,
        a: impl Into<Val<'b>>,
        b: impl Into<Val<'c>>,
    ) -> Result<bool, Stop> {
        let (name, a, b) = (name.into().text()?, a.into().text()?, b.into().text()?);
        if &name[..] == b"C$GETPID" {
            self.put_end(l, std::process::id().into())?;
            return Ok(true);
        }
        if self.has_open_file() {
            return bad("system routine while a file is open");
        }
        let file = path(&a)?;
        let code = match &name[..] {
            b"CBL_RENAME_FILE" => end(std::fs::rename(&file, path(&b)?)),
            b"CBL_COPY_FILE" => copy(&file, &path(&b)?)?,
            b"DELETE FILE" if !file.exists() => 128,
            b"DELETE FILE" => std::fs::remove_file(&file).map(|()| 0).or_else(|_| bad("file that cannot be deleted"))?,
            b"CBL_DELETE_FILE" => end(std::fs::remove_file(&file)),
            b"CBL_CREATE_DIR" => end(std::fs::create_dir(&file)),
            b"CBL_DELETE_DIR" => end(std::fs::remove_dir(&file)),
            _ => return bad("unknown system routine"),
        };
        self.put_end(l, code)?;
        Ok(true)
    }
}
