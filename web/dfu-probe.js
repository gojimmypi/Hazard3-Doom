"use strict";

function describeDfu(device) {
    // The shared VID/PID is not a board identity. Require a DFU-mode interface.
    if (device.vendorId !== 0x1d50 || device.productId !== 0x614b) {
        throw new Error("Unexpected USB VID/PID.");
    }
    const interfaces = [];
    for (const configuration of device.configurations || []) {
        for (const iface of configuration.interfaces) {
            for (const alt of iface.alternates) {
                if (alt.interfaceClass === 0xfe && alt.interfaceSubclass === 1 && alt.interfaceProtocol === 2) {
                    interfaces.push({configuration: configuration.configurationValue, interface: iface.interfaceNumber,
                        alternate: alt.alternateSetting, name: alt.interfaceName || ""});
                }
            }
        }
    }
    if (!interfaces.length) throw new Error("No DFU-mode interface found (FE/01/02).");
    return {product: device.productName || "Unknown product", interfaces};
}

function describeGateMateProfile(data) {
    // The vendor IN status request has a fixed, 24-byte response on supported firmware.
    if (!data || data.byteLength !== 24) throw new Error("Unexpected ULX5M profile response length.");
    const signature = String.fromCharCode(...new Uint8Array(data.buffer, data.byteOffset, 4));
    if (signature !== "FWTN" && signature !== "FWTF") throw new Error("Unrecognized ULX5M firmware profile.");
    return signature;
}

// Shared by the device panel and offline transaction tests.
async function runDfuProbe(usb, board, probe, status, log) {
    const selectedBoard = board.value;
    probe.disabled = true;
    board.disabled = true;
    log.textContent = "";
    status.textContent = "Probing USB DFU...";
    let device;
    try {
        try {
            device = await usb.requestDevice({filters: [{vendorId: 0x1d50, productId: 0x614b}]});
        } catch (error) {
            if (error.name !== "NotFoundError") throw error;
            status.textContent = "USB selection cancelled";
            log.textContent = "No USB device selected.\nNo flash write attempted.";
            return;
        }
        const description = describeDfu(device);
        const lines = ["USB VID:PID 1d50:614b", "Product descriptor: " + description.product];
        for (const iface of description.interfaces) {
            lines.push("DFU configuration " + iface.configuration + ", interface " + iface.interface + ", alternate " + iface.alternate + (iface.name ? ": " + iface.name : ""));
        }
        log.textContent = lines.join("\n");
        // Do not send vendor requests to a device selected as ULX4M. The shared USB ID alone proves neither board.
        if (selectedBoard === "ulx5m") {
            if (!/ULX5M/i.test(description.product)) {
                throw new Error("USB product descriptor does not identify ULX5M; refusing the vendor profile query.");
            }
            await device.open();
            // This is the existing ULX5M updater's read-only vendor-to-host profile request.
            // Do not set configuration, claim interfaces, or send any OUT requests.
            const result = await device.controlTransferIn({requestType: "vendor", recipient: "device", request: 0x5d, value: 0, index: 0}, 24);
            if (result.status !== "ok") throw new Error("USB profile request failed: " + result.status);
            const profile = describeGateMateProfile(result.data);
            log.textContent += "\nULX5M firmware profile: " + profile;
            status.textContent = profile === "FWTN" ? "FWTN golden recovery profile (read-only)" : "FWTF secondary writer detected (read-only in browser)";
        } else {
            if (!/ULX4M/i.test(description.product) || /ULX5M/i.test(description.product)) {
                throw new Error("USB product descriptor does not identify ULX4M.");
            }
            if (!description.interfaces.some(iface => iface.alternate === 0) || description.interfaces.some(iface => iface.alternate === 5)) {
                throw new Error("Expected ordinary ULX4M DFU with alternate 0 and no bootloader-upgrade alternate 5.");
            }
            status.textContent = "ULX4M DFU descriptor matched (not proof of board identity)";
        }
        log.textContent += "\nNo FPGA configuration or flash writes performed.";
    } catch (error) {
        status.textContent = "DFU probe not confirmed";
        log.textContent += (log.textContent ? "\n" : "") + error.message + "\nNo flash write attempted.";
    } finally {
        if (device && device.opened) {
            try { await device.close(); } catch (error) { log.textContent += "\nUSB close failed: " + error.message; }
        }
        board.disabled = false;
        probe.disabled = false;
    }
}

// The offline browser tests load these same helpers without the device panel.
if (document.getElementById("dfuBoard")) {
    const board = document.getElementById("dfuBoard");
    const probe = document.getElementById("dfuProbeButton");
    const status = document.getElementById("dfuProbeStatus");
    const log = document.getElementById("dfuProbeLog");
    const guidance = document.getElementById("dfuBoardGuidance");
    const supported = "usb" in navigator;
    function updateGuidance() {
        guidance.textContent = board.value === "ulx4m"
            ? "ULX4M: hold BTN2 during power-up to enter ordinary DFU. The native user-image workflow uses alternate 0; do not use the bootloader-upgrade mode."
            : "ULX5M-GS: BTN2 selects DFU on a configured bootloader. With power removed, select SPI-active boot for the installed primary. FWTN is the golden recovery profile; FWTF is a separate opt-in secondary writer.";
        log.textContent = "";
        status.textContent = supported ? "Not probed" : "WebUSB unavailable; use Chrome or Edge over HTTPS or localhost.";
    }
    board.addEventListener("change", updateGuidance);
    probe.disabled = !supported;
    updateGuidance();
    probe.addEventListener("click", () => runDfuProbe(navigator.usb, board, probe, status, log));
}
