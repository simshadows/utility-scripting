/*
 *   file: utils.ts
 * author: simshadows <contact@simshadows.com>
 */

export const PLACEHOLDER = "TODO_THE_DEVELOPER_MUST_EDIT_THIS";

export function isWindows(): boolean {
    return process.platform === "win32";
}

export function mustReadStr(s: unknown): string {
    if (typeof s !== "string") {
        throw new Error("TODO write error description");
    }
    if (s.length === 0) {
        throw new Error("TODO write error description");
    }
    return s;
}

export function wrapXML(s: string) {
    return `<Generated>\n\n${s}\n\n</Generated>`;
}

export function parseDollarAmount(s: string): number {
    s = s.trim();
    if (!(/^\$[0-9,]+$/g).test(s)) {
        throw new Error(`String is not an expected dollar amount format: ${s}`);
    }
    s = s.replaceAll("$", "");
    s = s.replaceAll(",", "");
    // We do another check for sanity
    if (!(/^[0-9]+$/g).test(s)) {
        throw new Error(`This should never throw. ${s}`);
    }
    const n = Number(s);
    if (isNaN(n) || !Number.isInteger(n) || (n <= 0)) {
        throw new Error(`Unexpected dollar amount: ${n}`);
    }
    return n;
}
