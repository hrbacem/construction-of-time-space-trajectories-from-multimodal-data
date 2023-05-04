import unittest
from unittest.mock import MagicMock
from  Comparators.ConnectabilityComparator import ComplexComparatorForTrajectories
from  Comparators.DistanceComparator import *
from datetime import datetime

#DETECTIONS
class TestDistanceComparatorForDetections(unittest.TestCase):
    @classmethod
    def setUpClass(self):
        self.distanceComparatorForDetections = DistanceComparatorForDetections()
        self.distanceComparatorForDetections.setSelf()

        detekce1 = MagicMock ()
        detekce1.cache = Cache()
        detekce1.center_x = 100
        detekce1.center_y = 100
        ref = Cache()
        ref.timestamp = datetime.fromtimestamp(10)
        detekce1.getRefFrame = MagicMock (return_value=ref)
        detekce1.width = 90
        detekce1.height = 110
        self.detekce1 = detekce1

        detekce2 = MagicMock ()
        detekce2.cache = Cache()
        detekce2.center_x = 160
        detekce2.center_y = 100
        ref = Cache()
        ref.timestamp = datetime.fromtimestamp(20)
        detekce2.getRefFrame = MagicMock (return_value=ref)
        detekce2.width = 90
        detekce2.height = 110
        self.detekce2 = detekce2

        detekce3 = MagicMock ()
        detekce3.cache = Cache()
        detekce3.center_x = 210
        detekce3.center_y = 100
        ref = Cache()
        ref.timestamp = datetime.fromtimestamp(30)
        detekce3.getRefFrame = MagicMock (return_value=ref)
        detekce3.width = 90
        detekce3.height = 110
        self.detekce3 = detekce3

    def test_CloseEnoughtRelative(self):
        self.assertEqual(self.distanceComparatorForDetections.compare(self.detekce1,self.detekce2),1, "Detections are close enought.")
        self.assertEqual(self.distanceComparatorForDetections.compare(self.detekce3,self.detekce2),1, "Detections are close enought.")

    def test_TooFarRelative(self):
        self.assertEqual(self.distanceComparatorForDetections.compare(self.detekce1,self.detekce3),0, "Detections are too far -> PROB should be 0")

    def test_CloseEnoughtRelative_SET_TIMES(self):
        self.distanceComparatorForDetections.times = 2 #SET INSIDE VALUE
        self.assertEqual(self.distanceComparatorForDetections.compare(self.detekce1,self.detekce2),1, "Detections are close enought.")
        self.assertEqual(self.distanceComparatorForDetections.compare(self.detekce3,self.detekce2),1, "Detections are close enought.")
        self.assertEqual(self.distanceComparatorForDetections.compare(self.detekce1,self.detekce3),1, "Detections are close enought.")
        self.distanceComparatorForDetections.times = 1 #SET BACK

    def test_TooFarRelative_SET_TIMES(self):
        self.distanceComparatorForDetections.times = 0.49 #SET INSIDE VALUE
        self.assertEqual(self.distanceComparatorForDetections.compare(self.detekce1,self.detekce2),0, "Detections are too far -> PROB should be 0")
        self.distanceComparatorForDetections.times = 1 #SET BACK

    def test_CloseEnoughtRelative_SET_TOLERANCE(self):
        self.distanceComparatorForDetections.tolerance = 0.1 #SET INSIDE VALUE
        self.assertEqual(self.distanceComparatorForDetections.compare(self.detekce1,self.detekce2),1, "Detections are close enought.")
        self.assertEqual(self.distanceComparatorForDetections.compare(self.detekce3,self.detekce2),1, "Detections are close enought.")
        self.assertEqual(self.distanceComparatorForDetections.compare(self.detekce1,self.detekce3),1, "Detections are close enought.0")       
        self.distanceComparatorForDetections.tolerance = 0 #SET INSIDE VALUE

