#   file: directory-sync.ps1
# author: simshadows <contact@simshadows.com>

param(
    [Parameter()]
    [ValidateSet("watch", "once")]
    [string] $mode = "watch"
)

$SLEEP_MS = 1000
$DEBOUNCE_MS = 1000

$syncExcludes = @(
    ".claude/**",
    ".git/**",
    ".idea/**",
    ".svn/**",
    "/bruno/**",
    "/CLAUDE.md"
)

# TODO: These should become user-configurable rather than constants.
# TODO: those variables probably shouldn't be global
$srcPath = "D:\tmp\sync-test\src"
$dstPath = "D:\tmp\sync-test\dst"
$global:lastEventTime = [DateTime]::MinValue
$global:syncPending = $true

function Sync-Directory {
    $syncExcludeArgs = $syncExcludes | ForEach-Object { "--exclude"; $_ }

    Write-Host
    Get-Date -Format "yyyy-MM-dd HH:mm:ss" | Write-Host -ForegroundColor Magenta
    #Write-Host "$srcPath --> $dstPath" -ForegroundColor Magenta
    Write-Host "Syncing..." -ForegroundColor Magenta
    rclone sync `
        --copy-links `
        --retries 1 `
        -v `
        @syncExcludeArgs `
        $srcPath $dstPath
    Get-Date -Format "yyyy-MM-dd HH:mm:ss" | Write-Host -ForegroundColor Magenta
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Sync FAILED with exit code $LASTEXITCODE." -ForegroundColor Red
    } else {
        Write-Host "Sync complete." -ForegroundColor Magenta
    }
}

function Start-Watcher {
    param(
        [string] $path
    )

    $watcher = New-Object System.IO.FileSystemWatcher
    $watcher.Path = $path
    $watcher.IncludeSubdirectories = $true
    $watcher.EnableRaisingEvents = $true
    # TODO subscribe to error handler

    $handler = {
        $global:lastEventTime = [DateTime]::Now
        $global:syncPending = $true
        #Write-Host "Handler ran!" -ForegroundColor Green
    }

    $sourceIds = @(
        "FSChanged",
        "FSCreated",
        "FSDeleted",
        "FSRenamed"
    )
    $backgroundJobs = @(
        Register-ObjectEvent -InputObject $watcher -EventName Changed -Action $handler -SourceIdentifier $sourceIds[0]
        Register-ObjectEvent -InputObject $watcher -EventName Created -Action $handler -SourceIdentifier $sourceIds[1]
        Register-ObjectEvent -InputObject $watcher -EventName Deleted -Action $handler -SourceIdentifier $sourceIds[2]
        Register-ObjectEvent -InputObject $watcher -EventName Renamed -Action $handler -SourceIdentifier $sourceIds[3]
    )

    $cleanupFn = {
        foreach ($sourceId in $sourceIds) {
            #Write-Host "Cleaning up ${sourceId}" -ForegroundColor Green
            Unregister-Event -SourceIdentifier $sourceId
        }
        $backgroundJobs | Remove-Job
        $watcher.EnableRaisingEvents = $false
        $watcher.Dispose()
    }.GetNewClosure()
    return $cleanupFn
}

function Start-SyncLoop {
    $cleanupFn = Start-Watcher -path $srcPath
    try {
        while ($true) {
            Start-Sleep -Milliseconds $SLEEP_MS
            #Write-Host "Tick!" -ForegroundColor Green
            if ($global:syncPending -and ([DateTime]::Now - $global:lastEventTime).TotalMilliseconds -ge $DEBOUNCE_MS) {
                $global:syncPending = $false
                Sync-Directory
            }
        }
    } finally {
        Write-Host
        Write-Host "Cleaning up..." -ForegroundColor Cyan
        & $cleanupFn
    }
}

Write-Host "     Source: $srcPath" -ForegroundColor Cyan
Write-Host "Destination: $dstPath" -ForegroundColor Cyan
Write-Host
try {
    switch ($mode) {
        "watch" {
            Write-Host "Watching the directory and automatically syncing changes..." -ForegroundColor Cyan
            Write-Host

            Start-SyncLoop
        }
        "once" {
            Write-Host "Syncing only once..." -ForegroundColor Cyan
            Write-Host

            Sync-Directory
        }
        default {
            throw "Unexpected mode. (This exception should be unreachable.)"
        }
    }
} finally {
    Write-Host
    Write-Host "Done!" -ForegroundColor Cyan
}
