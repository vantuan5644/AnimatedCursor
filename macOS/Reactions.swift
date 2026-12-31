import Foundation

enum Reaction: String, CaseIterable {
    case tilt, jump, swipe, drum
    var count: Int { self == .drum ? 20 : 10 }
    var duration: Double {
        switch self {
        case .tilt: return 0.62
        case .jump: return 0.36
        case .swipe: return 0.26
        case .drum: return 0.32
        }
    }

    // Height above the normal chase position, in fractions of the pet size.
    func height(_ t: Double) -> CGFloat {
        guard self == .jump else { return 0 }
        let flight = min(1, max(0, (t - 0.14) / 0.59))
        return 0.24 * 4 * flight * (1 - flight)
    }
}

struct Reactions {
    struct Sample {
        let pose: Reaction
        let frame: Int
        let height: CGFloat
    }

    private var active: Reaction?
    private var began = 0.0
    private var lastClick = -Double.infinity
    private var clickPoint = CGPoint.zero
    private var streak = 0
    private var pendingJump = false
    private var lastScroll = -Double.infinity
    private var lastDrum = -Double.infinity

    private mutating func play(_ pose: Reaction, at time: Double) {
        active = pose
        began = time
    }

    /// Leave the first click responsive. Commit to a jump only on release,
    /// so a second press that turns into a drag still plants the paw.
    mutating func update(now: Double, mouse: CGPoint, left: Bool, down: Bool,
                         right: Bool, scroll: Bool, interval: Double) -> Sample? {
        let movement = hypot(mouse.x-clickPoint.x, mouse.y-clickPoint.y)
        if left {
            let elapsed = now-lastClick
            let limit = streak >= 2 ? min(0.32,interval) : interval
            streak = elapsed <= limit && movement <= 6 ? streak + 1 : 1
            clickPoint = mouse
            lastClick = now
            pendingJump = streak == 2
            if streak >= 3 {
                if active != .drum { play(.drum, at: now) }
                lastDrum = now
            } else {
                active = nil
            }
        } else if down && (movement > 6 || now-lastClick > 0.20) {
            pendingJump = false
            streak = 0
            active = nil
        } else if right && !down {
            streak = 0
            pendingJump = false
            play(.tilt, at: now)
        } else if scroll && !down && (active == nil || active == .swipe) {
            streak = 0
            pendingJump = false
            lastScroll = now
            if active != .swipe { play(.swipe, at: now) }
        }
        if pendingJump && !down {
            pendingJump = false
            if left || movement <= 6 { play(.jump, at: now) }
        }
        guard let pose = active else { return nil }
        let elapsed = now - began
        if elapsed >= pose.duration {
            // Finish the current stroke on a trackpad instead of restarting
            // the windup for every small wheel delta.
            let last = pose == .swipe ? lastScroll : lastDrum
            guard (pose == .swipe || pose == .drum) && now-last < 0.13 else {
                active = nil
                return nil
            }
            began = now
        }
        let phase = max(0, (now-began)/pose.duration)
        return Sample(pose: pose, frame: min(pose.count-1, Int(phase*Double(pose.count))),
                      height: pose.height(phase))
    }
}
