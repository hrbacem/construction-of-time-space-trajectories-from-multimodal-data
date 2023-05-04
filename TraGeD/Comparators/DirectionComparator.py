from Structures.DB_Structures import *
from Comparators.IComparator import *

import math
from Common.PropertiesJSON import *
def dotproduct(v1, v2):
    return sum((a*b) for a, b in zip(v1, v2))

def length(v):
    return math.sqrt(dotproduct(v, v))

def angle(v1, v2):
    leng = (length(v1) * length(v2))
    if leng ==0 :
        return 0 # Not Moving object have the same angle
    val = dotproduct(v1, v2) / leng
    if val > 1 :
        val = 1
    if val <-1 :
        val = -1
    return math.acos(val)

def toDegrees(angle):
    return 180*(angle/math.pi)

class DirectionComparatorForTrajectories(IComparator):
    """Compare direction of two trajectories. """
    
    def setSelf(self):
        IComparator.setSelf(self)
        self.tolerance = PARAMETERS.tryGetParameter(self,PARAMETERS.tolerance,1)
        self.maxAngle = PARAMETERS.tryGetParameter(self,PARAMETERS.maxAngle,45)
        self.minProb = PARAMETERS.tryGetParameter(self,PARAMETERS.minimalProbability,0.3)

    def countDirectionProb(self,traj1,traj2):
        #GET ANGLE 
        bt1, bx1, by1 = traj1.getBeginPoint()
        et1, ex1, ey1 = traj1.getEndPoint()
        bt2, bx2, by2 = traj2.getBeginPoint()
        et2, ex2, ey2 = traj2.getEndPoint()
 
        vx1 = ex1-bx1
        vy1 = ey1-by1
        vx2 = ex2-bx2
        vy2 = ey2-by2
        vec1 = [vx1,vy1]
        vec2 = [vx2,vy2]
        ang = toDegrees(angle(vec1,vec2))
        
        tolerance = self.tolerance
        maxAngle = self.maxAngle
        minProb = self.minProb
        
        if(ang <= tolerance):
            return 1

        if(maxAngle <= ang):
            return minProb

        na = ang - tolerance
        mez = maxAngle - tolerance
        return minProb+((1-na/mez)*(1-minProb))

    def compare(self,traj1,traj2):
        return self.countDirectionProb(traj1,traj2)

