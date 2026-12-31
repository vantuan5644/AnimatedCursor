import Foundation

/// Playback for the hand-keyed frames in render_press.py. Coordinates are in
/// AppKit points, with the origin at the bottom left of the screen.
struct PawTap {
    static let frameCount = 15
    private let start: Double
    private let origin: CGPoint
    private var point: CGPoint
    private var release: Double?
    private var inverted: Bool
    private let mirrored: Bool

    init(now: Double, mouse: CGPoint, position: CGPoint, screen: CGRect, size: CGFloat) {
        start = now
        point = mouse
        origin = position
        inverted = screen.maxY - mouse.y < size * 0.55
        // Reach with the closer paw, keeping the body inside the display.
        mirrored = mouse.x < screen.minX + size * 0.4 ||
            (mouse.x < screen.maxX - size * 0.4 && mouse.x < position.x)
    }

    struct Sample {
        let center: CGPoint
        let frame: Int
        let mirrored: Bool
        let inverted: Bool
    }

    mutating func sample(now: Double, down: Bool, mouse: CGPoint, screen: CGRect,
                         size: CGFloat) -> Sample? {
        if down {
            point = mouse
            // Peek from below near the menu bar. Hysteresis prevents flicker.
            let headroom = screen.maxY - point.y
            if headroom < size * 0.5 { inverted = true }
            if headroom > size * 0.75 { inverted = false }
        } else if release == nil {
            // Always finish the landing, even on a very quick click.
            release = max(start + 0.16, now)
        }
        let age = max(0, now - start)
        let lifting = release.map { now >= $0 } ?? false
        let lift = max(0, (now - (release ?? now)) / 0.11)
        guard lift < 1 else { return nil }
        let frame = lifting ? 9 + Int(lift * 6) : min(8, Int(age * 60))
        let reach = min(1, age * 60 / 4)
        let ease = 1 - pow(1 - reach, 3)
        // All seven designs plant their toe at (92,122) in a 144px cell.
        let dx: CGFloat = mirrored ? 20 : -20
        let dy: CGFloat = inverted ? -50 : 50
        let contact = CGPoint(x: point.x + dx * size / 144, y: point.y + dy * size / 144)
        var center = CGPoint(x: origin.x + (contact.x - origin.x) * ease,
                             y: origin.y + (contact.y - origin.y) * ease)
        if lifting {
            // Settle back at the normal following distance, without triggering
            // the automatic end-of-run pounce a second time.
            let radius = max(14, size * 0.24)
            let settle = lift * lift * (3 - 2 * lift)
            center.x += (mouse.x + dx * radius / hypot(dx,dy) - center.x) * settle
            center.y += (mouse.y + dy * radius / hypot(dx,dy) - center.y) * settle
        }
        return Sample(center: center, frame: frame, mirrored: mirrored, inverted: inverted)
    }
}
