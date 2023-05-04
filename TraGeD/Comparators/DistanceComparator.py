from Structures.DB_Structures import *
from Comparators.IComparator import *

import math
from Common.PropertiesJSON import *
from Common.Functions import *


class DistanceComparatorForDetections(IComparator):
    """Compare distance of two detections. To compare the distance, use a size of detections."""
    # This approach in not the best, because distance of two object should be relative to time difference.  

    def countDistance(self,det1,det2):
        x = det1.center_x - det2.center_x
        y = det1.center_y - det2.center_y
        distance = math.sqrt(x**2+y**2) 
        return distance

    def compare(self,det1,det2):
        distance = self.countDistance(det1,det2)
        if(distance<0):
            return 0
        
        size = (det1.height + det2.height + det2.width + det1.width)/4 
        return self.transformToProbability(distance,size*self.times)
    
    def setSelf(self):
        IComparator.setSelf(self)
        self.maxDiff = PARAMETERS.tryGetParameter(self,PARAMETERS.maximalDifference,0)
        self.minProb = PARAMETERS.tryGetParameter(self,PARAMETERS.minimalProbability,0)
        self.tolerance = PARAMETERS.tryGetParameter(self,PARAMETERS.tolerance,0)
        self.maxV = PARAMETERS.tryGetParameter(self,PARAMETERS.maximalDistance,1000)
        self.times = PARAMETERS.tryGetParameter(self,PARAMETERS.times,1)
            
class DistanceToSpeedComparatorForDetections(DistanceComparatorForDetections): 
    """Compare distance of two detections. To compare the distance, use a size of detections per second as a speed ."""
    # This approach is using a size of detections per second as a basic speed of object. This approach is better than using a fix distance,
    # because we can commpare a detections with a big time difference 
    def compare(self,det1,det2):
        distance = self.countDistance(det1,det2)
        if(distance<0):
            return 0
        time = abs((det1.getRefFrame().timestamp - det2.getRefFrame().timestamp)).total_seconds()
        if(time ==0):
            return 0
        distance = distance/time
        size = (det1.height + det2.height + det2.width + det1.width)/4 
        return self.transformToProbability(distance,size)
    
class DistanceToSizeComparatorForTrajectories(DistanceComparatorForDetections):
    """Compare distance of two trajectories. To compare the distance, use a size of detections crop."""
    # This approach in not the best, because distance of two trajectories should be relative to time difference. 
    def countDistanceAndTime(self,traj1,traj2):
        bt1, bx1, by1 = traj1.getBeginPoint()
        et1, ex1, ey1 = traj1.getEndPoint()
        bt2, bx2, by2 = traj2.getBeginPoint()
        et2, ex2, ey2 = traj2.getEndPoint()
 
        if(bt1>=et2 or bt2 >= et1):
            if(bt1>=et2):
                x = abs(bx1-ex2)
                y = abs(by1-ey2)
                time = abs(bt1-et2).total_seconds()
            else:
                x = abs(ex1-bx2)
                y = abs(ey1-by2)
                time = abs(bt2-et1).total_seconds()
            distance = math.sqrt(x**2+y**2) 
            return distance, time

        bover = abs(bt1 - bt2)
        eover = abs(et1 - et2)
        f1to2 = abs(bt2 - et1) 
        f2to1 = abs(bt1 - et2)

        minVal = min(bover,eover,f1to2,f2to1)
        time = minVal
        if(minVal == bover):
            x = abs(bx1-bx2)
            y = abs(by1-by2)

        if(minVal == eover):
            x = abs(ex1-ex2)
            y = abs(ey1-ey2)

        if(minVal == f1to2):
            x = abs(ex1-bx2)
            y = abs(ey1-by2)

        if(minVal == f2to1):
            x = abs(bx1-ex2)
            y = abs(by1-ey2)
        
        distance = math.sqrt(x**2+y**2) 
        return distance, time

    """This class compare distance between objects and compare it with average size of objects"""
    def compare(self,traj1,traj2):
        distance, time = self.countDistanceAndTime(traj1,traj2)
        if(distance < 0):
            return 0
        size = (traj1.getAvgWidth()+traj2.getAvgWidth()+traj1.getAvgHeight()+traj2.getAvgHeight())/4
        return self.transformToProbability(distance,self.times*size)
    
