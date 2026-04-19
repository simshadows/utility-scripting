#   file: directory-sync.ps1
# author: simshadows <contact@simshadows.com>

param(
    [Parameter()]
    [ValidateSet("watch", "once")]
    [string] $mode = "watch"
)

$SRC_PATH = "C:\tmp\src"
$DST_PATH = "C:\tmp\dst"

$scriptPath = Resolve-Path -Path $PSScriptRoot\..\scripts-node\misc\directory-sync.ts

npm run tsx $scriptPath watch $SRC_PATH $DST_PATH
