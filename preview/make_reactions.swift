// From the repo root: xcrun swift preview/make_reactions.swift
import Cocoa
import ImageIO

let output = URL(fileURLWithPath: "preview/Reactions.gif")
let gif = CGImageDestinationCreateWithURL(output as CFURL, "com.compuserve.gif" as CFString, 36, nil)!
CGImageDestinationSetProperties(gif, [kCGImagePropertyGIFDictionary: [kCGImagePropertyGIFLoopCount:0]] as CFDictionary)
let names = ["Left click", "Right click", "Double click", "Scroll", "Rapid clicks"]
let strips = ["kitten_chibi_tilt","tiger_chibi_jump","tiger_swipe","kitten_2d_drum"].map {
    NSImage(contentsOfFile:"assets/reactions/\($0).png")!
}
let press = (0..<15).map { NSImage(contentsOfFile:String(format:"assets/press/tater_%02d.png",$0))! }
let ink = NSColor(srgbRed:0.27,green:0.19,blue:0.14,alpha:1)
let labels: [NSAttributedString.Key:Any] = [.font:NSFont.systemFont(ofSize:20,weight:.semibold), .foregroundColor:ink]
for frame in 0..<36 {
    autoreleasepool {
        let bitmap = NSBitmapImageRep(bitmapDataPlanes:nil, pixelsWide:1000,pixelsHigh:240,bitsPerSample:8,
                                       samplesPerPixel:4,hasAlpha:true,isPlanar:false,colorSpaceName:.deviceRGB,
                                       bytesPerRow:0,bitsPerPixel:0)!
        NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep:bitmap)
        NSGraphicsContext.current!.imageInterpolation = .high
        NSColor(srgbRed:0.973,green:0.953,blue:0.914,alpha:1).setFill()
        NSRect(x:0,y:0,width:1000,height:240).fill()
        for i in 0..<5 {
            let x = CGFloat(100+200*i)
            let label = names[i] as NSString
            label.draw(at:NSPoint(x:x-label.size(withAttributes:labels).width/2,y:19),withAttributes:labels)
            var rect = NSRect(x:x-90,y:44,width:180,height:180)
            let f = max(0,frame-3)
            if i == 0 {
                let idx = min(14, f < 9 ? f : max(8, f-10))
                press[idx].draw(in:rect)
                let pointer = NSBezierPath()
                pointer.move(to:CGPoint(x:x+25,y:71.5))
                for (dx,dy): (CGFloat,CGFloat) in [(0,-22),(6,-16),(10,-25),(14,-23),(10,-14),(18,-14)] {
                    pointer.line(to:CGPoint(x:x+25+dx,y:71.5+dy))
                }
                pointer.close()
                pointer.lineJoinStyle = .round
                pointer.lineWidth = 3
                NSColor.white.setStroke()
                pointer.stroke()
                NSColor(white:0.12,alpha:1).setFill()
                pointer.fill()
            } else {
                let strip = strips[i-1]
                let side = strip.size.height
                let cell = [0,min(9,f/3),min(9,f/2),min(19,f)/2,min(19,f)][i]
                if i == 2 {
                    let t = max(0,min(1,(CGFloat(f)-2.8)/11.8))
                    rect.origin.y += 4*t*(1-t)*37
                }
                strip.draw(in:rect,from:NSRect(x:CGFloat(cell)*side,y:0,width:side,height:side),operation:.sourceOver,fraction:1)
            }
        }
        NSGraphicsContext.current = nil
        let options = [kCGImagePropertyGIFDictionary:[kCGImagePropertyGIFDelayTime:0.055]]
        CGImageDestinationAddImage(gif,bitmap.cgImage!,options as CFDictionary)
    }
}
precondition(CGImageDestinationFinalize(gif))
