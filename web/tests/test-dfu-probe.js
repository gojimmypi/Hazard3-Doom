"use strict";

(async () => {
    const results = document.getElementById("results");
    let passed = 0;
    let failed = 0;

    async function check(label, test) {
        try {
            await test();
            passed++;
            results.textContent += "PASS " + label + "\n";
        } catch (error) {
            failed++;
            results.textContent += "FAIL " + label + ": " + error.message + "\n";
        }
    }

    function equal(actual, expected) {
        if (actual !== expected) throw new Error("Expected " + expected + ", got " + actual);
    }

    function throws(fn, pattern) {
        try {
            fn();
        } catch (error) {
            if (pattern.test(error.message)) return;
            throw error;
        }
        throw new Error("Expected an exception");
    }

    const device = {
        vendorId: 0x1d50, productId: 0x614b, productName: "ULX4M-LS FPGA (DFU)",
        configurations: [{configurationValue: 1, interfaces: [{interfaceNumber: 0, alternates: [
            {interfaceClass: 0xfe, interfaceSubclass: 1, interfaceProtocol: 2, alternateSetting: 0},
            {interfaceClass: 0xfe, interfaceSubclass: 1, interfaceProtocol: 1, alternateSetting: 1}
        ]}]}]
    };
    await check("Exclude runtime DFU interface", () => equal(describeDfu(device).interfaces.length, 1));
    await check("Recognize DFU alternate 0", () => equal(describeDfu(device).interfaces[0].alternate, 0));
    await check("Reject wrong USB VID/PID", () => throws(() => describeDfu({...device, productId: 0}), /VID\/PID/));
    await check("Reject missing DFU interface", () => throws(() => describeDfu({...device, configurations: []}), /No DFU-mode/));
    for (const signature of ["FWTN", "FWTF", "FAIL"]) {
        const data = new DataView(new ArrayBuffer(24));
        for (let i = 0; i < 4; i++) data.setUint8(i, signature.charCodeAt(i));
        await check("Profile " + signature, () => {
            if (signature === "FAIL") throws(() => describeGateMateProfile(data), /Unrecognized/);
            else equal(describeGateMateProfile(data), signature);
        });
    }
    await check("Reject short profile response", () => throws(() => describeGateMateProfile(new DataView(new ArrayBuffer(4))), /length/));

    // Exercise the same asynchronous handler as the real panel. The fake USB
    // object permits only chooser, open, the exact vendor IN request and close.
    const chooser = ["requestDevice", {filters: [{vendorId: 0x1d50, productId: 0x614b}]}];
    const profileIn = ["controlTransferIn", {requestType: "vendor", recipient: "device",
        request: 0x5d, value: 0, index: 0}, 24];
    const readOnly = [chooser, ["open"], profileIn, ["close"]];

    function profileData(signature) {
        const data = new DataView(new ArrayBuffer(24));
        for (let i = 0; i < 4; i++) data.setUint8(i, signature.charCodeAt(i));
        return data;
    }

    async function transaction(options = {}) {
        const calls = [];
        const board = {value: options.board || "ulx5m", disabled: false};
        const probe = {disabled: false};
        const status = {textContent: ""};
        const log = {textContent: ""};
        const fake = {
            ...device,
            productName: options.product || "ULX5M-GS FPGA (DFU Probe)",
            configurations: [{configurationValue: 1, interfaces: [{interfaceNumber: 0,
                alternates: (options.alternates || [0]).map(alternateSetting => ({
                    interfaceClass: 0xfe, interfaceSubclass: 1,
                    interfaceProtocol: options.protocol || 2, alternateSetting
                }))}]}],
            opened: false,
            async open() {
                calls.push(["open"]);
                if (options.openError) throw options.openError;
                this.opened = true;
            },
            async controlTransferIn(...args) {
                calls.push(["controlTransferIn", ...args]);
                if (options.transferError) throw options.transferError;
                return {status: options.transferStatus || "ok",
                    data: profileData(options.signature || "FWTF")};
            },
            async close() {
                calls.push(["close"]);
                if (options.closeError) throw options.closeError;
                this.opened = false;
            }
        };
        // Record forbidden or unexpected operations even if the handler catches
        // the exception; exact trace assertions must then fail.
        const guarded = new Proxy(fake, {
            get(target, key, receiver) {
                if (key in target || key === "then") return Reflect.get(target, key, receiver);
                return (...args) => {
                    calls.push([String(key), ...args]);
                    throw new Error("Unexpected USB operation: " + String(key));
                };
            }
        });
        const usb = {
            async requestDevice(...args) {
                calls.push(["requestDevice", ...args]);
                equal(board.disabled, true);
                equal(probe.disabled, true);
                if (options.chooserError) throw options.chooserError;
                return guarded;
            }
        };
        const pending = runDfuProbe(usb, board, probe, status, log);
        equal(board.disabled, true);
        equal(probe.disabled, true);
        await pending;
        equal(board.disabled, false);
        equal(probe.disabled, false);
        return {calls, status: status.textContent, log: log.textContent};
    }

    function expectTrace(result, expected) {
        equal(JSON.stringify(result.calls), JSON.stringify(expected));
    }

    function contains(text, expected) {
        if (!text.includes(expected)) throw new Error("Missing log text: " + expected);
    }

    function rejected(result, expected, trace = [chooser]) {
        expectTrace(result, trace);
        equal(result.status, "DFU probe not confirmed");
        contains(result.log, expected);
        contains(result.log, "No flash write attempted.");
    }

    for (const signature of ["FWTF", "FWTN"]) {
        await check("Read-only transaction " + signature, async () => {
            const result = await transaction({signature});
            expectTrace(result, readOnly);
            equal(result.status, signature === "FWTF" ?
                "FWTF secondary writer detected (read-only in browser)" :
                "FWTN golden recovery profile (read-only)");
            contains(result.log, "ULX5M firmware profile: " + signature);
            contains(result.log, "No FPGA configuration or flash writes performed.");
        });
    }
    await check("ULX4M descriptor only", async () => {
        const result = await transaction({board: "ulx4m", product: "ULX4M-LS FPGA (DFU)"});
        expectTrace(result, [chooser]);
        equal(result.status, "ULX4M DFU descriptor matched (not proof of board identity)");
    });
    await check("Reject runtime without USB transfers", async () => {
        rejected(await transaction({protocol: 1}), "No DFU-mode interface");
    });
    await check("Reject ULX5M selected as ULX4M", async () => {
        rejected(await transaction({board: "ulx4m"}), "does not identify ULX4M");
    });
    await check("Reject ULX4M selected as ULX5M", async () => {
        rejected(await transaction({product: "ULX4M-LS FPGA (DFU)"}), "does not identify ULX5M");
    });
    await check("Reject ULX4M upgrade alternate", async () => {
        rejected(await transaction({board: "ulx4m", product: "ULX4M-LS FPGA (DFU)",
            alternates: [0, 5]}), "no bootloader-upgrade alternate 5");
    });
    await check("Chooser cancellation restores controls", async () => {
        const result = await transaction({chooserError: new DOMException("No device selected", "NotFoundError")});
        expectTrace(result, [chooser]);
        equal(result.status, "USB selection cancelled");
        equal(result.log, "No USB device selected.\nNo flash write attempted.");
    });
    await check("Chooser security error remains an error", async () => {
        rejected(await transaction({chooserError: new DOMException("Permission denied", "SecurityError")}),
            "Permission denied");
    });
    await check("Open NotFoundError is not cancellation", async () => {
        rejected(await transaction({openError: new DOMException("Device gone", "NotFoundError")}),
            "Device gone", [chooser, ["open"]]);
    });
    await check("Transfer NotFoundError is not cancellation", async () => {
        rejected(await transaction({transferError: new DOMException("Device disconnected", "NotFoundError")}),
            "Device disconnected", readOnly);
    });
    await check("Stalled transfer closes device", async () => {
        rejected(await transaction({transferStatus: "stall"}), "USB profile request failed: stall", readOnly);
    });
    await check("Invalid profile closes device", async () => {
        rejected(await transaction({signature: "FAIL"}), "Unrecognized ULX5M firmware profile", readOnly);
    });
    await check("Close failure remains visible and controls recover", async () => {
        const result = await transaction({closeError: new Error("Close failed")});
        expectTrace(result, readOnly);
        contains(result.log, "USB close failed: Close failed");
    });

    const summary = document.getElementById("summary");
    summary.textContent = passed + " passed, " + failed + " failed";
    summary.dataset.status = failed ? "fail" : "pass";
    document.title = (failed ? "FAIL" : "PASS") + " - USB DFU tests";
})();
