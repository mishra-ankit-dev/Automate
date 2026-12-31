"""ConvertExcelToDox 1.0.0: write the sheets of an .xlsx file into a .docx file.

Every sheet becomes a heading plus a table. The Word file is created next to
the excel file (same name, .docx). Paths are relative to /work/data.
"""

import datetime as dt

import openpyxl
from docx import Document
from Framework.core.MicroBot import IOField, MicroBot, MicroBotError

MAX_CELLS = 20_000


def text(value) -> str:
    if value is None:
        return ""
    if isinstance(value, (dt.datetime, dt.date, dt.time)):
        return value.isoformat()
    return str(value)


class ConvertExcelToDox(MicroBot):
    inputs = {
        "excelPath": IOField(
            type="string",
            description="Path of the excel file, relative to the run workspace",
        ),
    }
    outputs = {
        "docxPath": IOField(
            type="string",
            description="Path of the Word file created, relative to the run workspace",
        ),
    }

    def execute_bot(self, **inputs):
        source = self.resolve(inputs["excelPath"])
        if not source.is_file():
            raise MicroBotError("FILE_NOT_FOUND", "The excel file does not exist.")
        base = self.workspace.resolve()
        target = self.resolve(source.relative_to(base).with_suffix(".docx").as_posix())
        document = Document()
        cells = 0
        try:
            book = openpyxl.load_workbook(source, read_only=True, data_only=True)
            try:
                for sheet in book.worksheets:
                    document.add_heading(sheet.title, level=1)
                    rows = [
                        [text(v) for v in row]
                        for row in sheet.iter_rows(values_only=True)
                    ]
                    while rows and not any(rows[-1]):
                        rows.pop()
                    width = max((len(r) for r in rows), default=0)
                    cells += width * len(rows)
                    if cells > MAX_CELLS:
                        raise MicroBotError("EXCEL_TOO_LARGE", "The workbook has too many cells.")
                    if not rows:
                        document.add_paragraph("(empty sheet)")
                        continue
                    table = document.add_table(rows=len(rows), cols=width)
                    table.style = "Table Grid"
                    for r, row in enumerate(rows):
                        for c, value in enumerate(row):
                            table.cell(r, c).text = value
            finally:
                book.close()
        except MicroBotError:
            raise
        except Exception as exc:  # noqa: BLE001 - corrupt file, never echo its content
            raise MicroBotError("INVALID_EXCEL", "The file is not a readable .xlsx workbook.") from exc
        document.save(target)
        return {"docxPath": target.relative_to(base).as_posix()}
