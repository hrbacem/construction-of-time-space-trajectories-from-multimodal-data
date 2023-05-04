from Structures.DB_Structures import *
from Comparators.IComparator import *

from Common.PropertiesJSON import *

class ClassComparatorForDetections(IComparator):
    """ This comparator is prepared to support a different object classes and its hierarchy."""
    def setParameters(self,penalization):
        self.penalization = penalization

    def compare(self,det1,det2):
        if(det1.getClass() == det2.getClass()):
            return 1
        else:
            return self.penalization

class ClassComparatorForTrajectories(ClassComparatorForDetections):
    """ This comparator is prepared to support a different classes and its hierarchy."""
    # In the current state, we are mainly processing humans, detections but in the future we should be prepared to support combined classes. 
    # For example - Truck is a sub groub of car and detections are not as good as we wish, so sometimes is a one car labeled as truck and sometimes as c car.    
    def compare(self,traj1,traj2):
        if(traj1.getClass() == traj2.getClass()):
            return 1 
        else:
            return self.penalization 

class MergableComparatorForTrajectories(IComparator):
    """ This comparator is here to check if trajectories are connectable. """    
    def compare(self,traj1,traj2):
        if(traj1.areGroupsMergable(traj2)):
            return 1
        else:
            return 0

    def isValid(self, value):
        return (value > 0)
