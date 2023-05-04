from Structures.DB_Structures import *
from Comparators.IComparator import *
from Common.PropertiesJSON import *

class SizeComparatorForDetections(IComparator):
    """ Compare size of two detections."""
    # Even though the detections crops are not a consistent - size, We have found that for example for a lot of objects in same color, is a good way how to use "distance" to the camera is use a siye of objects. 
    def compare(self,det1,det2):
        d1w = det1.width
        d1h = det1.height
        d2w = det2.width
        d2h = det2.height
        val = min(d1h/d2h,d2h/d1h)*min(d1w/d2w,d2w/d1w) 
        return self.transformToProbability(2-val,1)

    def setParameters(self,maxDiff,minProb,tolerance):
        self.maxDiff = maxDiff
        self.minProb = minProb
        self.tolerance = tolerance

class SizeComparatorForTrajectories(SizeComparatorForDetections):
    """ Compare size of two trajectories. Use the detections from the start and end."""

    def compare(self,traj1,traj2):
        b1 = traj1.getBeginTime()
        e1 = traj1.getEndTime()

        b2 = traj2.getBeginTime()
        e2 = traj2.getEndTime()

        d1h = traj1.getAvgHeight()
        d1w = traj1.getAvgWidth()
        d2h = traj2.getAvgHeight()
        d2w = traj2.getAvgWidth()
        if(e1<=b2):
            det1 = traj1.getEndDetection()
            det2 = traj2.getBeginDetection()
            d1w = det1.width
            d1h = det1.height 
            d2w = det2.width
            d2h = det2.height 

        if(e2<=b1):
            det2 = traj2.getEndDetection()
            det1 = traj1.getBeginDetection()
            d1w = det1.width
            d1h = det1.height 
            d2w = det2.width
            d2h = det2.height

        val = min(d1h/d2h,d2h/d1h)*min(d1w/d2w,d2w/d1w) 
        return self.transformToProbability(2-val,1)