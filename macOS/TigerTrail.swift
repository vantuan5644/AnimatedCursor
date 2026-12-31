import Cocoa
import QuartzCore

// All mouse interaction is read-only. The real OS pointer remains unchanged.
enum Pose: String, CaseIterable {
    case idle, run, pounce, sleep
    var count: Int { switch self { case .idle: return 12; case .run: return 8; case .pounce: return 8; case .sleep: return 6 } }
    var fps: Double { switch self { case .idle: return 6; case .run: return 14; case .pounce: return 20; case .sleep: return 3 } }
}
func length(_ p: CGPoint) -> CGFloat { hypot(p.x, p.y) }
func difference(_ a: CGPoint, _ b: CGPoint) -> CGPoint { CGPoint(x: a.x-b.x,y: a.y-b.y) }
func direction(_ vector: CGPoint) -> Int {
    let n = Int((atan2(vector.x, -vector.y) * 4 / .pi).rounded())
    return (n % 8 + 8) % 8
}
final class SpriteView: NSView {
    var sprite: NSImage? { didSet { needsDisplay = true } }
    override var isOpaque: Bool { false }
    override func draw(_ dirtyRect: NSRect) {
        super.draw(dirtyRect)
        sprite?.draw(in: bounds, from: .zero, operation: .sourceOver, fraction: 1)
    }
}
final class TigerController: NSObject, NSApplicationDelegate {
    private let window = NSPanel(contentRect: .zero, styleMask: [.borderless,.nonactivatingPanel], backing: .buffered, defer: false)
    private let spriteView = SpriteView(frame: .zero)
    private var status: NSStatusItem!
    private var timer: Timer?
    private var paused = false
    private let pets = ["tater","tiger_chibi","kitten_chibi","tiger_2d","kitten_2d","tiger","kitten"]
    private var pet = "tater"
    private var petItems: [NSMenuItem] = []
    private var size: CGFloat = 88
    private var chaseSpeed: CGFloat = 550
    private var position = NSEvent.mouseLocation
    private var velocity = CGPoint.zero
    private var lastMouse = NSEvent.mouseLocation
    private var lastTime = CACurrentMediaTime()
    private var lastMovement = CACurrentMediaTime()
    private var state: Pose = .idle
    private var stateStart = CACurrentMediaTime()
    private var facing = 0
    private var lastFrameKey = ""
    private var sprites = [String:NSImage]()
    private var screenID: NSNumber?
    private var previousRunning = false
    private var menu: NSMenu!
    private var pauseItem: NSMenuItem!
    private var sizeItems: [NSMenuItem] = []
    private var speedItems: [NSMenuItem] = []

