#!/usr/bin/env python3
"""Windows + Linux X11 companion. Keeps the actual OS mouse cursor intact."""
import os, platform, sys, time, ctypes
from pathlib import Path
from motion import Motion, COUNTS, DEFAULT_SIZE, DEFAULT_SPEED
if platform.system()=="Linux" and os.environ.get("XDG_SESSION_TYPE","").lower()=="wayland":
    sys.exit("TigerTrail requires a Linux X11 session. Wayland does not expose a standard global pointer position or unrestricted desktop overlays. Log in to an Xorg/X11 session for this preview.")
from PySide6.QtCore import Qt, QTimer, QRect
from PySide6.QtGui import QCursor, QPixmap, QPainter, QIcon, QAction
from PySide6.QtWidgets import QApplication,QWidget,QSystemTrayIcon,QMenu,QVBoxLayout,QPushButton,QLabel,QComboBox
ROOT=Path(__file__).resolve().parent.parent
class Overlay(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool |
            Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.WindowTransparentForInput |
            Qt.WindowType.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground,True)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents,True)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating,True)
        self.setAttribute(Qt.WidgetAttribute.WA_QuitOnClose,False)
        self.sprite=None
    def paintEvent(self,_):
        if self.sprite is None:return
        painter=QPainter(self);painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        painter.drawPixmap(self.rect(), self.sprite)
    def showEvent(self,event):
        super().showEvent(event)
        if platform.system()=="Windows":
            u=ctypes.windll.user32; hwnd=int(self.winId())
            # WS_EX_TRANSPARENT & LAYERED route input past the overlay, no app activation.
            get=u.GetWindowLongPtrW if hasattr(u,"GetWindowLongPtrW") else u.GetWindowLongW
            set_=u.SetWindowLongPtrW if hasattr(u,"SetWindowLongPtrW") else u.SetWindowLongW
            get.argtypes=[ctypes.c_void_p,ctypes.c_int];get.restype=ctypes.c_ssize_t
            set_.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_ssize_t];set_.restype=ctypes.c_ssize_t
            set_(hwnd,-20,get(hwnd,-20)|0x20|0x80000|0x08000000|0x80)
class ControlsWindow(QWidget):
    def closeEvent(self,event):
        event.accept();QApplication.instance().quit()
