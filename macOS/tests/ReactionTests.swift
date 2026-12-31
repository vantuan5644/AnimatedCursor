import Cocoa

@main
enum ReactionTests {
    static func main() {
        var state = Reactions()
        func tick(_ now: Double, left: Bool = false, down: Bool = false, right: Bool = false,
                  scroll: Bool = false, x: CGFloat = 60) -> Reactions.Sample? {
            state.update(now: now, mouse: CGPoint(x: x,y: 100), left: left, down: down,
                         right: right, scroll: scroll, interval: 0.5)
        }
        precondition(tick(0, right:true)?.pose == .tilt)
        precondition(tick(0.31)?.frame == 5)
        precondition(tick(0.65) == nil)
        precondition(tick(1, left:true, down:true) == nil)
        precondition(tick(1.05) == nil)
        precondition(tick(1.17, left:true, down:true) == nil)
        precondition(tick(1.23)?.pose == .jump)
        precondition(tick(1.39)!.height > 0.2)
        precondition(tick(1.60) == nil)
        // Double-click and drag, or a long press, must keep the regular paw.
        precondition(tick(2, left:true) == nil)
        precondition(tick(2.15, left:true, down:true) == nil)
        precondition(tick(2.19, down:true, x:80) == nil)
        precondition(tick(2.21, x:80) == nil)
        precondition(tick(3, left:true) == nil)
        precondition(tick(3.15, left:true, down:true) == nil)
        precondition(tick(3.42, down:true) == nil)
        precondition(tick(3.44) == nil)
        precondition(tick(4, left:true) == nil)
        precondition(tick(4.1, left:true)?.pose == .jump)
        precondition(tick(4.2, left:true)?.pose == .drum)
        precondition(tick(4.33, left:true)!.frame > 0)
        precondition(tick(4.40)!.frame >= 10)
        precondition(tick(4.66) == nil)
        precondition(tick(5, scroll:true)?.pose == .swipe)
        precondition(tick(5.20, scroll:true)!.frame >= 7)
        precondition(tick(5.27, scroll:true)?.frame == 0)
        precondition(tick(5.30, left:true, down:true) == nil)
        precondition(tick(5.31, down:true, scroll:true) == nil)
        precondition(tick(6, left:true) == nil)
        precondition(tick(6.15, left:true, x:170) == nil)
        for pet in ["tater","tiger","kitten","tiger_chibi","kitten_chibi","tiger_2d","kitten_2d"] {
            for pose in Reaction.allCases {
                let path = "assets/reactions/\(pet)_\(pose.rawValue).png"
                let strip = NSBitmapImageRep(data: try! Data(contentsOf: URL(fileURLWithPath:path)))!
                let side = strip.pixelsHigh
                precondition(strip.hasAlpha && strip.pixelsWide == side * pose.count)
                for frame in 0..<pose.count {
                    precondition(strip.colorAt(x: frame*side + side/2, y: side/2)!.alphaComponent > 0.5)
                }
            }
        }
        print("All four interactions, gesture transitions and 350 reaction frames passed.")
    }
}
