import unittest, math
from motion import Motion,COUNTS
class Tests(unittest.TestCase):
    def test_stop_then_sleep(self):
        m=Motion();m.reset(240,220)
        for _ in range(600):m.step(240,220,1/60)
        self.assertLess(math.hypot(m.x-240,m.y-220),40)
        self.assertEqual(m.state,"sleep")
    def test_chase_and_wake(self):
        m=Motion();m.reset(240,220)
        for _ in range(550):m.step(240,220,1/60)
        self.assertEqual(m.state,"sleep")
        m.step(600,220,1/60)
        self.assertEqual(m.state,"run")
        self.assertEqual(m.facing,2)
        self.assertGreater(m.vx,0)
    def test_direction_and_frame(self):
        for i,(x,y) in enumerate([(0,300),(300,300),(300,0),(300,-300),(0,-300),(-300,-300),(-300,0),(-300,300)]):
            m=Motion();m.step(x,y,1/60)
            self.assertEqual(m.facing,i)
            self.assertEqual(m.frame_key(),f"run_{i}_00")
    def test_tiny_dt_and_resume(self):
        m=Motion();m.reset(300,200);m.step(300,200,0)
        self.assertTrue(math.isfinite(m.x))
        m.reset(10,10);self.assertEqual((m.x,m.y,m.vx,m.vy),(65,55,0,0))
    def test_pounce_recovery(self):
        m=Motion();m.reset(0,0)
        states=set()
        for _ in range(120):
            m.step(100,20,1/60);states.add(m.state)
        self.assertIn("run",states);self.assertIn("pounce",states);self.assertIn("idle",states)
if __name__=="__main__":unittest.main()
