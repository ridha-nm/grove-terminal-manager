import SwiftUI
import AppKit
import WebKit
import UserNotifications
import CryptoKit
import Combine

// MARK: - Model

struct Worker: Codable, Identifiable, Equatable {
    var id: String
    var kind: String?
    var state: String
    var project: String?
    var title: String?
    var cwd: String?
    var tty: String?
    var app: String?
    var since: Double?
    var started: Double?
    var exited: Int?
    var pid: Int?
    var vscodePid: Int? = nil
}

struct Payload: Codable {
    var workers: [Worker]
    var now: Double
}

// MARK: - User customisation (~/.grove/config.json and ~/.grove/animals/*.json)

func groveHome() -> URL {
    FileManager.default.homeDirectoryForCurrentUser.appendingPathComponent(".grove")
}

func loadConfig() -> [String: Any] {
    let url = groveHome().appendingPathComponent("config.json")
    guard let data = try? Data(contentsOf: url),
          let obj = try? JSONSerialization.jsonObject(with: data) as? [String: Any] else {
        return ["theme": "garden"]
    }
    return obj
}

func loadAnimals() -> [[String: Any]] {
    var dirs: [URL] = []
    if let res = Bundle.main.resourceURL?.appendingPathComponent("animals") { dirs.append(res) }
    dirs.append(groveHome().appendingPathComponent("animals"))
    var byName: [String: [String: Any]] = [:]
    var order: [String] = []
    let fm = FileManager.default
    for dir in dirs {
        guard let files = try? fm.contentsOfDirectory(at: dir, includingPropertiesForKeys: nil) else { continue }
        for f in files where f.pathExtension == "json" {
            guard let data = try? Data(contentsOf: f),
                  let obj = try? JSONSerialization.jsonObject(with: data) as? [String: Any],
                  let name = obj["name"] as? String else { continue }
            if byName[name] == nil { order.append(name) }
            byName[name] = obj   // later dirs (user) override built-ins
        }
    }
    return order.compactMap { byName[$0] }
}

func processAlive(_ pid: Int32) -> Bool {
    if pid <= 1 { return true }
    if kill(pid, 0) == 0 { return true }
    return errno == EPERM
}

let THEME_ORDER = ["garden", "ocean", "cozy", "wild", "space"]

func themeDefaultAnimal(_ theme: String) -> String {
    switch theme {
    case "ocean": return "mermaid"
    case "cozy": return "cat"
    case "wild": return "puff"
    default: return "critter"
    }
}

func saveConfig(_ cfg: [String: Any]) {
    let fm = FileManager.default
    try? fm.createDirectory(at: groveHome(), withIntermediateDirectories: true)
    if let data = try? JSONSerialization.data(withJSONObject: cfg, options: [.prettyPrinted, .sortedKeys]) {
        try? data.write(to: groveHome().appendingPathComponent("config.json"))
    }
}


// MARK: - Animal icon helpers (mirror scene.html logic for toast icon)

func jsHash(_ s: String) -> Int {
    // mirrors scene.html hash(): FNV-1a with JS int32 semantics (Math.imul + Math.abs)
    var h = Int32(bitPattern: 2166136261)
    for b in s.utf8 { h ^= Int32(b); h = h &* 16777619 }
    return abs(Int(h))
}

func hexToHsl(_ hexIn: String) -> (h: Double, l: Double, s: Double) {
    var hex = hexIn.replacingOccurrences(of: "#", with: "")
    if hex.count == 3 { hex = hex.map { "\($0)\($0)" }.joined() }
    let r = Double(Int(hex.prefix(2), radix: 16) ?? 255) / 255
    let g = Double(Int(hex.dropFirst(2).prefix(2), radix: 16) ?? 255) / 255
    let b = Double(Int(hex.dropFirst(4).prefix(2), radix: 16) ?? 255) / 255
    let mx = max(r, g, b), mn = min(r, g, b)
    var h = 0.0, sat = 0.0
    let l = (mx + mn) / 2
    if mx != mn {
        let d = mx - mn
        sat = l > 0.5 ? d / (2 - mx - mn) : d / (mx + mn)
        if mx == r { h = ((g - b) / d + (g < b ? 6 : 0)) / 6 }
        else if mx == g { h = ((b - r) / d + 2) / 6 }
        else { h = ((r - g) / d + 4) / 6 }
    }
    return (h, l, sat)
}

func hslToHex(_ hIn: Double, _ s: Double, _ l: Double) -> String {
    let h = ((hIn.truncatingRemainder(dividingBy: 1)) + 1).truncatingRemainder(dividingBy: 1)
    func hue2rgb(_ p: Double, _ q: Double, _ tIn: Double) -> Double {
        var t = tIn
        if t < 0 { t += 1 }; if t > 1 { t -= 1 }
        if t < 1/6 { return p + (q - p) * 6 * t }
        if t < 1/2 { return q }
        if t < 2/3 { return p + (q - p) * (2/3 - t) * 6 }
        return p
    }
    var r = l, g = l, b = l
    if s != 0 {
        let q = l < 0.5 ? l * (1 + s) : l + s - l * s
        let p2 = 2 * l - q
        r = hue2rgb(p2, q, h + 1/3); g = hue2rgb(p2, q, h); b = hue2rgb(p2, q, h - 1/3)
    }
    func to(_ x: Double) -> String { String(format: "%02x", Int(round(max(0, min(1, x)) * 255))) }
    return "#" + to(r) + to(g) + to(b)
}

func relLumS(_ hex: String) -> Double {
    var hx = hex.replacingOccurrences(of: "#", with: "")
    if hx.count == 3 { hx = hx.map { "\($0)\($0)" }.joined() }
    let vals = [0, 2, 4].map { i -> Double in
        let idx = hx.index(hx.startIndex, offsetBy: i)
        let v = Double(Int(hx[idx...].prefix(2), radix: 16) ?? 0) / 255
        return v <= 0.03928 ? v / 12.92 : pow((v + 0.055) / 1.055, 2.4)
    }
    return 0.2126 * vals[0] + 0.7152 * vals[1] + 0.0722 * vals[2]
}

func applyRoleColorS(_ palette: inout [String: String], chars: [String], color: String) {
    if chars.isEmpty { return }
    let t = hexToHsl(color)
    let orig = chars.map { ($0, hexToHsl(palette[$0] ?? "#ffffff")) }
    var sum = 0.0
    for o in orig { sum += o.1.l }
    let avgL = sum / Double(orig.count)
    for (ch, o) in orig {
        let rel = avgL > 0.02 ? (o.l - avgL) / avgL : 0
        let l = max(0.07, min(0.96, t.l + rel * 0.42))
        palette[ch] = hslToHex(t.h, max(0.05, t.s), l)
    }
}

func guardFeaturesS(_ palette: inout [String: String], roles: [String: [String]]) {
    let roleChars = Set(roles.values.flatMap { $0 })
    let featLums = palette.filter { !roleChars.contains($0.key) }.map { relLumS($0.value) }
    if featLums.isEmpty { return }
    let minF = featLums.min()!, maxF = featLums.max()!
    func dist(_ lum: Double) -> Double { featLums.map { abs($0 - lum) }.min() ?? 1 }
    for chars in roles.values {
        for ch in chars {
            guard let hx = palette[ch] else { continue }
            let hsl = hexToHsl(hx)
            if dist(relLumS(hx)) >= 0.05 { continue }
            var bestHex = hx, bestScore = dist(relLumS(hx))
            for target in [maxF + 0.06, minF - 0.06] where target > 0.005 && target <= 0.95 {
                var lo = 0.02, hi = 0.99
                for _ in 0..<18 {
                    let mid = (lo + hi) / 2
                    if relLumS(hslToHex(hsl.h, hsl.s, mid)) < target { lo = mid } else { hi = mid }
                }
                let cand = hslToHex(hsl.h, hsl.s, (lo + hi) / 2)
                let sc = dist(relLumS(cand))
                if sc > bestScore { bestScore = sc; bestHex = cand }
                if sc >= 0.05 { bestHex = cand; break }
            }
            palette[ch] = bestHex
        }
    }
}

