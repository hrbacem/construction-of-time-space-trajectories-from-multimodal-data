from Structures.DB_Structures import *
from Comparators.IComparator import *

from Common.PropertiesJSON import *

class TimeComparatorForDetections(IComparator):
    """Compare time between two detections."""
    # This comparator is used, because we have found out that during proccesing of the data- for detections, while we are using a big chunks of frames-
    # exists situations when we have to use time to separate two difference objects.
    def setSelf(self):
        IComparator.setSelf(self)
        self.minProb = PARAMETERS.tryGetParameter(self,PARAMETERS.minimalProbability,0)
        self.time = PARAMETERS.tryGetParameter(self,PARAMETERS.timems,15)
        self.tolerance = PARAMETERS.tryGetParameter(self,PARAMETERS.tolerance,1)

    def toProb(self,val):
        minProb = self.minProb
        time = self.time
        tolerance = self.tolerance

        if(val <= tolerance*time):
            return 1
        
        if val >= time :
            return minProb
        tm = time*(1-tolerance)
        di = val - time*tolerance
        return minProb+(1-(di/tm))*(1-minProb)    

    def compare(self,det1,det2):
        t1 = det1.getRefFrame().timestamp
        t2 = det2.getRefFrame().timestamp
        time = abs(t2-t1).total_seconds()
        return self.toProb(time)

class TimeComparatorForTrajectories(TimeComparatorForDetections):
    """Compare time between two trajectories."""

    def countTime(self,traj1,traj2):
        bt1 = traj1.getBeginTime()
        et1 = traj1.getEndTime()
        bt2 = traj2.getBeginTime()
        et2 = traj2.getEndTime()
        if(bt1>=et2 or bt2 >= et1):
            if(bt1>et2):
                return abs((bt1 - et2).total_seconds())
            else:
                return abs((bt2 - et1).total_seconds())

        #Trajectories are somehow over them selves
        beginToBegin = abs((bt1 - bt2).total_seconds())
        endToEnd = abs((et1 - et2).total_seconds())

        return  min(beginToBegin,endToEnd)

    def compare(self,traj1,traj2):
        time = self.countTime(traj1,traj2)
        return self.toProb(time)




    