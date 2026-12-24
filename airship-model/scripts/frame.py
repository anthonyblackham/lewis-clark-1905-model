"""The Aeronautic Concourse's frame. Feet. Origin = the airship shed's SW corner on the June 1905 Sanborn (sheet 2). x = u along the
shed's south wall toward the EAST (bearing 83.1), z = v toward the SOUTH, y = elevation on the Sanborn's datum (lake 18, field 20, drive 35)."""
import math
O=(7635045.5,690262.2);_b=math.radians(83.1)
EU=(math.sin(_b),math.cos(_b));EV=(math.sin(_b+math.pi/2),math.cos(_b+math.pi/2))
def to_world(u,v): return (O[0]+u*EU[0]+v*EV[0],O[1]+u*EU[1]+v*EV[1])
def to_plan(x,y): d=(x-O[0],y-O[1]);return (d[0]*EU[0]+d[1]*EU[1],d[0]*EV[0]+d[1]*EV[1])