let THEME_POOLS_S: [String: [String]] = [
    "garden": ["critter", "rabbit", "guinea-pig", "mouse", "hamster", "capybara", "llama", "alpaca", "deer", "hedgehog", "squirrel", "fox"],
    "ocean": ["mermaid", "goldfish", "otter", "penguin", "bubbleshell", "dragon"],
    "cozy": ["cat", "dog", "kitten", "puppy", "rabbit", "hamster", "guinea-pig", "mouse", "rat", "ferret", "parrot", "budgie", "goldfish"],
    "wild": ["puff", "emberling", "leafsprout", "dragon", "unicorn", "moonmoth", "critter", "fox", "squirrel", "hedgehog", "deer", "bear", "raccoon", "mini-reid"],
    "space": ["robot", "moonmoth", "unicorn", "dragon", "puff", "critter", "mini-reid"]
]

struct ToastAnimal {
    var palette: [String: String]
    var frames: [[String]]
    var frameMs: Double
}

func resolveToastAnimal(for w: Worker, all: [Worker]) -> ToastAnimal? {
    let cfg = loadConfig()
    let packs = loadAnimals()
    let byName = Dictionary(packs.compactMap { p -> (String, [String: Any])? in
        guard let n = p["name"] as? String else { return nil }
        return (n, p)
    }, uniquingKeysWith: { a, _ in a })
    let proj = w.project ?? ""
    let theme = cfg["theme"] as? String ?? "garden"
    let assign = cfg["assign"] as? [String: Any] ?? [:]
    var packName: String? = nil
    if let wanted = assign[w.id] ?? assign[proj] {
        if let arr = wanted as? [String] {
            if let first = arr.first(where: { byName[$0] != nil }) { packName = first } // most liked = top 1
        } else if let sVal = wanted as? String, !sVal.isEmpty, byName[sVal] != nil {
            packName = sVal
        }
    }
    if packName == nil, let favs = cfg["favorites"] as? [String] {
        let pool = favs.filter { byName[$0] != nil }
        if !pool.isEmpty {
            // rotate across terminals in the same stable order as scene.html (project, then id)
            if proj.isEmpty || w.id == "empty" {
                packName = pool[0]
            } else {
                let stable = all.sorted { a, b in
                    let pa = (a.project ?? "").lowercased(), pb = (b.project ?? "").lowercased()
                    if pa != pb { return pa < pb }
                    return (a.id) < (b.id)
                }
                let idx = stable.firstIndex(where: { $0.id == w.id }) ?? 0
                packName = pool[idx % pool.count]
            }
        }
    }
    if packName == nil {
        for (_, v) in assign {
            if let arr = v as? [String], let first = arr.first(where: { byName[$0] != nil }) { packName = first; break }
            if let sVal = v as? String, byName[sVal] != nil { packName = sVal; break }
        }
    }
    if packName == nil {
        packName = byName["critter"] != nil ? "critter" : packs.first?["name"] as? String
    }
    guard let name = packName ?? packs.first?["name"] as? String, let pack = byName[name] else { return nil }
    guard let palette = pack["palette"] as? [String: String] else { return nil }
    let framesDict = pack["frames"] as? [String: [[String]]] ?? [:]
    let frames = framesDict[w.state] ?? framesDict["idle"] ?? []
    let frameMs = (pack["frameMs"] as? Double) ?? 240
    return ToastAnimal(palette: palette, frames: frames, frameMs: frameMs)
}

// MARK: - In-app toast (used when system notifications are unavailable, e.g. ad-hoc signed build)

final class ToastCloseButton: NSButton {
    override func draw(_ dirtyRect: NSRect) {
        let circle = NSBezierPath(ovalIn: bounds.insetBy(dx: 1, dy: 1))
        NSColor(calibratedWhite: isHighlighted ? 0.45 : 0.25, alpha: 1).setFill()
        circle.fill()
        NSColor(calibratedWhite: 0.6, alpha: 1).setStroke()
        circle.lineWidth = 1
        circle.stroke()
        let b = bounds.insetBy(dx: 6.5, dy: 6.5)
        let cross = NSBezierPath()
        cross.move(to: NSPoint(x: b.minX, y: b.minY)); cross.line(to: NSPoint(x: b.maxX, y: b.maxY))
        cross.move(to: NSPoint(x: b.minX, y: b.maxY)); cross.line(to: NSPoint(x: b.maxX, y: b.minY))
        cross.lineWidth = 1.8
        cross.lineCapStyle = .round
        NSColor.white.setStroke()
        cross.stroke()
    }
    // The toast never becomes key, so the first click must count.
    override func acceptsFirstMouse(for event: NSEvent?) -> Bool { true }
}

final class ToastView: NSView {
    let onClose: () -> Void
    let onTap: () -> Void
    let accent: NSColor
    let kindText: String
    let projectText: String
    let detailText: String
    let frames: [[String]]
    let palette: [String: String]
    let frameMs: Double
    var frameIndex = 0
    var timer: Timer?

    init(frame: NSRect, kind: String, project: String, detail: String, accent: NSColor,
         animal: ToastAnimal?, onClose: @escaping () -> Void, onTap: @escaping () -> Void) {
        self.onClose = onClose
        self.kindText = "GROVE · " + kind.uppercased()
        self.projectText = project
        self.detailText = detail
        self.accent = accent
        self.frames = animal?.frames ?? []
        self.palette = animal?.palette ?? [:]
        self.frameMs = animal?.frameMs ?? 240
        self.onTap = onTap
        super.init(frame: frame)
        let close = ToastCloseButton(frame: NSRect(x: bounds.width - 24, y: bounds.height - 24, width: 20, height: 20))
        close.title = ""
        close.isBordered = false
        close.target = self
        close.action = #selector(closeTapped)
        close.toolTip = "Close"
        close.setAccessibilityLabel("Close notification")
        addSubview(close)
        if frames.count > 1 {
            let t = Timer(timeInterval: max(0.08, frameMs / 1000), repeats: true) { [weak self] _ in
                guard let self = self else { return }
                self.frameIndex = (self.frameIndex + 1) % max(1, self.frames.count)
                self.needsDisplay = true
            }
            RunLoop.main.add(t, forMode: .common)
            timer = t
        }
    }

    required init?(coder: NSCoder) { nil }

    deinit { timer?.invalidate() }

    func color(_ hex: String) -> NSColor {
        var hx = hex.replacingOccurrences(of: "#", with: "")
        if hx.count == 3 { hx = hx.map { "\($0)\($0)" }.joined() }
        let r = CGFloat(Int(hx.prefix(2), radix: 16) ?? 0) / 255
        let g = CGFloat(Int(hx.dropFirst(2).prefix(2), radix: 16) ?? 0) / 255
        let b = CGFloat(Int(hx.dropFirst(4).prefix(2), radix: 16) ?? 0) / 255
        return NSColor(calibratedRed: r, green: g, blue: b, alpha: 1)
    }

