"""CopyFile 1.0.0: copy a file of the run workspace into a target folder.

Both paths are relative to the workspace (/work/data). The target folder is
created when missing; an existing file of the same name is overwritten.
"""

import shutil

from Framework.core.MicroBot import IOField, MicroBot, MicroBotError


class CopyFile(MicroBot):
    inputs = {
        "sourceFilePath": IOField(
            type="string",
            description="Path of the source file, relative to the run workspace",
        ),
        "targetFolderPath": IOField(
            type="string",
            description="Path of the target folder, relative to the run workspace",
        ),
    }
    outputs = {
        "status": IOField(type="string", description="Status of the process execution"),
        "copiedFilePath": IOField(
            type="string",
            description="Path of the new copy, relative to the run workspace",
        ),
    }

    def execute_bot(self, **inputs):
        source = self.resolve(inputs["sourceFilePath"])
        target_dir = self.resolve(inputs["targetFolderPath"])
        if not source.is_file():
            raise MicroBotError("FILE_NOT_FOUND", "The source file does not exist.")
        if target_dir.exists() and not target_dir.is_dir():
            raise MicroBotError("TARGET_NOT_A_FOLDER", "The target path is a file.")
        destination = self.resolve(
            str(target_dir.relative_to(self.workspace.resolve()) / source.name),
        )
        if destination == source:
            raise MicroBotError("SAME_FILE", "Source and target are the same file.")
        target_dir.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, destination)
        return {
            "status": "copied",
            "copiedFilePath": destination.relative_to(self.workspace.resolve()).as_posix(),
        }