class TestDistanceToSpeedComparatorForDetections(unittest.TestCase):
    @classmethod
    def setUpClass(self):
        self.distanceToSpeedComparatorForDetections = DistanceToSpeedComparatorForDetections()
        self.distanceToSpeedComparatorForDetections.setSelf()

        detekce1 = MagicMock ()
        detekce1.cache = Cache()
        detekce1.center_x = 100
        detekce1.center_y = 100
        ref = Cache()
        ref.timestamp = datetime.fromtimestamp(10)
        detekce1.getRefFrame = MagicMock (return_value=ref)
        detekce1.width = 90
        detekce1.height = 110
        self.detekce1 = detekce1

        detekce2 = MagicMock ()
        detekce2.cache = Cache()
        detekce2.center_x = 150
        detekce2.center_y = 100
        ref = Cache()
        ref.timestamp = datetime.fromtimestamp(10.5)
        detekce2.getRefFrame = MagicMock (return_value=ref)
        detekce2.width = 90
        detekce2.height = 110
        self.detekce2 = detekce2

        detekce3 = MagicMock ()
        detekce3.cache = Cache()
        detekce3.center_x = 210
        detekce3.center_y = 100
        ref = Cache()
        ref.timestamp = datetime.fromtimestamp(11)
        detekce3.getRefFrame = MagicMock (return_value=ref)
        detekce3.width = 90
        detekce3.height = 110
        self.detekce3 = detekce3

    def test_CloseEnoughtSizeble(self):
        self.assertEqual(self.distanceToSpeedComparatorForDetections.compare(self.detekce1,self.detekce2),1, "Detections are close enought.")

    def test_TooFarSizeble(self):
        self.assertEqual(self.distanceToSpeedComparatorForDetections.compare(self.detekce1,self.detekce3),0, "Detections are too far -> PROB should be 0")
        self.assertEqual(self.distanceToSpeedComparatorForDetections.compare(self.detekce3,self.detekce2),0, "Detections are too far -> PROB should be 0")

    def test_CloseEnoughtSizeble_SET_TIMES(self):
        self.distanceToSpeedComparatorForDetections.times = 3 #SET INSIDE VALUE
        self.assertEqual(self.distanceToSpeedComparatorForDetections.compare(self.detekce1,self.detekce2),1, "Detections are close enought.")
       
        self.distanceToSpeedComparatorForDetections.times = 1 #SET BACK

    def test_CloseEnoughtSizeble_SET_TOLERANCE(self):
        self.distanceToSpeedComparatorForDetections.tolerance = 0.2 #SET INSIDE VALUE
        self.assertEqual(self.distanceToSpeedComparatorForDetections.compare(self.detekce1,self.detekce2),1, "Detections are close enought.")
        self.assertEqual(self.distanceToSpeedComparatorForDetections.compare(self.detekce3,self.detekce2),1, "Detections are close enought.")
        self.assertEqual(self.distanceToSpeedComparatorForDetections.compare(self.detekce1,self.detekce3),1, "Detections are close enought.")       
        self.distanceToSpeedComparatorForDetections.tolerance = 0 #SET INSIDE VALUE


