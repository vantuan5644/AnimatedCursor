import Cocoa

@main
enum PawTapTests {
    static func main() {
        let screen = CGRect(x: 0, y: 0, width: 1440, height: 900)
        let mouse = CGPoint(x: 600, y: 400)
        for size: CGFloat in [44,56,72,88,116,144] {
            for x: CGFloat in [560,640] {
                let origin = CGPoint(x: x, y: 410)
                var tap = PawTap(now: 0, mouse: mouse, position: origin, screen: screen, size: size)
                func sample(_ now: Double, _ down: Bool, _ p: CGPoint) -> PawTap.Sample? {
                    tap.sample(now: now, down: down, mouse: p, screen: screen, size: size)
                }
                func checkContact(_ s: PawTap.Sample, _ p: CGPoint) {
                    let toeX = s.center.x + (s.mirrored ? -20 : 20) * size / 144
                    let toeY = s.center.y + (s.inverted ? 50 : -50) * size / 144
                    precondition(abs(toeX-p.x) < 0.001 && abs(toeY-p.y) < 0.001)
                    precondition((4...8).contains(s.frame))
                }
                // Down and up between two display frames.
                precondition(sample(0, false, mouse)?.frame == 0)
                checkContact(sample(0.08, false, mouse)!, mouse)
                precondition(sample(0.21, false, mouse)!.frame >= 9)
                precondition(sample(0.28, false, mouse) == nil)
                tap = PawTap(now: 1, mouse: mouse, position: origin, screen: screen, size: size)
                for i in 0...8 {
                    let s = sample(1 + (Double(i)+0.1)/60, true, mouse)!
                    precondition(s.frame == i && s.mirrored == (x > mouse.x))
                    if i >= 4 { checkContact(s, mouse) }
                }
                for point in [CGPoint(x:100,y:894), CGPoint(x:1300,y:20), mouse] {
                    let s = sample(12, true, point)!
                    precondition(s.frame == 8 && s.inverted == (point.y > 850))
                    checkContact(s, point)
                }
                for i in 0..<6 {
                    let s = sample(13 + Double(i)*0.11/6 + Double(i)*0.0001, false, mouse)!
                    precondition(s.frame == 9+i)
                }
                precondition(sample(13.12, false, mouse) == nil)
            }
        }
        let pets = ["tater","tiger_chibi","kitten_chibi","tiger_2d","kitten_2d","tiger","kitten"]
        for pet in pets {
            for i in 0..<PawTap.frameCount {
                let path = String(format: "assets/press/%@_%02d.png", pet, i)
                let rep = NSBitmapImageRep(data: try! Data(contentsOf: URL(fileURLWithPath:path)))!
                precondition(rep.hasAlpha && rep.pixelsWide == rep.pixelsHigh)
                if (4...8).contains(i) {
                    let scale = rep.pixelsWide/144
                    let alpha = rep.colorAt(x:92*scale, y:122*scale)!.alphaComponent
                    precondition(alpha > 0.5, "No contact at toe in \(path)")
                }
            }
        }
        print("Quick taps, holds, mirrored drags, top edge, release and all 105 assets passed.")
    }
}
