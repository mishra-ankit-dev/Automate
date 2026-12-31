# DeleteFolder

### Description
    Deletes a folder from a parent folder of the run workspace (/work/data).
    Paths are relative to the workspace; the workspace root itself is never deleted.

### Authors
| Name          | Email             | Contact           |
|:--------------|:------------------|:------------------|
| Ankit Mishra  | ankit.mishra@robofi.com| +919713490290|

### Version
    1.0.0

### Category
    FOLDER

### Inputs
| Name          | Type          | Default Value      | Description                  |
|:--------------|:--------------|:-------------------|:-----------------------------|
| sourceFolderPath  | string | NA | Path of the parent folder, relative to the run workspace ("." is the root) |
| folderTobeDeleted | string | NA | Name of the folder to be deleted (a single name) |

### Outputs
| Name          | Type          | Description                  |
|:--------------|:--------------|:-----------------------------|
| deletedFolderPath | string | Path of the deleted folder, relative to the run workspace |
| status | string | Status of the process execution |
| deletedFiles | number | Number of files deleted |
| deletedFolders | number | Number of folders deleted, including the folder itself |

### Errors
The error code of a failed step is the message below.

| Message       | Code          | Description                  |
|:--------------|:--------------|:-----------------------------|
| FOLDER_NOT_FOUND | X10000000000 | Parent folder not found |
| TARGET_FOLDER_NOT_FOUND | X10000000003 | The folder to delete does not exist |
| WORKSPACE_ROOT_PROTECTED | X10000000004 | The workspace root itself cannot be deleted |
| invalid_path | X000000001 | A path is absolute, contains ".." or leaves the workspace |

#### Dependencies
|Dependency        |Type        |Description                                   |
|:-----------------|:-----------|:---------------------------------------------|
| shutil | module     | Standard library tree removal      |