    override func draw(_ dirtyRect: NSRect) {
        let bg = NSBezierPath(roundedRect: bounds.insetBy(dx: 1, dy: 1), xRadius: 10, yRadius: 10)
        NSColor(calibratedRed: 0.08, green: 0.085, blue: 0.17, alpha: 1.0).setFill()
        bg.fill()
        accent.setStroke()
        bg.lineWidth = 2
        bg.stroke()

        // animal icon tile (animated)
        let iconBox = NSRect(x: 10, y: (bounds.height - 64) / 2, width: 64, height: 64)
        let tile = NSBezierPath(roundedRect: iconBox, xRadius: 6, yRadius: 6)
        NSColor(calibratedRed: 0.047, green: 0.06, blue: 0.15, alpha: 1).setFill()
        tile.fill()
        NSColor(calibratedRed: 0.17, green: 0.165, blue: 0.32, alpha: 1).setStroke()
        tile.lineWidth = 2
        tile.stroke()
        if !frames.isEmpty {
            let frame = frames[frameIndex % frames.count]
            let rows = frame.count
            let cols = frame.map { $0.count }.max() ?? 0
            let maxDim = max(rows, cols, 1)
            let scale = max(1.0, floor(58.0 / Double(maxDim)))
            let w = Double(cols) * scale, h = Double(rows) * scale
            let ox = iconBox.minX + (iconBox.width - CGFloat(w)) / 2
            let oy = iconBox.minY + (iconBox.height - CGFloat(h)) / 2
            for (r, line) in frame.enumerated() {
                for (c, ch) in line.enumerated() {
                    if ch == "." || ch == " " { continue }
                    guard let hx = palette[String(ch)] else { continue }
                    color(hx).setFill()
                    NSRect(x: ox + CGFloat(Double(c) * scale), y: oy + CGFloat(Double(rows - 1 - r) * scale),
                           width: CGFloat(scale), height: CGFloat(scale)).fill()
                }
            }
        }

        let ps = NSMutableParagraphStyle()
        ps.lineBreakMode = .byTruncatingTail
        let kAttrs: [NSAttributedString.Key: Any] = [
            .font: NSFont.monospacedSystemFont(ofSize: 9, weight: .bold),
            .foregroundColor: accent,
            .paragraphStyle: ps,
        ]
        let pAttrs: [NSAttributedString.Key: Any] = [
            .font: NSFont.monospacedSystemFont(ofSize: 14, weight: .bold),
            .foregroundColor: NSColor(calibratedRed: 1, green: 0.914, blue: 0.788, alpha: 1),
            .paragraphStyle: ps,
        ]
        let dAttrs: [NSAttributedString.Key: Any] = [
            .font: NSFont.monospacedSystemFont(ofSize: 10, weight: .regular),
            .foregroundColor: NSColor(calibratedWhite: 0.82, alpha: 1),
            .paragraphStyle: ps,
        ]
        let x: CGFloat = 84, w = bounds.width - 98
        (kindText as NSString).draw(in: NSRect(x: x, y: bounds.height - 21, width: w, height: 12), withAttributes: kAttrs)
        (projectText as NSString).draw(in: NSRect(x: x, y: bounds.height - 41, width: w, height: 18), withAttributes: pAttrs)
        (detailText as NSString).draw(in: NSRect(x: x, y: 11, width: w, height: 14), withAttributes: dAttrs)
    }

    @objc private func closeTapped() { onClose() }
    override func mouseDown(with event: NSEvent) { onTap() }
    override func acceptsFirstMouse(for event: NSEvent?) -> Bool { true }
    override func resetCursorRects() { addCursorRect(bounds, cursor: .pointingHand) }
}

final class ToastManager {
    static let shared = ToastManager()
    private var panel: NSPanel?
    private var dismissWork: DispatchWorkItem?

    func show(kind: String, project: String, detail: String, accent: NSColor, animal: ToastAnimal?, onTap: @escaping () -> Void) {
        dismiss()
        guard let screen = NSScreen.main ?? NSScreen.screens.first else { return }
        let w: CGFloat = 360, h: CGFloat = 76
        let f = screen.visibleFrame
        let rect = NSRect(x: f.maxX - w - 14, y: f.maxY - h - 4, width: w, height: h)
        let p = NSPanel(contentRect: rect, styleMask: [.borderless, .nonactivatingPanel], backing: .buffered, defer: false)
        p.level = .statusBar
        p.isOpaque = false
        p.backgroundColor = .clear
        p.hasShadow = true
        p.isReleasedWhenClosed = false
        p.collectionBehavior = [.canJoinAllSpaces, .fullScreenAuxiliary]
        p.contentView = ToastView(frame: NSRect(origin: .zero, size: rect.size), kind: kind, project: project, detail: detail, accent: accent, animal: animal,
                                  onClose: { [weak self] in self?.dismiss() }) { [weak self] in
            self?.dismiss()
            onTap()
        }
        p.orderFrontRegardless()
        panel = p
        let work = DispatchWorkItem { [weak self] in self?.dismiss() }
        dismissWork = work
        DispatchQueue.main.asyncAfter(deadline: .now() + 6, execute: work)
    }

    func dismiss() {
        dismissWork?.cancel()
        dismissWork = nil
        panel?.orderOut(nil)
        panel = nil
    }
}

// MARK: - Notifications

final class Notifier: NSObject, UNUserNotificationCenterDelegate {
    static let shared = Notifier()
    weak var store: GroveStore?

    func userNotificationCenter(_ center: UNUserNotificationCenter,
                                willPresent notification: UNNotification,
                                withCompletionHandler completionHandler: @escaping (UNNotificationPresentationOptions) -> Void) {
        completionHandler([.banner, .sound])
    }

    func userNotificationCenter(_ center: UNUserNotificationCenter,
                                didReceive response: UNNotificationResponse,
                                withCompletionHandler completionHandler: @escaping () -> Void) {
        if let id = response.notification.request.content.userInfo["workerId"] as? String {
            DispatchQueue.main.async { self.store?.jump(id: id) }
        }
        completionHandler()
    }
}

// MARK: - Store

final class GroveStore: ObservableObject {
    @Published var workers: [Worker] = []
    @Published var attentionCount = 0
    @Published var workingCount = 0

    private let dir = FileManager.default.homeDirectoryForCurrentUser.appendingPathComponent(".grove/workers")
    private var timer: Timer?
    private var prevStates: [String: String] = [:]
    private var firstLoad = true
    private var webView: WKWebView?
    private var webReady = false
    private var webActive = false
    private var webSeenVisible = false
    private var webAnimalsSent = false
    private var animalsCache: [[String: Any]]?
    private var lastPushSig: Data?
    private var devWindow: NSWindow?
    private var useSystemNotifications = false