#TRAJECTORIES
class TestComplexComparatorForTrajectories(unittest.TestCase):

    @classmethod
    def setUpClass(self):
        """
        Vytvorim si  body a namockuji si je tak abych pokryl vsechny varianty -> Namockuji varianty jen to co vola ConnectabilityComparator
        """
        traj1 = MagicMock ()
        traj1.cache = Cache()
        traj1.getBeginTime = MagicMock (return_value=datetime.fromtimestamp(0))
        traj1.getEndTime = MagicMock (return_value=datetime.fromtimestamp(10))
        traj1.getPoints = MagicMock (return_value=[(0,0),(5,5),(10,10)])
        traj1.getAvgSize = MagicMock (return_value=10)
        self.traj1 = traj1
        
        traj2 = MagicMock ()
        traj2.cache = Cache()
        traj2.getBeginTime = MagicMock (return_value=datetime.fromtimestamp(11))
        traj2.getEndTime = MagicMock (return_value=datetime.fromtimestamp(20))
        traj2.getPoints = MagicMock (return_value=[(10,0),(15,5),(20,10)])
        traj2.getAvgSize = MagicMock (return_value=10)
        self.traj2 = traj2
        
        traj3 = MagicMock ()
        traj3.cache = Cache()
        traj3.getBeginTime = MagicMock (return_value=datetime.fromtimestamp(2))
        traj3.getEndTime = MagicMock (return_value=datetime.fromtimestamp(8))
        traj3.getPoints = MagicMock (return_value=[(3,3),(5,5),(7,7)])
        traj3.getAvgSize = MagicMock (return_value=10)
        traj3.getAvgSize = MagicMock (return_value=10)
        self.traj3 = traj3

        traj4 = MagicMock ()
        traj4.cache = Cache()
        traj4.getBeginTime = MagicMock (return_value=datetime.fromtimestamp(5))
        traj4.getEndTime = MagicMock (return_value=datetime.fromtimestamp(15))
        traj4.getPoints = MagicMock (return_value=[(6,6),(7,7),(10,10)]) #Vraceni pod casti 
        traj4.getAvgSize = MagicMock (return_value=10)
        self.traj4 = traj4

        traj5 = MagicMock ()
        traj5.cache = Cache()
        traj5.getBeginTime = MagicMock (return_value=datetime.fromtimestamp(11))
        traj5.getEndTime = MagicMock (return_value=datetime.fromtimestamp(21))
        traj5.getPoints = MagicMock (return_value=[(11,11),(7,17),(4,19)]) #Vraceni pod casti 
        traj5.getAvgSize = MagicMock (return_value=10)
        self.traj5 = traj5

        traj6 = MagicMock ()
        traj6.cache = Cache()
        traj6.getBeginTime = MagicMock (return_value=datetime.fromtimestamp(11))
        traj6.getEndTime = MagicMock (return_value=datetime.fromtimestamp(21))
        traj6.getPoints = MagicMock (return_value=[(8,12),(6,14),(4,16)]) #Vraceni pod casti 
        traj6.getAvgSize = MagicMock (return_value=10)
        self.traj6 = traj6

        """POUZIVAM ZAKLADNI PARAMETRY"""
        self.comp = ComplexComparatorForTrajectories()
        self.comp.setSelf()

    def test_TrajectoriesAreIncompatible(self):
        self.assertEqual(self.comp.compare(self.traj1,self.traj2), False, "Trajectories are incompatible")

    def test_TrajectoryIsSubPart_subPArt(self):
        self.assertEqual(self.comp.compare(self.traj1,self.traj3), True, "Trajectory is not subpart")

    def test_TrajectoryIsSubPart_Overlap(self):
        self.assertEqual(self.comp.compare(self.traj1,self.traj4), True, "Trajectories is not overlap")

    def test_TrajectoryIsConnectable_Forward(self):
        self.assertEqual(self.comp.compare(self.traj1,self.traj5), True, "Trajectories are not connectable - forward")

    def test_TrajectoryIsConnectable_Backward(self):
        self.assertEqual(self.comp.compare(self.traj1,self.traj6), True, "Trajectories are not connectable - backward")
    
    def test_TrajectoryIsNotConnectable_Backward(self):
        self.traj6.getAvgSize = MagicMock (return_value=0.2)
        self.assertEqual(self.comp.compare(self.traj1,self.traj6), False, "Trajectories are not connectable - backward - because of size")



    def test_Conectability(self):
        self.assertEqual(5+4, 9, "incorrect area")