class Control:
    def __init__(self,app):
        self.app = app
        self.pet = "tater"
        self.size = DEFAULT_SIZE
        self.speed = DEFAULT_SPEED
        self.paused = False
        self.overlay = Overlay()
        self.overlay.resize(self.size, self.size)
        self.motion=Motion();p=QCursor.pos();self.motion.reset(p.x(),p.y())
        self.sprites={species+"/"+p.stem:QPixmap(str(p)) for species,folder in [("tiger",ROOT/"assets"),("kitten",ROOT/"assets"/"kitten"),("tiger_2d",ROOT/"assets"/"tiger_2d"),("kitten_2d",ROOT/"assets"/"kitten_2d"),("tiger_chibi",ROOT/"assets"/"tiger_chibi"),("kitten_chibi",ROOT/"assets"/"kitten_chibi"),("tater",ROOT/"assets"/"tater")] for p in folder.glob("*.png")}
        if len(self.sprites)!=7*sum(COUNTS.values())*8 or any(p.isNull() for p in self.sprites.values()):
            raise RuntimeError("Missing or unreadable tiger animation frames.")
        self.last=time.monotonic();self.last_screen=None;self.prev=None
        self.tray=None;self.controls=None
        if QSystemTrayIcon.isSystemTrayAvailable():
            self.tray=QSystemTrayIcon(QIcon(self.sprites[self.pet+"/idle_0_00"]),app)
            self.tray.setToolTip("TigerTrail • menu")
            self.menu=QMenu();self.pause_action=self.menu.addAction("Pause & Hide",self.pause)
            pets=self.menu.addMenu("Choose pet")
            for label,pet in [("Tater • Original","tater"),("Tiger • Chibi","tiger_chibi"),("Black kitten • Chibi","kitten_chibi"),("Tiger • Storybook","tiger_2d"),("Black kitten • Storybook","kitten_2d"),("Tiger • 3D","tiger"),("Black kitten • 3D","kitten")]:
                pets.addAction(label,lambda pet=pet:self.setpet(pet))
            sizes=self.menu.addMenu("Pet size")
            for label,n in [("Pocket",44),("Tiny",56),("Small",72),("Normal",88),("Large",116),("Extra large",144)]:
                sizes.addAction(label,lambda n=n:self.setsize(n))
            speeds=self.menu.addMenu("Chase speed")
            for label,n in [("Relaxed",300),("Playful",550),("Zoomies",850)]:
                speeds.addAction(label,lambda n=n:setattr(self,"speed",n))
            self.menu.addSeparator();self.menu.addAction("Quit TigerTrail",app.quit)
            self.tray.setContextMenu(self.menu); self.tray.show()
        else:
            self.controls=ControlsWindow();self.controls.setWindowTitle("TigerTrail Controls")
            layout=QVBoxLayout(self.controls);layout.addWidget(QLabel("🐯 TigerTrail"))
            picker=QComboBox();picker.addItems(["Tater • Original","Tiger • Chibi","Black kitten • Chibi","Tiger • Storybook","Black kitten • Storybook","Tiger • 3D","Black kitten • 3D"]);picker.currentIndexChanged.connect(lambda i:self.setpet(["tater","tiger_chibi","kitten_chibi","tiger_2d","kitten_2d","tiger","kitten"][i]));layout.addWidget(picker)
            self.pause_button=QPushButton("Pause & Hide");self.pause_button.clicked.connect(self.pause);layout.addWidget(self.pause_button)
            quit=QPushButton("Quit TigerTrail");quit.clicked.connect(app.quit);layout.addWidget(quit);self.controls.show()
        self.overlay.show();self.timer=QTimer();self.timer.setInterval(16);self.timer.timeout.connect(self.tick);self.timer.start();self.tick()
    def setpet(self,pet):
        self.pet=pet;self.prev=None
        if self.tray:self.tray.setIcon(QIcon(self.sprites[pet+"/idle_0_00"]))
        if not self.paused:self.tick()
    def setsize(self,n):self.size=n;self.overlay.resize(n,n)
    def pause(self):
        self.paused=not self.paused
        text="Resume TigerTrail" if self.paused else "Pause & Hide"
        if self.tray:self.pause_action.setText(text)
        if self.controls:self.pause_button.setText(text)
        if self.paused:self.overlay.hide()
        else:
            p=QCursor.pos();self.motion.reset(p.x(),p.y());self.last=time.monotonic();self.overlay.show();self.tick()
    def tick(self):
        if self.paused:return
        now=time.monotonic();dt=now-self.last;self.last=now
        p=QCursor.pos();screen=self.app.screenAt(p)
        if screen is not None:
            key=screen.name()
            if self.last_screen not in (None,key) or abs(self.motion.x-p.x())+abs(self.motion.y-p.y())>1800:
                self.motion.reset(p.x(),p.y())
            self.last_screen=key
        x,y=self.motion.step(p.x(),p.y(),dt,self.size,self.speed)
        if screen:
            r=screen.geometry();half=self.size*.30
            self.motion.x=x=min(r.right()-half,max(r.left()+half,x))
            self.motion.y=y=min(r.bottom()-half,max(r.top()+half,y))
        k=self.pet+"/"+self.motion.frame_key()
        if k!=self.prev:self.overlay.sprite=self.sprites[k];self.overlay.update();self.prev=k
        self.overlay.move(round(x-self.size/2),round(y-self.size/2))
if __name__=="__main__":
    app=QApplication(sys.argv);app.setQuitOnLastWindowClosed(False)
    control=Control(app);sys.exit(app.exec())
