"""CopyFolder 1.0.0: copy the content of a workspace folder into another one.

Paths are relative to the workspace (/work/data). The destination is created
when missing; existing files in it are overwritten.
"""

import shutil

from Framework.core.MicroBot import IOField, MicroBot, MicroBotError


class CopyFolder(MicroBot):
    inputs = {
        "sourceFolderPath": IOField(
            type="string",
            description="Path of the folder to copy, relative to the run workspace",
        ),
        "destinationFolderPath": IOField(
            type="string",
            description="Path of the folder receiving the copy, relative to the run workspace",
        ),
    }
    outputs = {
        "status": IOField(type="string", description="Status of the process execution"),
        "copiedFiles": IOField(type="number", description="Number of files copied"),
    }

    def execute_bot(self, **inputs):
        source = self.resolve(inputs["sourceFolderPath"])
        destination = self.resolve(inputs["destinationFolderPath"])
        if not source.is_dir():
            raise MicroBotError("SOURCE_FOLDER_NOT_FOUND", "The source folder does not exist.")
        if destination == source or source in destination.parents:
            raise MicroBotError(
                "DESTINATION_INSIDE_SOURCE",
                "The destination is the source folder or lies inside it.",
            )
        if destination.exists() and not destination.is_dir():
            raise MicroBotError("TARGET_NOT_A_FOLDER", "The destination path is a file.")
        copied = 0
        for item in sorted(source.rglob("*")):
            if item.is_symlink():
                continue
            relative = item.relative_to(source)
            target = destination / relative
            if item.is_dir():
                target.mkdir(parents=True, exist_ok=True)
            elif item.is_file():
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(item, target)
                copied += 1
        destination.mkdir(parents=True, exist_ok=True)
        return {"status": "copied", "copiedFiles": copied}
