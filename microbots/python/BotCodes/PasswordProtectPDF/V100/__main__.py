"""PasswordProtectPDF 1.0.0: encrypt a PDF of the run workspace (AES-256).

The ``password`` input is SENSITIVE: it is used in memory only. It is never
printed, put into an error message or returned in the outputs. The encrypted
copy is written next to the source as ``<name>_protected.pdf``.
"""

import logging

from Framework.core.MicroBot import IOField, MicroBot, MicroBotError
from pypdf import PdfReader, PdfWriter

MAX_PASSWORD_CHARS = 128

# pypdf logs fragments of broken files; keep stdout clean.
logging.getLogger("pypdf").setLevel(logging.CRITICAL)


class PasswordProtectPDF(MicroBot):
    inputs = {
        "pdfPath": IOField(
            type="string",
            description="Path of the PDF file to protect, relative to the run workspace",
        ),
        "password": IOField(
            type="string",
            description="SENSITIVE: password required to open the protected PDF",
        ),
    }
    outputs = {
        "protectedPdfPath": IOField(
            type="string",
            description="Path of the encrypted copy, relative to the run workspace",
        ),
    }

    def execute_bot(self, **inputs):
        password = inputs["password"]
        if not isinstance(password, str) or not password or len(password) > MAX_PASSWORD_CHARS:
            raise MicroBotError(
                "INVALID_PASSWORD",
                f"The password must be 1 to {MAX_PASSWORD_CHARS} characters.",
            )
        source = self.resolve(inputs["pdfPath"])
        if not source.is_file():
            raise MicroBotError("FILE_NOT_FOUND", "The PDF file does not exist.")
        base = self.workspace.resolve()
        relative = source.relative_to(base)
        target = self.resolve(
            relative.with_name(f"{relative.stem}_protected.pdf").as_posix(),
        )
        try:
            reader = PdfReader(str(source))
            if reader.is_encrypted:
                raise MicroBotError("PDF_ALREADY_ENCRYPTED", "The PDF is already password protected.")
            writer = PdfWriter(clone_from=reader)
            writer.encrypt(user_password=password, algorithm="AES-256")
            with open(target, "wb") as handle:
                writer.write(handle)
        except MicroBotError:
            raise
        except Exception:  # noqa: BLE001 - never echo file content or the password
            target.unlink(missing_ok=True)
            raise MicroBotError("INVALID_PDF", "The file is not a readable PDF.") from None
        return {"protectedPdfPath": target.relative_to(base).as_posix()}
