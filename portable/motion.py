"""Coordinate-independent chase simulation. Screen coordinates y increase downward."""
import math
from dataclasses import dataclass
DEFAULT_SIZE = 72
DEFAULT_SPEED = 550
COUNTS={"idle":12,"run":8,"pounce":8,"sleep":6}
FPS={"idle":6,"run":14,"pounce":20,"sleep":3}
@dataclass
class Motion:
    x: float=0
    y: float=0
    vx:float=0
    vy:float=0
    last_x:float=0
    last_y:float=0
    time:float=0
    last_move:float=0
    state_start:float=0
    state:str="idle"
    facing:int=0
    running:bool=False
    def reset(self,x,y):
        self.x=x+55;self.y=y+45;self.vx=self.vy=0;self.last_x=x;self.last_y=y
        self.state="idle"; self.state_start=self.last_move=self.time;self.running=False
    def step(self,mx,my,dt,size=DEFAULT_SIZE,speed=DEFAULT_SPEED):
        dt=max(.001,min(.05,dt));self.time+=dt
        if math.hypot(mx-self.last_x,my-self.last_y)>1.3:self.last_move=self.time
        self.last_x,self.last_y=mx,my
        dx=mx-self.x;dy=my-self.y;d=math.hypot(dx,dy)
        gap=max(26,size*.34)
        if d>gap+4:self.facing=round(math.atan2(dx,dy)*4/math.pi)%8
        needs=d>gap+6
        target=min(speed,max(85,(d-gap)*7)) if needs else 0
        tx=dx/d*target if d else 0;ty=dy/d*target if d else 0
        ease=1-math.exp(-12*dt)
        self.vx+=(tx-self.vx)*ease;self.vy+=(ty-self.vy)*ease
        self.x+=self.vx*dt; self.y+=self.vy*dt
        running=needs or math.hypot(self.vx,self.vy)>45
        if running: new="run"
        elif self.running and self.time-self.last_move<1.3:new="pounce"
        elif self.state=="pounce" and self.time-self.state_start<.4:new="pounce"
        elif self.time-self.last_move>8:new="sleep"
        else:new="idle"
        if self.state!=new:self.state=new;self.state_start=self.time
        self.running=running
        return self.x,self.y
    def frame_key(self):
        i=int(max(0,self.time-self.state_start)*FPS[self.state])%COUNTS[self.state]
        return f"{self.state}_{self.facing}_{i:02}"