class TestDistanceToSizeComparatorForTrajectories(unittest.TestCase):
    
    @classmethod
    def setUpClass(self):
        self.distanceToSizeComparatorForTrajectories = DistanceToSizeComparatorForTrajectories()
        self.distanceToSizeComparatorForTrajectories.setSelf()

        traj1 = MagicMock()
        traj1.getBeginPoint = MagicMock (return_value=(datetime.fromtimestamp(0),100,100))
        traj1.getEndPoint = MagicMock (return_value=(datetime.fromtimestamp(10),100,200))
        traj1.getAvgHeight = MagicMock (return_value=(10))
        traj1.getAvgWidth = MagicMock (return_value=(10))
        self.traj1 = traj1

        traj2 = MagicMock()
        traj2.getBeginPoint = MagicMock (return_value=(datetime.fromtimestamp(12),100,220))
        traj2.getEndPoint = MagicMock (return_value=(datetime.fromtimestamp(22),100,320))
        traj2.getAvgHeight = MagicMock (return_value=(10))
        traj2.getAvgWidth = MagicMock (return_value=(10))
        self.traj2 = traj2
        
        traj3 = MagicMock()
        traj3.getBeginPoint = MagicMock (return_value=(datetime.fromtimestamp(12),100,220))
        traj3.getEndPoint = MagicMock (return_value=(datetime.fromtimestamp(22),100,320))
        traj3.getAvgHeight = MagicMock (return_value=(1000))
        traj3.getAvgWidth = MagicMock (return_value=(1000))
        self.traj3 = traj3
        
    def test_TooFar(self):
        self.assertEqual(self.distanceToSizeComparatorForTrajectories.compare(self.traj1,self.traj2),0, "Detections are too far -> PROB should be 0")
    
    def test_CloseEnought(self):
        self.assertEqual(self.distanceToSizeComparatorForTrajectories.compare(self.traj1,self.traj3),1, "Detections are close enought.")
        
    def test_CloseEnought(self):
        v = self.distanceToSizeComparatorForTrajectories.tolerance
        self.distanceToSizeComparatorForTrajectories.tolerance=5
        self.assertEqual(self.distanceToSizeComparatorForTrajectories.compare(self.traj1,self.traj2),1, "Detections are close enought.")
        self.distanceToSizeComparatorForTrajectories.tolerance=v
        
class TestDistanceToSpeedComparatorForTrajectories(unittest.TestCase):
    
    @classmethod
    def setUpClass(self):
        self.distanceToSpeedComparatorForTrajectories = DistanceToSpeedComparatorForTrajectories()
        self.distanceToSpeedComparatorForTrajectories.setSelf()

        traj1 = MagicMock()
        traj1.getBeginPoint = MagicMock (return_value=(datetime.fromtimestamp(0),100,100))
        traj1.getEndPoint = MagicMock (return_value=(datetime.fromtimestamp(10),100,200))
        traj1.getAvgHeight = MagicMock (return_value=(10))
        traj1.getAvgWidth = MagicMock (return_value=(10))
        traj1.cache._DistanceToSpeedComparatorForTrajectories_maxSpeed = 10
        traj1.cache._DistanceToSpeedComparatorForTrajectories_avgSpeed = 10
        self.traj1 = traj1

        traj2 = MagicMock()
        traj2.getBeginPoint = MagicMock (return_value=(datetime.fromtimestamp(12),100,220))
        traj2.getEndPoint = MagicMock (return_value=(datetime.fromtimestamp(22),100,320))
        traj2.getAvgHeight = MagicMock (return_value=(10))
        traj2.getAvgWidth = MagicMock (return_value=(10))
        traj2.cache._DistanceToSpeedComparatorForTrajectories_maxSpeed = 10
        traj2.cache._DistanceToSpeedComparatorForTrajectories_avgSpeed = 10
        self.traj2 = traj2
        
        traj3 = MagicMock()
        traj3.getBeginPoint = MagicMock (return_value=(datetime.fromtimestamp(12),100,220))
        traj3.getEndPoint = MagicMock (return_value=(datetime.fromtimestamp(22),100,320))
        traj3.getAvgHeight = MagicMock (return_value=(1000))
        traj3.getAvgWidth = MagicMock (return_value=(1000))
        traj3.cache._DistanceToSpeedComparatorForTrajectories_maxSpeed = 100
        traj3.cache._DistanceToSpeedComparatorForTrajectories_avgSpeed = 100
        self.traj3 = traj3
        
    def test_TooFar(self):
        self.assertEqual(self.distanceToSpeedComparatorForTrajectories.compare(self.traj1,self.traj2),0, "Detections are too far -> PROB should be 0")
    
    def test_CloseEnought(self):
        self.assertEqual(self.distanceToSpeedComparatorForTrajectories.compare(self.traj1,self.traj3),1, "Detections are close enought.")
        
    def test_CloseEnought(self):
        v = self.distanceToSpeedComparatorForTrajectories.tolerance
        self.distanceToSpeedComparatorForTrajectories.tolerance=5
        self.assertEqual(self.distanceToSpeedComparatorForTrajectories.compare(self.traj1,self.traj2),1, "Detections are close enought.")
        self.distanceToSpeedComparatorForTrajectories.tolerance=v

