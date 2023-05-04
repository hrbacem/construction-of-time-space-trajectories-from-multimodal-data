from Comparators.IComparator import *

import math
from Common.PropertiesJSON import *
from shapely.geometry import Point
from shapely.geometry.polygon import Polygon
from shapely.geometry import LineString

import numpy as np

def dotproduct(v1, v2):
  return sum((a*b) for a, b in zip(v1, v2))

def length(v):
  return math.sqrt(dotproduct(v, v))

def getAngle(v1, v2):
    leng = length(v1) * length(v2)
    if(leng == 0):
        return None
    return math.acos(min(1,abs(dotproduct(v1, v2) / leng)))

def toDegrees(angle):
    return 180*(angle/math.pi)

def normalize_vec(v):
    norm = np.linalg.norm(v)
    vector = v/norm
    return vector

def scale_vec(vector,size):
    vector = normalize_vec(vector)
    vec = []
    for v in vector :
        vec.append(v*size)
    return vec

def minus_vec(a,b):
    return (a[0]-b[0],a[1]-b[1])
    
def plus_vec(a,b):
    return (a[0]+b[0],a[1]+b[1])
    
def extraAngle(a,b):
    ang = getAngle(a,b)
    if(ang == None):
        return 0
    ang = ang*(180/math.pi)
    return ang

def rotatePoint(vector,point,angle=15):
    if(angle>180):
        angle = 180
    angle = (angle/180)*math.pi
    
    oldX = vector[0]
    oldY = vector[1]
    newX = oldX * math.cos(angle) - oldY * math.sin(angle)
    newY = oldX * math.sin(angle) + oldY * math.cos(angle)
    return (point[0]+newX,point[1]+newY)

