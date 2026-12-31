"""ReadExcel 1.0.0: read the first sheet of an .xlsx file of the run workspace.

Read-only openpyxl, cached formula values. Dates come back as ISO text so the
result is JSON. The whole sheet must fit the 256 KiB output limit.
"""

import datetime as dt
import json

import openpyxl
from Framework.core.MicroBot import IOField, MicroBot, MicroBotError

MAX_CELLS = 100_000
MAX_JSON_BYTES = 200 * 1024


def cell_value(value):
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    if isinstance(value, (dt.datetime, dt.date, dt.time)):
        return value.isoformat()
    if isinstance(value, dt.timedelta):
        return value.total_seconds()
    return str(value)


class ReadExcel(MicroBot):
    inputs = {
        "excelFileName": IOField(type="string", description="Name of the excel file to be read"),
        "folderPath": IOField(
            type="string",
            description="Path of the folder where the excel file is present, relative to the run workspace",
        ),
    }
    outputs = {
        "status": IOField(type="string", description="Status of the process execution"),
        "data": IOField(type="array", description="Rows of the first sheet"),
        "rowCount": IOField(type="number", description="Number of rows returned"),
    }

    def execute_bot(self, **inputs):
        folder = self.resolve(inputs["folderPath"])
        if not folder.is_dir():
            raise MicroBotError("FOLDER_NOT_FOUND", "The folder does not exist.")
        relative = folder.relative_to(self.workspace.resolve()) / inputs["excelFileName"]
        path = self.resolve(relative.as_posix())
        if not path.is_file():
            raise MicroBotError("FILE_NOT_FOUND", "The excel file does not exist.")
        rows = []
        try:
            book = openpyxl.load_workbook(path, read_only=True, data_only=True)
            try:
                sheet = book.worksheets[0]
                cells = 0
                for row in sheet.iter_rows(values_only=True):
                    values = [cell_value(v) for v in row]
                    while values and values[-1] is None:
                        values.pop()
                    cells += len(values)
                    if cells > MAX_CELLS:
                        raise MicroBotError("DATA_TOO_LARGE", "The sheet has too many cells.")
                    rows.append(values)
            finally:
                book.close()
        except MicroBotError:
            raise
        except Exception as exc:  # noqa: BLE001 - corrupt file, never echo its content
            raise MicroBotError("INVALID_EXCEL", "The file is not a readable .xlsx workbook.") from exc
        while rows and not rows[-1]:
            rows.pop()
        if len(json.dumps(rows).encode("utf-8")) > MAX_JSON_BYTES:
            raise MicroBotError("DATA_TOO_LARGE", "The sheet does not fit the output limit.")
        return {"status": "read", "data": rows, "rowCount": len(rows)}