    init() {
        Notifier.shared.store = self
        UNUserNotificationCenter.current().delegate = Notifier.shared
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.6) { [weak self] in
            UNUserNotificationCenter.current().requestAuthorization(options: [.alert, .sound]) { granted, _ in
                DispatchQueue.main.async { self?.useSystemNotifications = granted }
            }
        }
        refresh()
        timer = Timer.scheduledTimer(withTimeInterval: 0.5, repeats: true) { [weak self] _ in
            self?.refresh()
        }
        RunLoop.main.add(timer!, forMode: .common)
        lastUpdateCheck = Date().timeIntervalSince1970
        checkForUpdates()
        if ProcessInfo.processInfo.environment["GROVE_DEV_WINDOW"] == "1" {
            DispatchQueue.main.async { [weak self] in
                guard let self else { return }
                NSApp.setActivationPolicy(.regular)
                let win = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 400, height: 560),
                                   styleMask: [.titled, .closable], backing: .buffered, defer: false)
                win.title = "Grove (dev)"
                win.contentView = NSHostingView(rootView: ContentView(store: self))
                win.center()
                win.makeKeyAndOrderFront(nil)
                NSApp.activate(ignoringOtherApps: true)
                self.devWindow = win
            }
        }
    }

    private var workersSnapshot: [Worker] = []
    private var scanBusy = false
    private var updateState: [String: Any] = ["available": false]
    private var installingUpdate = false
    private var lastScan = 0.0
    private var lastUpdateCheck = 0.0
    private var updateCheckBusy = false

    // scans Terminal.app windows/tabs so already-open / unused terminals show up even without shell integration
    func syncTerminalWindows() {
        if scanBusy { return }
        guard NSWorkspace.shared.runningApplications.contains(where: { $0.bundleIdentifier == "com.apple.Terminal" }) else { return }
        scanBusy = true
        let script = """
        tell application "Terminal"
          set out to ""
          repeat with i from 1 to (count windows)
            try
              set w to window i
              repeat with j from 1 to (count tabs of w)
                set t to tab j of w
                set out to out & (tty of t) & "\t" & (name of w) & "\t" & ((busy of t) as text) & linefeed
              end repeat
            end try
          end repeat
          return out
        end tell
        """
        DispatchQueue.global(qos: .utility).async { [weak self] in
            let p = Process()
            p.executableURL = URL(fileURLWithPath: "/usr/bin/osascript")
            p.arguments = ["-e", script]
            let pipe = Pipe()
            p.standardOutput = pipe
            p.standardError = Pipe()
            var lines: [(String, String, Bool)] = []
            do {
                try p.run()
                let data = pipe.fileHandleForReading.readDataToEndOfFile()
                p.waitUntilExit()
                if let out = String(data: data, encoding: .utf8) {
                    for line in out.split(separator: "\n") {
                        let parts = line.split(separator: "\t", omittingEmptySubsequences: false).map(String.init)
                        if parts.count >= 3 {
                            let tty = parts[0].replacingOccurrences(of: "/dev/", with: "")
                            if tty.hasPrefix("ttys") {
                                lines.append((tty, parts[1], parts[2].trimmingCharacters(in: .whitespaces) == "true"))
                            }
                        }
                    }
                }
            } catch { }
            DispatchQueue.main.async {
                self?.applyTerminalScan(lines)
                self?.scanBusy = false
            }
        }
    }

    // scans running processes for agent CLIs (claude / codex / gemini / ...) on a tty, in VS Code, iTerm, Terminal...
    private var procScanBusy = false

    private func runCapture(_ path: String, _ args: [String]) -> String {
        let p = Process()
        p.executableURL = URL(fileURLWithPath: path)
        p.arguments = args
        let pipe = Pipe()
        p.standardOutput = pipe
        p.standardError = Pipe()
        do {
            try p.run()
            let data = pipe.fileHandleForReading.readDataToEndOfFile()
            p.waitUntilExit()
            return String(data: data, encoding: .utf8) ?? ""
        } catch { return "" }
    }

    func syncAgentProcesses() {
        if procScanBusy { return }
        procScanBusy = true
        DispatchQueue.global(qos: .utility).async { [weak self] in
            let out = self?.runCapture("/bin/ps", ["-axo", "pid=,ppid=,tty=,command="]) ?? ""
            struct Proc { let pid: Int; let ppid: Int; let tty: String; let cmd: String }
            var procs: [Int: Proc] = [:]
            for raw in out.split(separator: "\n") {
                let line = raw.trimmingCharacters(in: .whitespaces)
                let parts = line.split(maxSplits: 3, whereSeparator: { $0 == " " || $0 == "\t" })
                guard parts.count == 4, let pid = Int(parts[0]), let ppid = Int(parts[1]) else { continue }
                procs[pid] = Proc(pid: pid, ppid: ppid, tty: String(parts[2]), cmd: String(parts[3]))
            }
            let agentKeys = ["claude", "codex", "gemini", "aider", "opencode", "cursor-agent", "goose", "cline"]
            var found: [String: Proc] = [:]   // tty -> agent proc
            for p in procs.values {
                guard p.tty.hasPrefix("ttys") else { continue }
                let c = p.cmd.lowercased()
                if c.contains("grove-status") || c.contains("claude-hook") || c.contains("osascript") || c.contains("ps -axo") { continue }
                // must be an agent CLI process (not a helper/script mentioning it)
                let base = (c.split(separator: " ").first.map(String.init) ?? "")
                let isAgent = agentKeys.contains(where: { c.contains($0) }) &&
                    (base.contains("claude") || base.contains("codex") || base.contains("gemini") || base.contains("aider") || base.contains("opencode") || base.contains("goose") || base.contains("cline") || c.contains("claude-code") || c.contains("/claude ") || c.contains("claude --"))
                if isAgent, found[p.tty] == nil { found[p.tty] = p }
            }
            var entries: [(String, String, String, String, Int, Int?)] = [] // tty, app, cwd, kind, pid, vscodePid
            for (tty, p) in found {
                var app = ""
                var vscodePid: Int? = nil
                var cur = p.ppid
                for _ in 0..<15 {
                    guard let par = procs[cur] else { break }
                    let lc = par.cmd.lowercased()
                    if lc.contains("visual studio code.app/contents/macos/code") && !lc.contains("helper") { app = "vscode"; vscodePid = par.pid; break }
                    if lc.contains("visual studio code") || lc.contains("code helper") { app = "vscode"; vscodePid = vscodePid ?? par.pid }
                    if vscodePid == nil && lc.contains("iterm") { app = "iterm"; break }
                    if vscodePid == nil && (lc.contains("terminal.app") || lc.contains("/terminal")) { app = "terminal"; break }
                    if par.ppid <= 1 || par.ppid == cur { break }
                    cur = par.ppid
                }
                if app.isEmpty { app = "vscode" }
                // for VS Code: prefer the outermost main binary pid (the app process)
                if app == "vscode" {
                    var c2 = p.ppid
                    for _ in 0..<15 {
                        guard let par = procs[c2] else { break }
                        let lc = par.cmd.lowercased()
                        if lc.contains("visual studio code.app/contents/macos/code") && !lc.contains("helper") { vscodePid = par.pid; break }
                        if par.ppid <= 1 || par.ppid == c2 { break }
                        c2 = par.ppid
                    }
                }
                let lso = self?.runCapture("/usr/sbin/lsof", ["-a", "-d", "cwd", "-p", String(p.pid), "-Fn"]) ?? ""
                var cwd = ""
                for l in lso.split(separator: "\n") where l.hasPrefix("n") { cwd = String(l.dropFirst()); break }
                let kind = p.cmd.lowercased().contains("claude") ? "claude" : "agent"
                entries.append((tty, app, cwd, kind, p.pid, vscodePid))
            }
            DispatchQueue.main.async { [weak self] in
                self?.applyAgentProcessScan(entries)
                self?.procScanBusy = false
            }
        }
    }

    private func applyAgentProcessScan(_ entries: [(tty: String, app: String, cwd: String, kind: String, pid: Int, vscodePid: Int?)]) {
        for e in entries {
            let f = dir.appendingPathComponent(e.tty + ".json")
            if let data = try? Data(contentsOf: f), var existing = try? JSONDecoder().decode(Worker.self, from: data) {
                // hooks already own this tty: just enrich with the VS Code process id for jumping
                if e.app == "vscode", let vp = e.vscodePid, existing.vscodePid == nil {
                    existing.vscodePid = vp
                    if let d2 = try? JSONEncoder().encode(existing) { try? d2.write(to: f) }
                }
                continue
            }
            let proj = e.cwd.isEmpty ? "agent" : (e.cwd as NSString).lastPathComponent
            let now = Date().timeIntervalSince1970 * 1000
            let w = Worker(id: e.tty, kind: e.kind, state: "idle", project: proj, title: "agent terminal",
                           cwd: e.cwd, tty: "/dev/" + e.tty, app: e.app, since: now, started: now, exited: nil, pid: e.pid,
                           vscodePid: e.vscodePid)
            if let data = try? JSONEncoder().encode(w) { try? data.write(to: f) }
        }
    }

    private func applyTerminalScan(_ lines: [(String, String, Bool)]) {
        let fm = FileManager.default
        let live = Set(lines.map { $0.0 })
        for (tty, windowName, busy) in lines {
            let f = dir.appendingPathComponent(tty + ".json")
            var existing: Worker? = nil
            if let data = try? Data(contentsOf: f), let w = try? JSONDecoder().decode(Worker.self, from: data) { existing = w }
            if var ex = existing {
                // hooks own tty files with a real pid; only refresh scan-created ones (pid 0)
                if ex.pid == 0 {
                    let newProj: String
                    var pj = "terminal"
                    let sgs = windowName.components(separatedBy: " — ").map { $0.trimmingCharacters(in: .whitespaces) }
                    if sgs.count >= 2, !sgs[1].isEmpty, sgs[1] != "-zsh" { pj = sgs[1] }
                    newProj = pj
                    // scanned windows have no reliable activity signal -> always idle (never fake "working")
                    if ex.state != "idle" || ex.project != newProj {
                        ex.state = "idle"
                        ex.project = newProj
                        ex.since = Date().timeIntervalSince1970 * 1000
                        if let d = try? JSONEncoder().encode(ex) { try? d.write(to: f) }
                    }
                }
                continue
            }
            // only agent windows (Claude Code, Claude Flash, Codex, Gemini, ...) are registered — never plain shells
            let lname = windowName.lowercased()
            let agentKeys = ["claude", "codex", "gemini", "aider", "opencode", "cursor", "copilot", "goose", "cline", "amp", "agent"]
            guard agentKeys.contains(where: { lname.contains($0) }) else { continue }
            var proj = "agent"
            let segs = windowName.components(separatedBy: " — ").map { $0.trimmingCharacters(in: .whitespaces) }
            if segs.count >= 2, !segs[1].isEmpty, segs[1] != "-zsh" { proj = segs[1] }
            let now = Date().timeIntervalSince1970 * 1000
            let kind = lname.contains("claude") ? "claude" : "agent"
            _ = busy
            let w = Worker(id: tty, kind: kind, state: "idle", project: proj,
                           title: "", cwd: "", tty: "/dev/" + tty, app: "terminal",
                           since: now, started: now, exited: nil, pid: 0)
            if let data = try? JSONEncoder().encode(w) { try? data.write(to: f) }
        }
        // remove scan-created files for terminals that closed
        if let files = try? fm.contentsOfDirectory(at: dir, includingPropertiesForKeys: nil) {
            for f in files where f.pathExtension == "json" {
                let id = f.deletingPathExtension().lastPathComponent
                guard id.hasPrefix("ttys") else { continue }
                if live.contains(id) { continue }
                if let data = try? Data(contentsOf: f), let w = try? JSONDecoder().decode(Worker.self, from: data) {
                    // only remove entries created by the scan (pid 0)
                    if w.pid == 0 { try? fm.removeItem(at: f) }
                }
            }
        }
    }

    func refresh() {
        let nowT = Date().timeIntervalSince1970
        if nowT - lastScan > 10.0 { lastScan = nowT; syncTerminalWindows(); syncAgentProcesses() }
        if nowT - lastUpdateCheck > 15 * 60 { lastUpdateCheck = nowT; checkForUpdates() }
        let fm = FileManager.default
        var out: [Worker] = []
        if let files = try? fm.contentsOfDirectory(at: dir, includingPropertiesForKeys: nil) {
            for f in files where f.pathExtension == "json" {
                guard let data = try? Data(contentsOf: f),
                      let w = try? JSONDecoder().decode(Worker.self, from: data) else { continue }
                // only agent terminals are tracked (Claude Code / Claude Flash / other agents) — ignore plain shells
                if w.kind == "shell" {
                    try? fm.removeItem(at: f)
                    continue
                }
                if let pid = w.pid, pid > 0, !processAlive(Int32(pid)) {
                    try? fm.removeItem(at: f)
                    continue
                }
                out.append(w)
            }
        }
        let order: [String: Int] = ["attention": 0, "working": 1, "done": 2, "idle": 3]
        out.sort {
            let a = order[$0.state] ?? 9, b = order[$1.state] ?? 9
            if a != b { return a < b }
            return ($0.since ?? 0) < ($1.since ?? 0)
        }

        workersSnapshot = out
        if !firstLoad {
            for w in out {
                let prev = prevStates[w.id]
                if w.state == "attention" && prev != "attention" {
                    notify(worker: w, kind: "Needs you", project: w.project ?? "terminal", detail: w.title ?? "", id: w.id, state: w.state)
                } else if w.state == "done" && prev == "working" {
                    let dur = (w.since ?? 0) - (w.started ?? 0)
                    if w.kind == "claude" || dur >= 5000 {
                        notify(worker: w, kind: w.kind == "claude" ? "Claude finished" : "Done", project: w.project ?? "terminal", detail: w.title ?? "", id: w.id, state: w.state)
                    }
                }
            }
        }
        prevStates = Dictionary(out.map { ($0.id, $0.state) }, uniquingKeysWith: { a, _ in a })
        firstLoad = false

        let att = out.filter { $0.state == "attention" }.count
        let work = out.filter { $0.state == "working" }.count
        DispatchQueue.main.async {
            if self.attentionCount != att { self.attentionCount = att }
            if self.workingCount != work { self.workingCount = work }
            if self.workers != out { self.workers = out }
        }
        if webReady, webActive {
            if let win = webView?.window, win.isVisible {
                webSeenVisible = true
            } else if webSeenVisible {
                setWebActive(false)
            }
        }
        pushJS(out)
    }

    private func notify(worker: Worker, kind: String, project: String, detail: String, id: String, state: String) {
        if useSystemNotifications {
            let content = UNMutableNotificationContent()
            content.title = "\(kind) — \(project)"
            content.body = detail
            content.sound = .default
            content.userInfo = ["workerId": id]
            let req = UNNotificationRequest(identifier: "grove-\(id)-\(Int(Date().timeIntervalSince1970 * 1000))",
                                            content: content, trigger: nil)
            UNUserNotificationCenter.current().add(req, withCompletionHandler: nil)
            return
        }
        let accent: NSColor = state == "attention"
            ? NSColor(calibratedRed: 1.0, green: 0.85, blue: 0.35, alpha: 1)
            : NSColor(calibratedRed: 0.56, green: 0.94, blue: 0.77, alpha: 1)
        let animal = resolveToastAnimal(for: worker, all: workersSnapshot)
        DispatchQueue.main.async { [weak self] in
            ToastManager.shared.show(kind: kind, project: project, detail: detail.isEmpty ? " " : detail, accent: accent, animal: animal) {
                self?.jump(id: id)
            }
        }
    }

    func nextTheme() {
        var cfg = loadConfig()
        let cur = cfg["theme"] as? String ?? "garden"
        let idx = THEME_ORDER.firstIndex(of: cur) ?? 0
        cfg["theme"] = THEME_ORDER[(idx + 1) % THEME_ORDER.count]
        saveConfig(cfg)
        refresh()
    }

    func setThemeName(_ name: String) {
        var cfg = loadConfig()
        cfg["theme"] = name
        saveConfig(cfg)
        refresh()
    }

    func setAssignValue(project: String, value: Any?) {
        var cfg = loadConfig()
        var a = cfg["assign"] as? [String: Any] ?? [:]
        var stored: Any? = nil
        if let arr = value as? [String] {
            let clean = arr.filter { !$0.isEmpty }
            if clean.count == 1 { stored = clean[0] } else if clean.count > 1 { stored = Array(clean.prefix(3)) }
        } else if let s = value as? String, !s.isEmpty {
            stored = s
        }
        if let st = stored {
            a[project] = st
        } else {
            a.removeValue(forKey: project)
        }
        if a.isEmpty {
            cfg.removeValue(forKey: "assign")
        } else {
            cfg["assign"] = a
        }
        saveConfig(cfg)
        refresh()
    }

    func setAssign(project: String, animal: String) {
        var cfg = loadConfig()
        var a = cfg["assign"] as? [String: String] ?? [:]
        if animal.isEmpty {
            a.removeValue(forKey: project)
        } else {
            a[project] = animal
        }
        if a.isEmpty {
            cfg.removeValue(forKey: "assign")
        } else {
            cfg["assign"] = a
        }
        saveConfig(cfg)
        refresh()
    }

    func setFavorites(_ animals: [String]) {
        var cfg = loadConfig()
        let clean = Array(animals.filter { !$0.isEmpty }.prefix(3))
        if clean.isEmpty {
            cfg.removeValue(forKey: "favorites")
        } else {
            cfg["favorites"] = clean
        }
        saveConfig(cfg)
        refresh()
    }

    func finishSetup() {
        var cfg = loadConfig()
        cfg["setupDone"] = true
        saveConfig(cfg)
        refresh()
    }

    func setCustomize(animal: String, customize: [String: Any]?) {
        var cfg = loadConfig()
        var cust = cfg["customize"] as? [String: Any] ?? [:]
        if let c = customize {
            cust[animal] = c
        } else {
            cust.removeValue(forKey: animal)
        }
        if cust.isEmpty {
            cfg.removeValue(forKey: "customize")
        } else {
            cfg["customize"] = cust
        }
        saveConfig(cfg)
        refresh()
    }

    func cycleAnimal(id: String) {
        guard let w = workers.first(where: { $0.id == id }) else { return }
        let project = w.project ?? w.id
        var cfg = loadConfig()
        var assign = cfg["assign"] as? [String: String] ?? [:]
        var names = ["critter", "mermaid", "cat", "dog", "puff"]
        for a in loadAnimals() {
            if let n = a["name"] as? String, !names.contains(n) { names.append(n) }
        }
        let current = assign[project] ?? (cfg["defaultAnimal"] as? String) ?? themeDefaultAnimal(cfg["theme"] as? String ?? "garden")
        let idx = names.firstIndex(of: current) ?? -1
        assign[project] = names[(idx + 1) % names.count]
        cfg["assign"] = assign
        saveConfig(cfg)
        refresh()
    }

    func attach(_ webView: WKWebView) {
        self.webView = webView
        webReady = false
        webAnimalsSent = false
        lastPushSig = nil
    }

    func setWebActive(_ on: Bool) {
        webActive = on
        if on { webSeenVisible = false }
        guard webReady, let wv = webView else { return }
        if on {
            wv.evaluateJavaScript("window.groveSetActive(true)", completionHandler: nil)
            lastPushSig = nil
            pushJS(workers)
        } else {
            wv.evaluateJavaScript("window.groveSetActive(false)", completionHandler: nil)
        }
    }

    func webDidLoad() {
        webReady = true
        lastPushSig = nil
        if webActive {
            webView?.evaluateJavaScript("window.groveSetActive(true)", completionHandler: nil)
            pushJS(workers)
        }
        if let testJump = ProcessInfo.processInfo.environment["GROVE_TEST_JUMP"], !testJump.isEmpty {
            DispatchQueue.main.asyncAfter(deadline: .now() + 0.8) { [weak self] in
                self?.webView?.evaluateJavaScript("window.groveJump(\(testJump.debugDescription))", completionHandler: nil)
            }
        }
        if let js = ProcessInfo.processInfo.environment["GROVE_TEST_JS"], !js.isEmpty {
            DispatchQueue.main.asyncAfter(deadline: .now() + 1.5) { [weak self] in
                self?.webView?.evaluateJavaScript(js, completionHandler: nil)
            }
        }
    }

    private func pushJS(_ list: [Worker]) {
        guard webReady, webActive, let wv = webView else { return }
        let cfgData = (try? Data(contentsOf: groveHome().appendingPathComponent("config.json"))) ?? Data()
        guard let wdata = try? JSONEncoder().encode(list) else { return }
        let u = updateState
        let uSig = "\(u["available"] ?? false)|\(u["version"] ?? "")|\(u["installing"] ?? false)|\(u["error"] ?? false)"
        var sig = wdata
        sig.append(cfgData)
        sig.append(Data(uSig.utf8))
        if sig == lastPushSig { return }
        lastPushSig = sig
        guard let workersArr = try? JSONSerialization.jsonObject(with: wdata) else { return }
        let cfg: [String: Any] = (try? JSONSerialization.jsonObject(with: cfgData)) as? [String: Any] ?? ["theme": "garden"]
        if animalsCache == nil { animalsCache = loadAnimals() }
        var payload: [String: Any] = [
            "workers": workersArr,
            "now": Date().timeIntervalSince1970 * 1000,
            "config": cfg,
            "update": updateState,
        ]
        if !webAnimalsSent, let animals = animalsCache {
            payload["animals"] = animals
            webAnimalsSent = true
        }
        guard let data = try? JSONSerialization.data(withJSONObject: payload),
              let json = String(data: data, encoding: .utf8) else { return }
        wv.evaluateJavaScript("window.groveRender(\(json))", completionHandler: nil)
    }

    // MARK: - Lightweight self-update (GitHub Releases)

    private func currentVersion() -> String {
        return (Bundle.main.infoDictionary?["CFBundleShortVersionString"] as? String) ?? "0.0.0"
    }

    private func verParts(_ v: String) -> [Int] {
        v.trimmingCharacters(in: CharacterSet(charactersIn: "vV")).split(separator: ".").map { Int($0) ?? 0 }
    }

    private func isNewer(_ remote: String, than current: String) -> Bool {
        let a = verParts(remote), b = verParts(current)
        let n = max(a.count, b.count)
        for i in 0..<n {
            let x = i < a.count ? a[i] : 0
            let y = i < b.count ? b[i] : 0
            if x != y { return x > y }
        }
        return false
    }

    func checkForUpdates() {
        let fm = FileManager.default
        let stampFile = groveHome().appendingPathComponent("last-update-check.txt")
        let force = ProcessInfo.processInfo.environment["GROVE_CHECK_UPDATE_NOW"] == "1"
        let now = Date().timeIntervalSince1970
        if updateCheckBusy { return }
        if !force, (updateState["available"] as? Bool) == true { return }
        if !force, let data = try? Data(contentsOf: stampFile), let txt = String(data: data, encoding: .utf8), let last = Double(txt.trimmingCharacters(in: .whitespacesAndNewlines)), now - last < 15 * 60 {
            return
        }
        guard let url = URL(string: "https://api.github.com/repos/ridha-nm/grove-terminal-manager/releases/latest") else { return }
        updateCheckBusy = true
        var req = URLRequest(url: url)
        req.setValue("Grove Updater", forHTTPHeaderField: "User-Agent")
        req.timeoutInterval = 12
        req.cachePolicy = .reloadIgnoringLocalCacheData
        URLSession.shared.dataTask(with: req) { [weak self] data, _, _ in
            guard let self = self else { return }
            defer { DispatchQueue.main.async { self.updateCheckBusy = false } }
            guard let data = data,
                  let obj = try? JSONSerialization.jsonObject(with: data) as? [String: Any],
                  let tag = obj["tag_name"] as? String else { return }
            try? fm.createDirectory(at: groveHome(), withIntermediateDirectories: true)
            try? String(now).write(to: stampFile, atomically: true, encoding: .utf8)
            guard self.isNewer(tag, than: self.currentVersion()) else { return }
            let assets = obj["assets"] as? [[String: Any]] ?? []
            var zipURL: String? = nil, shaURL: String? = nil
            for a in assets {
                let name = a["name"] as? String ?? ""
                if name == "Grove.zip" { zipURL = a["browser_download_url"] as? String }
                if name == "SHA256.txt" { shaURL = a["browser_download_url"] as? String }
            }
            guard let z = zipURL else { return }
            let ver = tag.trimmingCharacters(in: CharacterSet(charactersIn: "vV"))
            DispatchQueue.main.async {
                self.updateState = ["available": true, "version": ver, "url": z, "sha_url": shaURL ?? ""]
            }
        }.resume()
    }

    private func curl(_ url: String, _ dest: String) -> Bool {
        let p = Process()
        p.executableURL = URL(fileURLWithPath: "/usr/bin/curl")
        p.arguments = ["-fsSL", "-o", dest, url]
        p.standardOutput = Pipe(); p.standardError = Pipe()
        do { try p.run(); p.waitUntilExit(); return p.terminationStatus == 0 } catch { return false }
    }

    private func sha256Hex(_ path: String) -> String? {
        guard let data = try? Data(contentsOf: URL(fileURLWithPath: path)) else { return nil }
        return SHA256.hash(data: data).map { String(format: "%02x", $0) }.joined()
    }

    func installUpdate() {
        guard !installingUpdate, let urlStr = updateState["url"] as? String, !urlStr.isEmpty else { return }
        let shaStr = updateState["sha_url"] as? String ?? ""
        installingUpdate = true
        updateState["installing"] = true
        updateState["error"] = false
        let destApp = Bundle.main.bundlePath
        DispatchQueue.global(qos: .userInitiated).async { [weak self] in
            guard let self = self else { return }
            let fm = FileManager.default
            let tmp = fm.temporaryDirectory.appendingPathComponent("grove-update-" + UUID().uuidString)
            try? fm.createDirectory(at: tmp, withIntermediateDirectories: true)
            let zip = tmp.appendingPathComponent("Grove.zip")
            var failure: String? = nil
            if !self.curl(urlStr, zip.path) { failure = "download failed" }
            if failure == nil && !shaStr.isEmpty {
                let shaFile = tmp.appendingPathComponent("SHA256.txt")
                if self.curl(shaStr, shaFile.path), let expected = try? String(contentsOf: shaFile, encoding: .utf8).trimmingCharacters(in: .whitespacesAndNewlines).split(separator: " ").first.map(String.init) {
                    if let got = self.sha256Hex(zip.path), got.lowercased() != expected.lowercased() { failure = "checksum mismatch" }
                }
            }
            let extract = tmp.appendingPathComponent("x")
            if failure == nil {
                let up = Process(); up.executableURL = URL(fileURLWithPath: "/usr/bin/unzip"); up.arguments = ["-q", zip.path, "-d", extract.path]
                up.standardOutput = Pipe(); up.standardError = Pipe()
                do { try up.run(); up.waitUntilExit(); if up.terminationStatus != 0 { failure = "unzip failed" } } catch { failure = "unzip failed" }
            }
            var appSrc: String? = nil
            if failure == nil {
                let cand = extract.appendingPathComponent("Grove.app")
                if fm.fileExists(atPath: cand.path) { appSrc = cand.path }
                else if let items = try? fm.contentsOfDirectory(at: extract, includingPropertiesForKeys: nil), let a = items.first(where: { $0.pathExtension == "app" }) { appSrc = a.path }
                if appSrc == nil { failure = "Grove.app missing in zip" }
            }
            if let f = failure {
                DispatchQueue.main.async { self.updateState["installing"] = false; self.updateState["error"] = true; _ = f }
                self.installingUpdate = false
                return
            }
            // helper script: waits for Grove to quit, swaps the app, reopens
            let script = tmp.appendingPathComponent("update.sh")
            let body = """
            #!/bin/zsh
            # atomic swap: copy the new app next to the old one, verify it, then swap; never leave a hole
            sleep 0.4
            for i in {1..60}; do
              pgrep -f "Grove.app/Contents/MacOS/Grove" >/dev/null || break
              sleep 0.5
            done
            NEW="\(destApp).new"
            OLD="\(destApp).old"
            rm -rf "$NEW" "$OLD"
            cp -R "\(appSrc!)" "$NEW" || { rm -rf "$NEW"; open "\(destApp)"; exit 1; }
            xattr -dr com.apple.quarantine "$NEW" 2>/dev/null
            if [[ ! -x "$NEW/Contents/MacOS/Grove" || ! -f "$NEW/Contents/Info.plist" ]]; then
              rm -rf "$NEW"; open "\(destApp)"; exit 1
            fi
            mv "\(destApp)" "$OLD" 2>/dev/null
            mv "$NEW" "\(destApp)" || { mv "$OLD" "\(destApp)" 2>/dev/null; open "\(destApp)"; exit 1; }
            rm -rf "$OLD"
            open "\(destApp)"
            rm -rf "\(tmp.path)"
            """
            do {
                try body.write(to: script, atomically: true, encoding: .utf8)
                try fm.setAttributes([.posixPermissions: 0o755], ofItemAtPath: script.path)
                let hp = Process()
                hp.executableURL = URL(fileURLWithPath: "/bin/zsh")
                hp.arguments = [script.path]
                hp.standardInput = FileHandle.nullDevice
                hp.standardOutput = FileHandle.nullDevice
                hp.standardError = FileHandle.nullDevice
                var cleanEnv = ProcessInfo.processInfo.environment
                for k in cleanEnv.keys where k.hasPrefix("GROVE_") { cleanEnv.removeValue(forKey: k) }
                cleanEnv["GROVE_UPDATED_APP"] = destApp
                hp.environment = cleanEnv
                try hp.run()
            } catch {
                DispatchQueue.main.async { self.updateState["installing"] = false; self.updateState["error"] = true }
                self.installingUpdate = false
                return
            }
            DispatchQueue.main.async { NSApp.terminate(nil) }
        }
    }

    func jump(id: String) {
        guard let w = workers.first(where: { $0.id == id }) else { return }
        switch w.app ?? "" {
        case "terminal":
            jumpTerminal(tty: w.tty ?? "")
        case "iterm":
            jumpITerm(tty: w.tty ?? "")
        case "vscode":
            jumpVSCode(cwd: w.cwd ?? "", vscodePid: w.vscodePid)
        default:
            break
        }
    }

    private func runAppleScript(_ source: String) {
        var err: NSDictionary?
        if let script = NSAppleScript(source: source) {
            script.executeAndReturnError(&err)
        }
    }

    private func jumpTerminal(tty: String) {
        guard !tty.isEmpty else { return }
        let src = """
        tell application "Terminal"
            repeat with i from 1 to (count windows)
                try
                    set w to window i
                    repeat with j from 1 to (count tabs of w)
                        if (tty of tab j of w) is "\(tty)" then
                            set selected tab of w to tab j of w
                            set index of w to 1
                            activate
                            return
                        end if
                    end repeat
                end try
            end repeat
            activate
        end tell
        """
        runAppleScript(src)
    }

    private func jumpITerm(tty: String) {
        guard !tty.isEmpty else { return }
        let src = """
        tell application "iTerm"
            repeat with i from 1 to (count windows)
                try
                    set w to window i
                    repeat with j from 1 to (count tabs of w)
                        set t to tab j of w
                        repeat with s in (sessions of t)
                            if (tty of s) is "\(tty)" then
                                select t
                                select s
                                set index of w to 1
                                activate
                                return
                            end if
                        end repeat
                    end repeat
                end try
            end repeat
            activate
        end tell
        """
        runAppleScript(src)
    }

    private func vscodeStoredFolderPaths() -> Set<String> {
        let fm = FileManager.default
        let root = fm.homeDirectoryForCurrentUser.appendingPathComponent("Library/Application Support/Code/User/workspaceStorage")
        guard let dirs = try? fm.contentsOfDirectory(at: root, includingPropertiesForKeys: nil) else { return [] }
        var out = Set<String>()
        for d in dirs {
            let wj = d.appendingPathComponent("workspace.json")
            guard let data = try? Data(contentsOf: wj),
                  let obj = try? JSONSerialization.jsonObject(with: data) as? [String: Any],
                  let f = obj["folder"] as? String,
                  let url = URL(string: f), url.isFileURL else { continue }
            out.insert(url.standardizedFileURL.path)
        }
        return out
    }

    // Only returns a folder path that is the exact workspace root of a currently open VS Code window.
    // Passing anything else to `code --reuse-window` makes VS Code replace that window's workspace, killing its terminals.
    private func openWorkspaceFolder(cwd: String, code: String) -> String? {
        let status = runCapture(code, ["--status"])
        var openNames = Set<String>()
        for raw in status.split(separator: "\n") {
            let line = raw.trimmingCharacters(in: .whitespaces)
            guard line.hasPrefix("|"), let r = line.range(of: "Folder (") else { continue }
            let rest = line[r.upperBound...]
            guard let end = rest.range(of: "):") ?? rest.range(of: ")") else { continue }
            let name = String(rest[..<end.lowerBound])
            if !name.isEmpty { openNames.insert(name) }
        }
        guard !openNames.isEmpty else { return nil }
        let stored = vscodeStoredFolderPaths()
        var url = URL(fileURLWithPath: cwd).standardizedFileURL
        while url.path != "/" && !url.path.isEmpty {
            let name = url.lastPathComponent
            if openNames.contains(where: { $0.caseInsensitiveCompare(name) == .orderedSame }) {
                let path = url.path
                let sameName = stored.filter { ($0 as NSString).lastPathComponent.caseInsensitiveCompare(name) == .orderedSame }
                if sameName.count == 1, sameName.contains(path) { return path }
            }
            let parent = url.deletingLastPathComponent()
            if parent.path == url.path { break }
            url = parent
        }
        return nil
    }

    private func jumpVSCode(cwd: String, vscodePid: Int?) {
        let candidates = [
            "/Applications/Visual Studio Code.app/Contents/Resources/app/bin/code",
            "/opt/homebrew/bin/code",
            "/usr/local/bin/code",
        ]
        // 1) Focus the matching open VS Code window only when the terminal's cwd maps to a real open workspace folder.
        if !cwd.isEmpty, let code = candidates.first(where: { FileManager.default.isExecutableFile(atPath: $0) }),
           let folder = openWorkspaceFolder(cwd: cwd, code: code) {
            let p = Process()
            p.executableURL = URL(fileURLWithPath: code)
            p.arguments = ["--reuse-window", folder]
            do {
                try p.run()
                p.waitUntilExit()
                return
            } catch { }
        }
        // 2) fallback: make sure the owning VS Code instance is frontmost (never opens/switches a workspace)
        if let vp = vscodePid, vp > 1, let app = NSRunningApplication(processIdentifier: pid_t(vp)) {
            if app.isHidden { app.unhide() }
            app.activate()
        } else if let app = NSWorkspace.shared.runningApplications.first(where: { $0.bundleIdentifier == "com.microsoft.VSCode" }) {
            if app.isHidden { app.unhide() }
            app.activate()
        } else if !cwd.isEmpty && !FileManager.default.fileExists(atPath: "/Applications/Visual Studio Code.app") {
            NSWorkspace.shared.open(URL(fileURLWithPath: cwd))
        }
    }
}

