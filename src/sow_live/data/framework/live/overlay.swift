// sow-overlay: a translucent, always-on-top panel for SoW Live.
//
// - Floats above other apps, including full-screen Teams/Zoom/Meet.
// - Excluded from screen sharing and screenshots (sharingType = .none), so the
//   customer never sees it when you share your screen.
// - Does not steal focus from the meeting app until you click into it.
//
// Usage: sow-overlay <url>      (the url is served by `sow-live start`)
// Build: swiftc -O -o sow-overlay overlay.swift

import AppKit
import WebKit

final class OverlayPanel: NSPanel {
    override var canBecomeKey: Bool { true }
    override var canBecomeMain: Bool { false }
    // Panels close on Esc (cancelOperation) and Cmd-W (performClose). Never let a keystroke
    // typed into the command box close the overlay mid-call.
    override func cancelOperation(_ sender: Any?) {}
    override func performClose(_ sender: Any?) {}
    override func close() { orderOut(nil) }
    override func performKeyEquivalent(with event: NSEvent) -> Bool {
        let flags = event.modifierFlags.intersection(.deviceIndependentFlagsMask)
        if flags == .command, let ch = event.charactersIgnoringModifiers?.lowercased(), ch == "w" || ch == "q" || ch == "h" || ch == "m" {
            return true  // swallow Cmd-W/Q/H/M; End call or `quit` in the terminal stops the session
        }
        return super.performKeyEquivalent(with: event)
    }
}

final class AppDelegate: NSObject, NSApplicationDelegate, WKScriptMessageHandler {
    var panel: OverlayPanel!
    var web: WKWebView!
    let url: URL

    init(url: URL) { self.url = url }

    func applicationDidFinishLaunching(_ notification: Notification) {
        let screen = NSScreen.main?.visibleFrame ?? NSRect(x: 0, y: 0, width: 1440, height: 900)
        let w: CGFloat = 460, h: CGFloat = min(760, screen.height - 40)
        let frame = NSRect(x: screen.maxX - w - 16, y: screen.maxY - h - 16, width: w, height: h)

        panel = OverlayPanel(contentRect: frame,
                             styleMask: [.titled, .resizable, .fullSizeContentView, .nonactivatingPanel, .utilityWindow],
                             backing: .buffered, defer: false)
        panel.titleVisibility = .hidden
        panel.titlebarAppearsTransparent = true
        panel.isMovableByWindowBackground = true
        panel.level = .floating
        panel.collectionBehavior = [.canJoinAllSpaces, .fullScreenAuxiliary, .stationary]
        panel.hidesOnDeactivate = false
        panel.isOpaque = false
        panel.backgroundColor = .clear
        panel.hasShadow = true
        panel.sharingType = .none          // hidden from screen sharing / recording
        panel.setFrameAutosaveName("SoWLiveOverlay")

        let config = WKWebViewConfiguration()
        config.userContentController.add(self, name: "overlay")
        web = WKWebView(frame: panel.contentView!.bounds, configuration: config)
        web.autoresizingMask = [.width, .height]
        web.setValue(false, forKey: "drawsBackground")
        panel.contentView = web
        web.load(URLRequest(url: url))
        panel.orderFrontRegardless()
    }

    // Messages from the page: {"cmd": "close"} or {"cmd": "level", "value": "top" | "normal"}
    func userContentController(_ controller: WKUserContentController, didReceive message: WKScriptMessage) {
        guard let body = message.body as? [String: Any], let cmd = body["cmd"] as? String else { return }
        switch cmd {
        case "close": NSApp.terminate(nil)
        case "level": panel.level = (body["value"] as? String) == "normal" ? .normal : .floating
        default: break
        }
    }

    func applicationShouldTerminateAfterLastWindowClosed(_ sender: NSApplication) -> Bool { false }
}

guard CommandLine.arguments.count > 1, let url = URL(string: CommandLine.arguments[1]) else {
    FileHandle.standardError.write("usage: sow-overlay <url>\n".data(using: .utf8)!)
    exit(2)
}
signal(SIGTERM) { _ in exit(0) }
let app = NSApplication.shared
app.setActivationPolicy(.accessory)   // no Dock icon, no menu bar takeover
let delegate = AppDelegate(url: url)
app.delegate = delegate
app.run()