class ComplexComparatorForTrajectories(IComparator):
    """ This comparator verify, that trajectories are connectable with respect to real-life moves.
        The comparator try to check that the trajectories fit in one of the cases.       
    """
    #The verification is very simple and easy to pass if trajectories are in legitimate positions, but we can easily eliminate strange states. 
    #Cases: 
    #Trajectories are over (time and position) each other or at least partially. 
    #Trajectories are not over each other (time) -> lets check the direction of trajectories -> one direction of trajectory has to aim the second - forward or backward.  

    def setSelf(self):
        IComparator.setSelf(self)
        self.time = PARAMETERS.tryGetParameter(self,PARAMETERS.timems,10)
        self.bufferSize = PARAMETERS.tryGetParameter(self,PARAMETERS.bufferSize,3)
        self.angle =  PARAMETERS.tryGetParameter(self,PARAMETERS.maxAngle,15)
        self.sizeTimes =  PARAMETERS.tryGetParameter(self,PARAMETERS.sizeOfPrediction,4) 

    def isOutOfRange(self,traj):
        return False

    def createShape(self,points):
        if(len(points)>1):
            shape = LineString(points)
        else:
            shape = Point(points[0])
        return shape

    def getFullShape(self,trajectory):
        try:
            shape = trajectory.cache._ComplexComparatorForTrajectories_fullShape
        except:
            shape = self.createShape(trajectory.getPoints())
            trajectory.cache._ComplexComparatorForTrajectories_fullShape = shape
        return shape

    def getSimplyfyShape(self,trajectory):
        try:
            shape = trajectory.cache._ComplexComparatorForTrajectories_simplifyShape
        except:
            smoothening = max(1,len(trajectory.getPoints())/10) 
            first = self.getFullShape(trajectory)
            shape = first.simplify(smoothening)
            trajectory.cache._ComplexComparatorForTrajectories_simplifyShape = shape
        return shape

    def getBufferedShape(self,trajectory):
        try:
            shape = trajectory.cache._ComplexComparatorForTrajectories_bufferedShape
        except:
            bufferSize = self.bufferSize*trajectory.getAvgSize()
            obj = self.getFullShape(trajectory)
            shape = obj.buffer(bufferSize)
            trajectory.cache._ComplexComparatorForTrajectories_bufferedShape = shape
        return shape
    
    def getForwardPolygonalShape(self,trajectory):
        try:
            shape = trajectory.cache._ComplexComparatorForTrajectories_forwardPolygonalShape
        except:
            angle = self.angle 
            size = self.sizeTimes*trajectory.getAvgSize()
            smooth = self.getSimplyfyShape(trajectory)
            last_0 = smooth.coords[-1]
            last_1 = smooth.coords[-2]
            shape = self.tryGetPolygon(last_0,last_1,size,angle)
            trajectory.cache._ComplexComparatorForTrajectories_forwardPolygonalShape = shape
        return shape

    def getFirstPoint(self,trajectory):
        try:
            shape = trajectory.cache._ComplexComparatorForTrajectories_firstPoint
        except:
            last = self.getFullShape(trajectory)
            shape = Point(last.coords[0])
            trajectory.cache._ComplexComparatorForTrajectories_firstPoint = shape
        return shape

    def getLastPoint(self,trajectory):
        try:
            shape = trajectory.cache._ComplexComparatorForTrajectories_lastPoint
        except:
            last = self.getFullShape(trajectory)
            shape = Point(last.coords[-1])
            trajectory.cache._ComplexComparatorForTrajectories_lastPoint = shape
        return shape

    def getBackwardPolygonalShape(self,trajectory):
        try:
            shape = trajectory.cache._ComplexComparatorForTrajectories_bBackwardPolygonalShape
        except:
            angle = self.angle 
            size = self.sizeTimes*trajectory.getAvgSize()
            
            smooth = self.getSimplyfyShape(trajectory)
            last_0 = smooth.coords[0]
            last_1 = smooth.coords[1]
            shape = self.tryGetPolygon(last_0,last_1,size,angle)
            trajectory.cache._ComplexComparatorForTrajectories_backwardPolygonalShape = shape
        return shape

    def tryGetPolygon(self,lastP,previousP,size,angle):
        vector = minus_vec(lastP,previousP)
        scaled = scale_vec(vector,size)
        if(vector == (0,0)):
            return None
        left =  rotatePoint(scaled,lastP,-angle)
        straight = plus_vec(lastP,scaled)
        right = rotatePoint(scaled,lastP,angle)
        try:
            return Polygon([lastP, left, straight, right])
        except:
            return None


    def tryConnect(self,f,l):
        """Try connect trajectory to forward and backward"""
        firstSmooth = self.getSimplyfyShape(f)
        lastSmooth = self.getSimplyfyShape(l)

        if(len(firstSmooth.coords)>1):
            polygon = self.getForwardPolygonalShape(f)
            if(polygon!=None):
                res = int(polygon.contains(self.getFirstPoint(l)))
                if(res > 0):
                    return res

        if(len(lastSmooth.coords)>1):
            polygon = self.getBackwardPolygonalShape(l)
            if(polygon!=None):
                res = int(polygon.contains(self.getLastPoint(f)))
                if(res > 0):
                    return res
        return 0

    def isSubPart(self,traj1,traj2):
        # ONE trajectory IS SUBPART of the another one
        bt1 = traj1.getBeginTime()
        et1 = traj1.getEndTime()
        bt2 = traj2.getBeginTime()
        et2 = traj2.getEndTime()
        
        if(not ((bt1 <= bt2 and bt2 <= et1) or (bt2 <= bt1 and bt1 <= et2))): 
            return None

        # Is a subpart
        if(bt1 <= bt2 and et2 <= et1):
            main = self.getBufferedShape(traj1)
            inside = self.getFullShape(traj2)
            return int(main.contains(inside))   

        if(bt2 <= bt1 and et1 <= et2):
            main = self.getBufferedShape(traj2)
            inside = self.getFullShape(traj1)
            return int(main.contains(inside))

        
        #TRAJEKTORIES are overlapping
        if(bt1 <= bt2 and et1 <= et2):
            start = self.getBufferedShape(traj1)
            end = self.createShape(traj2.getPoints(bt2,et1))
            return int(start.contains(end))

        if(bt2 <= bt1 and et2 <= et1):
            start = self.getBufferedShape(traj2)
            end = self.createShape(traj1.getPoints(bt1,et2))
            return int(start.contains(end))
        
        error("UNEXPECTED STATE OF ALGORHITM")

    def isConnectable(self,traj1,traj2):
        bt1 = traj1.getBeginTime()
        et1 = traj1.getEndTime()
        bt2 = traj2.getBeginTime()
        et2 = traj2.getEndTime()

        if(et2 <= bt1 and bt2 <= bt1):
            return self.tryConnect(traj2,traj1)

        if(et1 <= bt2 and bt1 <= bt2):
            return self.tryConnect(traj1,traj2)

        error("UNEXPECTED STATE OF ALGORHITM")

    def isTimeValid(self,traj1,traj2,time=20):
        bt1 = traj1.getBeginTime()
        et1 = traj1.getEndTime()
        bt2 = traj2.getBeginTime()
        et2 = traj2.getEndTime()

        if(bt1 <= bt2 and bt2 <=et1 ): #IS AUTOMATICALLY TIME VALID
            return True

        if(bt2 <= bt1 and bt1 <=et2 ): #IS AUTOMATICALLY TIME VALID
            return True

        if(et1 <= bt2 and abs(bt2-et1).total_seconds() <= time ):
            return True

        if(et2 <= bt1 and abs(bt1-et2).total_seconds() <= time ):
            return True

        return False

    def compare(self,traj1,traj2):

        
        if(not traj1.areGroupsMergable(traj2)):
            return 0

        if(self.isOutOfRange(traj1) or self.isOutOfRange(traj2)):
            return 0     

        time = self.time

        if(not self.isTimeValid(traj1,traj2,time)):
            return 0
            
        subPart = self.isSubPart(traj1,traj2)
        if(subPart != None):
            return subPart
 
        connect = self.isConnectable(traj1,traj2)
        if(connect != None):
            return connect
        return 0

    def isValid(self, value):
        return value > 0