// MARK: - Web bridge

final class MessageBridge: NSObject, WKScriptMessageHandler {
    weak var store: GroveStore?
    init(store: GroveStore) { self.store = store }

    func userContentController(_ userContentController: WKUserContentController, didReceive message: WKScriptMessage) {
        guard let body = message.body as? [String: Any], let type = body["type"] as? String else { return }
        switch type {
        case "jump":
            if let id = body["id"] as? String { store?.jump(id: id) }
        case "quit":
            NSApp.terminate(nil)
        case "refresh":
            store?.refresh()
        case "nextTheme":
            store?.nextTheme()
        case "cycleAnimal":
            if let id = body["id"] as? String { store?.cycleAnimal(id: id) }
        case "setCustomize":
            if let animal = body["animal"] as? String {
                store?.setCustomize(animal: animal, customize: body["customize"] as? [String: Any])
            }
        case "setTheme":
            if let name = body["name"] as? String { store?.setThemeName(name) }
        case "setAssign":
            if let project = body["project"] as? String {
                store?.setAssignValue(project: project, value: body["animal"])
            }
        case "finishSetup":
            store?.finishSetup()
        case "installUpdate":
            store?.installUpdate()
        case "setFavorites":
            if let arr = body["animals"] as? [String] { store?.setFavorites(arr) }
        default:
            break
        }
    }
}