    func applicationDidFinishLaunching(_ notification: Notification) {
        guard let resource = Bundle.main.resourceURL?.appendingPathComponent("Sprites") else {
            showError("Could not locate sprite resources."); return
        }
        for species in pets {
            let folder = species == "tiger" ? resource : resource.appendingPathComponent(species)
            for pose in Pose.allCases {
                for dir in 0..<8 {
                    for frame in 0..<pose.count {
                        let key = String(format:"%@_%d_%02d",pose.rawValue,dir,frame)
                        if let img = NSImage(contentsOf:folder.appendingPathComponent(key+".png")) {
                            sprites[species+"/"+key] = img
                        }
                    }
                }
            }
        }
        guard sprites.count == pets.count * 8 * Pose.allCases.reduce(0,{$0+$1.count}) else {
            showError("Some pet animation frames are missing. Rebuild the app from the complete folder."); return
        }
        let defaults = UserDefaults.standard
        if let p = defaults.string(forKey:"PetSpecies"), pets.contains(p) { pet=p }
        if defaults.double(forKey:"TigerSize") > 0 { size = CGFloat(defaults.double(forKey:"TigerSize")) }
        if defaults.double(forKey:"TigerSpeed") > 0 { chaseSpeed = CGFloat(defaults.double(forKey:"TigerSpeed")) }
        size = min(144,max(44,size)); chaseSpeed = min(900,max(260,chaseSpeed))
        window.contentView = spriteView
        window.isOpaque = false
        window.backgroundColor = .clear
        window.hasShadow = false
        window.ignoresMouseEvents = true
        window.isMovable = false
        window.hidesOnDeactivate = false
        window.level = .statusBar
        window.collectionBehavior = [.canJoinAllSpaces,.fullScreenAuxiliary,.stationary,.ignoresCycle]
        window.setFrame(NSRect(x:0,y:0,width:size,height:size),display:false)
        spriteView.frame = NSRect(x:0,y:0,width:size,height:size)
        position = safePosition(near: NSEvent.mouseLocation)
        window.setFrameOrigin(CGPoint(x:position.x-size/2,y:position.y-size/2))
        makeMenu()
        window.orderFrontRegardless()
        timer = Timer(timeInterval: 1/60, repeats: true) { [weak self] _ in self?.tick() }
        if let timer { RunLoop.main.add(timer, forMode: .common) }
        tick()
    }
    private func showError(_ message: String) {
        let a=NSAlert(); a.messageText="TigerTrail"; a.informativeText=message
        a.runModal(); NSApplication.shared.terminate(nil)
    }
    private func makeMenu() {
        status = NSStatusBar.system.statusItem(withLength:NSStatusItem.variableLength)
        if let b=status.button {
            b.title=(pet.hasPrefix("kitten") ? "🐈‍⬛":"🐯"); b.toolTip="TigerTrail • click to configure or quit"
        }
        menu=NSMenu()
        let header = NSMenuItem(title:"TigerTrail",action:nil,keyEquivalent:""); header.isEnabled=false;menu.addItem(header)
        pauseItem=NSMenuItem(title:"Pause & Hide",action:#selector(togglePause),keyEquivalent:"");pauseItem.target=self;menu.addItem(pauseItem)
        menu.addItem(.separator())
        let petMenu = NSMenu(title:"Choose pet")
        for (label,tag) in [("Tater • Original",0),("Tiger • Chibi",1),("Black kitten • Chibi",2),("Tiger • Storybook",3),("Black kitten • Storybook",4),("Tiger • 3D",5),("Black kitten • 3D",6)] {
            let item=NSMenuItem(title:label,action:#selector(setPet(_:)),keyEquivalent:"");item.tag=tag;item.target=self
            item.state=(pets[tag] == pet) ? .on:.off
            petItems.append(item);petMenu.addItem(item)
        }
        let petRoot=NSMenuItem(title:"Choose pet",action:nil,keyEquivalent:"");petRoot.submenu=petMenu;menu.addItem(petRoot)
        let sizeMenu = NSMenu(title:"Pet size")
        for (label,value) in [("Pocket",44),("Tiny",56),("Small",72),("Normal",88),("Large",116),("Extra large",144)] {
            let item=NSMenuItem(title:label,action:#selector(setSize(_:)),keyEquivalent:"");item.tag=value;item.target=self
            item.state=Int(size)==value ? .on:.off; sizeItems.append(item);sizeMenu.addItem(item)
        }
        let sizeRoot=NSMenuItem(title:"Pet size",action:nil,keyEquivalent:"");sizeRoot.submenu=sizeMenu;menu.addItem(sizeRoot)
        let speedMenu=NSMenu(title:"Chase speed")
        for (label,value) in [("Relaxed",300),("Playful",550),("Zoomies",850)] {
            let item=NSMenuItem(title:label,action:#selector(setSpeed(_:)),keyEquivalent:"");item.tag=value;item.target=self
            item.state=Int(chaseSpeed)==value ? .on:.off;speedItems.append(item);speedMenu.addItem(item)
        }
        let speedRoot=NSMenuItem(title:"Chase speed",action:nil,keyEquivalent:"");speedRoot.submenu=speedMenu;menu.addItem(speedRoot)
        menu.addItem(.separator())
        let quit=NSMenuItem(title:"Quit TigerTrail",action:#selector(quit),keyEquivalent:"q");quit.target=self;menu.addItem(quit)
        status.menu=menu
    }
    @objc private func setPet(_ item:NSMenuItem) {
        guard pets.indices.contains(item.tag) else {return}
        pet=pets[item.tag];UserDefaults.standard.set(pet,forKey:"PetSpecies")
        for i in petItems {i.state=i.tag==item.tag ? .on:.off}
        status.button?.title=(pet.hasPrefix("kitten") ? "🐈‍⬛":"🐯")
        lastFrameKey=""
        if !paused {tick()}
    }
    @objc private func setSize(_ item:NSMenuItem) {
        size=CGFloat(item.tag);UserDefaults.standard.set(Double(size),forKey:"TigerSize")
        for i in sizeItems {i.state=i.tag==item.tag ? .on:.off}
        spriteView.frame=NSRect(x:0,y:0,width:size,height:size)
        window.setFrame(NSRect(x:position.x-size/2,y:position.y-size/2,width:size,height:size),display:true)
    }
    @objc private func setSpeed(_ item:NSMenuItem) {
        chaseSpeed=CGFloat(item.tag);UserDefaults.standard.set(Double(chaseSpeed),forKey:"TigerSpeed")
        for i in speedItems {i.state=i.tag==item.tag ? .on:.off}
    }
    @objc private func togglePause() {
        paused.toggle();pauseItem.title=paused ? "Resume TigerTrail":"Pause & Hide"
        if paused {window.orderOut(nil)} else {
            let now=CACurrentMediaTime();position=safePosition(near:NSEvent.mouseLocation);velocity = .zero
            lastTime=now;lastMovement=now;lastMouse=NSEvent.mouseLocation;state = .idle; stateStart=now
            tick();window.orderFrontRegardless()
        }
    }
    @objc private func quit() { NSApplication.shared.terminate(nil) }
    func applicationWillTerminate(_ notification:Notification) {
        timer?.invalidate();window.orderOut(nil)
        if let status {NSStatusBar.system.removeStatusItem(status)}
    }
    private func safePosition(near p:CGPoint)->CGPoint {
        var q = CGPoint(x:p.x+55,y:p.y-45)
        if let screen=NSScreen.screens.first(where:{$0.frame.contains(p)}) {
            let f=screen.frame; let half=size * 0.34
            q.x=min(f.maxX-half,max(f.minX+half,q.x));q.y=min(f.maxY-half,max(f.minY+half,q.y))
        }
        return q
    }
    private func change(_ pose:Pose,_ time:Double) {
        if pose != state { state=pose;stateStart=time;lastFrameKey="" }
    }
    private func tick() {
        if paused { return }
        let now=CACurrentMediaTime(), dt=min(0.05,max(0.001,now-lastTime));lastTime=now
        let mouse=NSEvent.mouseLocation
        let moved=length(difference(mouse,lastMouse))
        if moved>1.3 { lastMovement=now }
        lastMouse=mouse
        let screen=NSScreen.screens.first(where:{$0.frame.contains(mouse)})
        let id=screen?.deviceDescription[NSDeviceDescriptionKey(rawValue:"NSScreenNumber")] as? NSNumber
        if (id != screenID && screenID != nil) || length(difference(mouse,position))>1300 || !NSScreen.screens.contains(where:{$0.frame.insetBy(dx:-60,dy:-60).contains(position)}) {
            position=safePosition(near:mouse);velocity = .zero
        }
        screenID=id
        let delta=difference(mouse,position),dist=length(delta), gap=max(26,size*0.34)
        if dist>gap+4 { facing=direction(delta) }
        let needsRun=dist>gap+6
        let desiredSpeed=needsRun ? min(chaseSpeed,max(85,(dist-gap)*7)) : CGFloat(0)
        let target=dist>0.001 ? CGPoint(x:delta.x/dist*desiredSpeed,y:delta.y/dist*desiredSpeed):.zero
        let ease=CGFloat(1-exp(-12*dt))
        velocity.x += (target.x-velocity.x)*ease;velocity.y += (target.y-velocity.y)*ease
        position.x += velocity.x*CGFloat(dt);position.y += velocity.y*CGFloat(dt)
        if let screen {
            let f=screen.frame; let half=size * 0.30
            position.x=min(f.maxX-half,max(f.minX+half,position.x));position.y=min(f.maxY-half,max(f.minY+half,position.y))
        }
        let running=needsRun || length(velocity)>45
        if running { change(.run,now) }
        else if previousRunning && now-lastMovement<1.3 { change(.pounce,now) }
        else if state == .pounce && now-stateStart<0.4 { /* finish hop */ }
        else if now-lastMovement>8 { change(.sleep,now) }
        else { change(.idle,now) }
        previousRunning=running
        let frame=Int(max(0,now-stateStart)*state.fps)%state.count
        let key=String(format:"%@_%d_%02d",state.rawValue,facing,frame)
        if key != lastFrameKey {spriteView.sprite=sprites[pet+"/"+key];lastFrameKey=key}
        window.setFrameOrigin(CGPoint(x:position.x-size/2,y:position.y-size/2))
    }
}
let app=NSApplication.shared
app.setActivationPolicy(.accessory)
let controller=TigerController()
app.delegate=controller
app.run()