class ComplexDirectionComparatorForTrajectories(ComplexComparatorForTrajectories):
    """ Compare direction of two trajectories. 
        Split trajectories to sub segments, and try to compare the direction of the last and first one. 
        Complex, because this comparator use a geometry to split trajectory to segments.
    """
    def setSelf(self):
        self.tolerance = PARAMETERS.tryGetParameter(self,PARAMETERS.tolerance,1)
        self.maxAngle = PARAMETERS.tryGetParameter(self,PARAMETERS.maxAngle,45)
        self.minProb = PARAMETERS.tryGetParameter(self,PARAMETERS.minimalProbability,0.3)

    def _countDirectionProb(self,traj1,traj2):
        tolerance = self.tolerance
        maxAngle = self.maxAngle
        minProb = self.minProb
        #GET ANGLE 
        bt1, bx1, by1 = traj1.getBeginPoint()
        et1, ex1, ey1 = traj1.getEndPoint()
        bt2, bx2, by2 = traj2.getBeginPoint()
        et2, ex2, ey2 = traj2.getEndPoint()

        if(bt1>=et2 or bt2 >= et1 ):
            if(bt2 >= et1):
                traj1, traj2 = traj2, traj1 

            smooth1 = self.getSimplyfyShape(traj1)
            smooth2 = self.getSimplyfyShape(traj2)

            bx1, by1 = smooth1.coords[-2]
            ex1, ey1 = smooth1.coords[-1]
            bx2, by2 = smooth2.coords[0]
            ex2, ey2 = smooth2.coords[1]
         
        
        vx1 = ex1-bx1
        vy1 = ey1-by1
        vx2 = ex2-bx2
        vy2 = ey2-by2

            #SET ANGLE
        vec1 = [vx1,vy1]
        vec2 = [vx2,vy2]

        radAngle = getAngle(vec1,vec2)
        if(not radAngle):
            return 0 
        ang = toDegrees(radAngle)
        
                
        if(ang <= tolerance):
            return 1

        if(maxAngle <= ang):
            return minProb

        na = ang - tolerance
        mez = maxAngle - tolerance
        return minProb+((1-na/mez)*(1-minProb))

    def compare(self,traj1,traj2):
        return self._countDirectionProb(traj1,traj2)

class ComplexSpeedComparatorForTrajectories(ComplexComparatorForTrajectories):
    """
        Compare speed and distance of two trajectories. 
        Split trajectories to sub segments, and compute speed over these segments. 
        Complex, because this comparator use a geometry to split trajectory to segments.
    """
    #The objects are not wlaking straight with constant speed. -> One object is in one vide for example staying on a spot, running, walking, changing a direction.. 
    #for example man catching a tram. 
    def setSelf(self):
        self.tolerance = PARAMETERS.tryGetParameter(self,PARAMETERS.tolerance,0)
        self.maxDiff = PARAMETERS.tryGetParameter(self,PARAMETERS.maxDiff,1)
        self.minProb = PARAMETERS.tryGetParameter(self,PARAMETERS.minimalProbability,0)

    def _countDirectionProb(self,traj1,traj2):
        tolerance = self.tolerance
        maxAngle = self.maxAngle
        minProb = self.minProb
        #GET ANGLE 
        bt1, bx1, by1 = traj1.getBeginPoint()
        et1, ex1, ey1 = traj1.getEndPoint()
        bt2, bx2, by2 = traj2.getBeginPoint()
        et2, ex2, ey2 = traj2.getEndPoint()

        if(bt1>=et2 or bt2 >= et1 ):
            if(bt2 >= et1):
                traj1, traj2 = traj2, traj1 
            points1 = self.get
            smooth1 = self.getSimplyfyShape(traj1)
            smooth2 = self.getSimplyfyShape(traj2)

            bx1, by1 = smooth1.coords[-2]
            ex1, ey1 = smooth1.coords[-1]
            bx2, by2 = smooth2.coords[0]
            ex2, ey2 = smooth2.coords[1]
         
        
        vx1 = ex1-bx1
        vy1 = ey1-by1
        vx2 = ex2-bx2
        vy2 = ey2-by2

            #SET ANGLE
        vec1 = [vx1,vy1]
        vec2 = [vx2,vy2]

        radAngle = getAngle(vec1,vec2)
        if(not radAngle):
            return 0 
        ang = toDegrees(radAngle)
        
                
        if(ang <= tolerance):
            return 1

        if(maxAngle <= ang):
            return minProb

        na = ang - tolerance
        mez = maxAngle - tolerance
        return minProb+((1-na/mez)*(1-minProb))

    def compare(self,traj1,traj2):
        return self._countDirectionProb(traj1,traj2)


    