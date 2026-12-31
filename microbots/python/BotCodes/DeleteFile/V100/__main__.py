"""DeleteFile 1.0.0: delete a file from a folder of the run workspace.

``folderPath`` is relative to the workspace (/work/data; ``.`` is its root),
``fileNameToBeDeleted`` is a name or relative path inside that folder.
"""

from Framework.core.MicroBot import IOField, MicroBot, MicroBotError


class DeleteFile(MicroBot):
    inputs = {
        "fileNameToBeDeleted": IOField(
            type="string",
            description="Name of the file to be deleted",
        ),
        "folderPath": IOField(
            type="string",
            description="Path of the folder holding the file, relative to the run workspace",
        ),
    }
    outputs = {
        "status": IOField(type="string", description="Status of the process execution"),
        "deletedFilePath": IOField(
            type="string",
            description="Path of the deleted file, relative to the run workspace",
        ),
    }

    def execute_bot(self, **inputs):
        folder = self.resolve(inputs["folderPath"])
        if not folder.is_dir():
            raise MicroBotError("FOLDER_NOT_FOUND", "The folder does not exist.")
        relative = folder.relative_to(self.workspace.resolve()) / inputs["fileNameToBeDeleted"]
        target = self.resolve(relative.as_posix())
        if target.parent != folder and folder not in target.parents:
            raise MicroBotError("invalid_path", "The file is not inside the folder.")
        if target.is_dir():
            raise MicroBotError("NOT_A_FILE", "The path is a folder, not a file.")
        if not target.is_file():
            raise MicroBotError("FILE_NOT_FOUND", "The file does not exist.")
        target.unlink()
        return {
            "status": "deleted",
            "deletedFilePath": target.relative_to(self.workspace.resolve()).as_posix(),
        }
