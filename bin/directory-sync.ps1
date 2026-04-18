#   file: directory-sync.ps1
# author: simshadows <contact@simshadows.com>

param(
    [Parameter()]
    [ValidateSet("watch", "once")]
    [string] $mode = "watch"
)

$SLEEP_MS = 1000
$DEBOUNCE_MS = 1000
$SYMLINK_WATCH_DEPTH = 2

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
$global:nextWatcherId = 0
$global:lastEventTime = [DateTime]::MinValue
$global:syncPending = $true

function Sync-DirectoryOnce {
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
        [string] $path,
        [string] $id
    )

    $watcher = New-Object System.IO.FileSystemWatcher
    $watcher.Path = $path
    $watcher.IncludeSubdirectories = $true
    $watcher.EnableRaisingEvents = $true
    # TODO: subscribe to error handler

    $handler = {
        $global:lastEventTime = [DateTime]::Now
        $global:syncPending = $true
        #Write-Host "Handler ran!" -ForegroundColor Green
    }

    $sourceIds = @(
        "${id}_FSChanged",
        "${id}_FSCreated",
        "${id}_FSDeleted",
        "${id}_FSRenamed"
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

function Find-SymlinkWatchTargets {
    param(
        [string] $path,
        [int] $symlinkHopsRemaining
    )

    $targets = [System.Collections.Generic.List[string]]::new()

    if ($symlinkHopsRemaining -eq 0) {
        return ,$targets
    }
    
    $dirs = Get-ChildItem -LiteralPath $path -Directory
    foreach ($dir in $dirs) {
        if (($dir.Attributes -band [IO.FileAttributes]::ReparsePoint) -eq [IO.FileAttributes]::ReparsePoint) {
            $result = Find-SymlinkWatchTargets -path $dir.FullName -symlinkHopsRemaining ($symlinkHopsRemaining - 1)
            $targets.Add($dir.Target)
        } else {
            $result = Find-SymlinkWatchTargets -path $dir.FullName -symlinkHopsRemaining $symlinkHopsRemaining
        }
        $targets.AddRange($result)
    }
    return ,$targets
}

function Start-AllWatchers {
    param(
        [System.Collections.Generic.List[string]] $Paths
    )
    Write-Host "Added directory watchers:" -ForegroundColor Cyan

    $allCleanupFns = [System.Collections.Generic.List[System.Management.Automation.ScriptBlock]]::new()
    foreach ($path in $Paths) {
        $cleanupFn = Start-Watcher -path $path -id $global:nextWatcherId
        $allCleanupFns.Add($cleanupFn)
        $global:nextWatcherId += 1
        Write-Host "    ${path}" -ForegroundColor Cyan
    }
    return ,$allCleanupFns
}

Get-Date -Format "yyyy-MM-dd HH:mm:ss" | Write-Host -ForegroundColor Magenta
Write-Host
Write-Host "Source:" -ForegroundColor Cyan
Write-Host "    $srcPath" -ForegroundColor Cyan
Write-Host "Destination:" -ForegroundColor Cyan
Write-Host "    $dstPath" -ForegroundColor Cyan
Write-Host
try {
    switch ($mode) {
        "watch" {
            $watchTargets = Find-SymlinkWatchTargets -path $srcPath -symlinkHopsRemaining $SYMLINK_WATCH_DEPTH
            $watchTargets.Insert(0, $srcPath)
            $allCleanupFns = Start-AllWatchers -Paths $watchTargets
            Write-Host
            Write-Host "Automatically syncing file changes..." -ForegroundColor Cyan
            try {
                while ($true) {
                    Start-Sleep -Milliseconds $SLEEP_MS
                    #Write-Host "Tick!" -ForegroundColor Green
                    if ($global:syncPending -and ([DateTime]::Now - $global:lastEventTime).TotalMilliseconds -ge $DEBOUNCE_MS) {
                        $global:syncPending = $false
                        Sync-DirectoryOnce
                    }
                }
            } finally {
                Write-Host
                Write-Host "Cleaning up..." -ForegroundColor Cyan
                foreach ($cleanupFn in $allCleanupFns) {
                    & $cleanupFn
                }
            }
        }
        "once" {
            Write-Host "Syncing only once..." -ForegroundColor Cyan
            Write-Host

            Sync-DirectoryOnce
        }
        default {
            throw "Unexpected mode. (This exception should be unreachable.)"
        }
    }
} finally {
    Write-Host
    Write-Host "Done!" -ForegroundColor Cyan
}