struct SceneView: NSViewRepresentable {
    @ObservedObject var store: GroveStore

    func makeCoordinator() -> Coordinator { Coordinator(store: store) }

    func makeNSView(context: Context) -> WKWebView {
        let cfg = WKWebViewConfiguration()
        let ucc = WKUserContentController()
        ucc.add(MessageBridge(store: store), name: "grove")
        cfg.userContentController = ucc
        let wv = WKWebView(frame: .zero, configuration: cfg)
        wv.navigationDelegate = context.coordinator
        wv.setValue(false, forKey: "drawsBackground")
        wv.allowsMagnification = false
        if let url = Bundle.main.url(forResource: "scene", withExtension: "html") {
            wv.loadFileURL(url, allowingReadAccessTo: url.deletingLastPathComponent())
        }
        store.attach(wv)
        return wv
    }

    func updateNSView(_ nsView: WKWebView, context: Context) {}

    final class Coordinator: NSObject, WKNavigationDelegate {
        let store: GroveStore
        init(store: GroveStore) { self.store = store }
        func webView(_ webView: WKWebView, didFinish navigation: WKNavigation!) {
            store.webDidLoad()
        }
    }
}

// MARK: - UI

struct ContentView: View {
    @ObservedObject var store: GroveStore
    var body: some View {
        SceneView(store: store)
            .frame(width: 400, height: 560)
            .onAppear { store.setWebActive(true) }
            .onDisappear { store.setWebActive(false) }
    }
}