class DistanceToSpeedComparatorForTrajectories(DistanceToSizeComparatorForTrajectories):
    """Compare distance of two trajectories. To compare the distance, use a size of trajectories detections per second as a speed ."""
    # This approach is using a size of detections per second as a basic speed of object. This approach is better than using a fix distance,
    # because we can commpare a detections with a big time difference 

    def getSpeeds(self,traj,size):
        
        try:
            maxSpeed = traj.cache._DistanceToSpeedComparatorForTrajectories_maxSpeed
            avgSpeed = traj.cache._DistanceToSpeedComparatorForTrajectories_avgSpeed
            return maxSpeed, avgSpeed
        except:
            sort = sorted(traj.detections, key=lambda item: item.getRefFrame().timestamp)
            chunks = split(sort,size)
            
            if(len(chunks[-1])<(size/2) and len(chunks) > 1):
                chunks[-2].extend(chunks.pop(-1))
            maxSpeed = 0   
            avgSpeed = 0
            size = 0
            for block in chunks :
                fst = block[0]
                lst = block[-1]
                time = abs(lst.getRefFrame().timestamp - fst.getRefFrame().timestamp).total_seconds()
                x = lst.center_x - fst.center_x
                y = lst.center_y - fst.center_y
                distance = math.sqrt(x**2+y**2)
                if time > 0:
                    speed = distance/time
                    maxSpeed = max(speed,maxSpeed)
                    size += 1
                    avgSpeed += speed
            if size > 0 :
                avgSpeed = avgSpeed/size
                
            traj.cache._DistanceToSpeedComparatorForTrajectories_maxSpeed = maxSpeed
            traj.cache._DistanceToSpeedComparatorForTrajectories_avgSpeed = avgSpeed
            return maxSpeed, avgSpeed
            
    def compare(self,traj1,traj2):
        speed1, avg1 = self.getSpeeds(traj1,15)
        speed2, avg2 = self.getSpeeds(traj2,15)
        maximal = max(traj1.getAvgHeight(),traj1.getAvgWidth(),traj2.getAvgHeight(),traj2.getAvgWidth())
        conSpeed = self.countConntectingSpeed(traj1,traj2)
        if(not conSpeed):
            if(avg1 == 0 or avg2 == 0):
                return 0
            return min(avg1/avg2,avg2/avg1)
        # Find a speed of trajoctories and count the speed to conntect them
        # If it is impossible - trajectories are over each other - use ratio of speed  
        return self.transformToProbability(conSpeed,max(speed1,speed2))

    def countConntectingSpeed(self,traj1,traj2):
        bt1, bx1, by1 = traj1.getBeginPoint()
        et1, ex1, ey1 = traj1.getEndPoint()
        bt2, bx2, by2 = traj2.getBeginPoint()
        et2, ex2, ey2 = traj2.getEndPoint()
 
        if(bt1>=et2 or bt2 >= et1): # DLE CASU MUSI NAVAZOVAT
            if(bt1>=et2):
                x = abs(bx1-ex2)
                y = abs(by1-ey2)
            else:
                x = abs(ex1-bx2)
                y = abs(ey1-by2)
            distance = math.sqrt(x**2+y**2) 
            return distance
        return None

    def countMaxSpeedTraj(self,traj):
        try:
            speed = traj.cache._DistanceToSpeedComparatorForTrajectories_Deprecated_speed
        except:
            detections = traj.detections
            total = 0
            for i in range(0,len(detections)-1):
                det1 = detections[i]
                det2 = detections[i+1]
                x = det1.center_x - det2.center_x
                y = det1.center_y - det2.center_y
                distance = math.sqrt(x**2+y**2)
                total += distance
            speed = total/abs((traj.getEndTime()-traj.getBeginTime()).total_seconds())
            traj.cache._DistanceToSpeedComparatorForTrajectories_Deprecated_speed = speed
        return speed

    def countMaxSpeed(self,traj1,traj2):
        speed1 = self.countMaxSpeedTraj(traj1)
        speed2 = self.countMaxSpeedTraj(traj2)
        maximal = max(traj1.getAvgHeight(),traj1.getAvgWidth(),traj2.getAvgHeight(),traj2.getAvgWidth())
        if(max(speed1,speed2) > maximal):
             return min(speed1,speed2,maximal)
        return max(speed1,speed2)
    
class DistanceToSpeedComparatorForDetectionsTest(IComparator):
    """NOT USED - NOT USABLE. Compare distance of two detections. Distance divided by constant.  """
    # This approach was designed during annotations.- In annotations are detections present to the annotator sorted by distance to the last accepted annotation.
    # This approach usually work , but fail with missing annotation or during intersections.
    # The idea will be improved and tested again, but in the current state work worse than the others
    def countDistance(self,det1,det2):
        x = det1.center_x - det2.center_x
        y = det1.center_y - det2.center_y
        distance = math.sqrt(x**2+y**2) 
        return distance

    def compare(self,det1,det2):
        distance = self.countDistance(det1,det2)
        if(distance<0):
            return 0
        
        return distance/1000
    
    def setSelf(self):
        IComparator.setSelf(self)
        self.maxDiff = PARAMETERS.tryGetParameter(self,PARAMETERS.maximalDifference,0)
        self.minProb = PARAMETERS.tryGetParameter(self,PARAMETERS.minimalProbability,0)
        self.tolerance = PARAMETERS.tryGetParameter(self,PARAMETERS.tolerance,0)
        self.maxV = PARAMETERS.tryGetParameter(self,PARAMETERS.maximalDistance,1000)
        self.times = PARAMETERS.tryGetParameter(self,PARAMETERS.times,1)

    

   
        

    
        

