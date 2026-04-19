#!/usr/bin/env ts-node

/*
 * File: directory-sync.ts
 */

const HELP_TEXT = `
npm run tsx ./directory-sync.ts [{watch | once}] <src_path> <dst_path>
`;

import {argv, cwd, exit} from "node:process";
import {spawn} from "node:child_process";

import chokidar from "chokidar";
import debounce from "lodash.debounce";
import {isWindows} from "@utils/utils";

interface ScriptArgs {
    mode: "watch" | "once";
    srcDir: string;
    dstDir: string;
}

const DEBOUNCE_MS = 500;

const syncExcludes = [
    ".claude/**",
    ".git/**",
    ".idea/**",
    ".svn/**",
    "/bruno/**",
    "/CLAUDE.md",
];

function printInitialValues(s: string = "") {
    console.log('\x1b[35m%s\x1b[0m', s);
}
function printEvent(s: string = "") {
    console.log('\x1b[36m%s\x1b[0m', s);
}

function doSyncWindows(srcDir: string, dstDir: string): Promise<void> {
    return new Promise((resolve, reject) => {
        const proc = spawn(
            "rclone",
            [
                "sync",
                "--copy-links",
                "--retries", "1",
                "-v",
                ...syncExcludes.map(s => ["--exclude", s]).flat(),
                srcDir,
                dstDir,
            ],
            {
                stdio: "inherit",
            }
        );
        proc.on("error", reject);
        proc.on("exit", (code) => {
            console.log();
            if (code) {
                printEvent(`Sync failed or partially complete. Exit code: ${code}`);
            } else {
                printEvent((new Date()).toISOString());
                printEvent("Sync complete.");
            }
            resolve();
        });
    });
}

async function doSync(srcDir: string, dstDir: string) {
    printEvent();
    printEvent((new Date()).toISOString());
    printEvent("Running sync...");
    printEvent();
    if (isWindows()) {
        await doSyncWindows(srcDir, dstDir)
    } else {
        throw new Error("Only Windows is supported at the moment.");
    }
}

async function run(args: ScriptArgs) {
    if (!isWindows()) {
        throw new Error("Only Windows is supported at the moment.");
    }

    printInitialValues("Source:");
    printInitialValues(`    ${args.srcDir}`);
    printInitialValues("Destination:");
    printInitialValues(`    ${args.dstDir}`);
    printInitialValues("CWD:");
    printInitialValues(`    ${cwd()}`);
    printInitialValues();

    switch (args.mode) {
        case "watch":
            printInitialValues("Watching the source directory and automatically copying changes.");
            const doSyncDebounced = debounce(doSync, DEBOUNCE_MS);
            chokidar.watch(args.srcDir).on("all", async () => {
                doSyncDebounced(args.srcDir, args.dstDir);
            });
            break;
        case "once":
            printInitialValues("Running the sync once.");
            doSync(args.srcDir, args.dstDir);
            break;
        default:
            throw new Error("This should never throw.");
    }
}

// TODO: Port this to a proper arg parser
function getArgs(): ScriptArgs {
    function exitFail() {
        console.log(HELP_TEXT);
        exit(1);
    }

    let mode: unknown;
    let srcDir: unknown;
    let dstDir: unknown;
    if (argv.length === 4) {
        mode = "watch";
        srcDir = argv[2];
        dstDir = argv[3];
    } else if (argv.length === 5) {
        mode = argv[2];
        srcDir = argv[3];
        dstDir = argv[4];
    } else {
        exitFail();
    }

    if (typeof mode !== "string") {
        throw new Error("Unexpected type.");
    }
    if (typeof srcDir !== "string") {
        throw new Error("Unexpected type.");
    }
    if (typeof dstDir !== "string") {
        throw new Error("Unexpected type.");
    }

    switch (mode) {
        case "watch":
        case "once":
            break;
        default:
            exitFail();
            throw new Error("Unreachable exception.");
    }

    // TODO: Validate the paths

    return {
        mode,
        srcDir,
        dstDir,
    };
}

await run(getArgs());