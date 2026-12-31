"""DeleteFolder 1.0.0 / 1.0.1: delete a folder from a parent folder of the workspace.

``sourceFolderPath`` (the parent) is relative to the workspace (/work/data;
``.`` is its root); ``folderTobeDeleted`` is one folder name. The workspace
root itself is never deleted. Reports how many files and folders went.
"""

import os
import shutil

from Framework.core.MicroBot import IOField, MicroBot, MicroBotError


class DeleteFolder(MicroBot):
    inputs = {
        "sourceFolderPath": IOField(
            type="string",
            description="Path of the parent folder, relative to the run workspace",
        ),
        "folderTobeDeleted": IOField(
            type="string",
            description="Name of the folder which has to be deleted",
        ),
    }
    outputs = {
        "deletedFolderPath": IOField(
            type="string",
            description="Path of the folder deleted, relative to the run workspace",
        ),
        "status": IOField(type="string", description="Status of the process execution"),
        "deletedFiles": IOField(type="number", description="Number of files deleted"),
        "deletedFolders": IOField(
            type="number",
            description="Number of folders deleted, including the folder itself",
        ),
    }

    def execute_bot(self, **inputs):
        name = inputs["folderTobeDeleted"]
        if not isinstance(name, str) or name in ("", ".", "..") or "/" in name or "\\" in name:
            raise MicroBotError(
                "invalid_path",
                "folderTobeDeleted must be a single folder name.",
            )
        parent = self.resolve(inputs["sourceFolderPath"])
        if not parent.is_dir():
            raise MicroBotError("FOLDER_NOT_FOUND", "The parent folder does not exist.")
        base = self.workspace.resolve()
        target = parent / name
        if os.path.islink(target):
            raise MicroBotError("invalid_path", "The folder is a link.")
        target = self.resolve(target.relative_to(base).as_posix())
        if target == base:
            raise MicroBotError(
                "WORKSPACE_ROOT_PROTECTED",
                "The workspace root cannot be deleted.",
            )
        if not target.is_dir():
            raise MicroBotError("TARGET_FOLDER_NOT_FOUND", "The folder does not exist.")
        files = folders = 0
        for _dirpath, dirnames, filenames in os.walk(target):
            folders += len(dirnames)
            files += len(filenames)
        shutil.rmtree(target)
        return {
            "deletedFolderPath": target.relative_to(base).as_posix(),
            "status": "deleted",
            "deletedFiles": files,
            "deletedFolders": folders + 1,
        }