func loadMenuBarIcon() -> NSImage {
    if let url = Bundle.main.url(forResource: "menubar", withExtension: "png"), let img = NSImage(contentsOf: url) {
        img.isTemplate = true
        img.size = NSSize(width: 18, height: 18)
        return img
    }
    return NSImage(size: NSSize(width: 18, height: 18))
}

let GROVE_MENUBAR_ICON = loadMenuBarIcon()

@main
struct GroveApp: App {
    @NSApplicationDelegateAdaptor(AppDelegate.self) private var appDelegate

    var body: some Scene {
        Settings { EmptyView() }
    }
}

// AppKit NSStatusItem instead of SwiftUI MenuBarExtra: MenuBarExtra icons can disappear on macOS after a while.
final class AppDelegate: NSObject, NSApplicationDelegate, NSPopoverDelegate {
    private var store: GroveStore!
    private var statusItem: NSStatusItem?
    private var popover: NSPopover?
    private var cancellables = Set<AnyCancellable>()

    func applicationDidFinishLaunching(_ notification: Notification) {
        NSApp.setActivationPolicy(.accessory)
        let s = GroveStore()
        store = s

        let item = NSStatusBar.system.statusItem(withLength: NSStatusItem.variableLength)
        if let btn = item.button {
            btn.image = GROVE_MENUBAR_ICON
            btn.imagePosition = .imageLeft
            btn.imageScaling = .scaleProportionallyDown
            btn.target = self
            btn.action = #selector(togglePopover(_:))
        }
        let pop = NSPopover()
        pop.behavior = .transient
        pop.contentSize = NSSize(width: 400, height: 560)
        pop.delegate = self
        pop.contentViewController = NSHostingController(rootView: ContentView(store: s))
        statusItem = item
        popover = pop
        updateStatusTitle()
        s.$attentionCount.combineLatest(s.$workingCount)
            .receive(on: RunLoop.main)
            .sink { [weak self] _, _ in self?.updateStatusTitle() }
            .store(in: &cancellables)
    }

    private func updateStatusTitle() {
        guard let btn = statusItem?.button, let s = store else { return }
        if s.attentionCount > 0 {
            btn.title = "\(s.attentionCount)!"
        } else if s.workingCount > 0 {
            btn.title = "\(s.workingCount)"
        } else {
            btn.title = ""
        }
    }

    @objc private func togglePopover(_ sender: Any?) {
        guard let item = statusItem, let btn = item.button, let pop = popover else { return }
        if pop.isShown {
            pop.performClose(sender)
        } else {
            pop.show(relativeTo: btn.bounds, of: btn, preferredEdge: .minY)
            NSApp.activate(ignoringOtherApps: true)
            pop.contentViewController?.view.window?.makeKey()
        }
    }

    func popoverDidShow(_ notification: Notification) {
        store?.setWebActive(true)
        store?.checkForUpdates()
    }

    func popoverDidClose(_ notification: Notification) {
        store?.setWebActive(false)
    }
}
