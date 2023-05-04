import unittest
from unittest.mock import MagicMock
from  Comparators.SizeComparator import *
from datetime import datetime

#DETECTIONS
class TestSizeComparatorForDetections(unittest.TestCase):
    @classmethod
    def setUpClass(self):
        self.sizeComparatorForDetections = SizeComparatorForDetections()
        self.sizeComparatorForDetections.setSelf()

        detekce1 = MagicMock ()
        detekce1.width = 90
        detekce1.height = 110
        self.detekce1 = detekce1

        detekce2 = MagicMock ()
        detekce2.width = 90
        detekce2.height = 110
        self.detekce2 = detekce2

        detekce3 = MagicMock ()
        detekce3.width = 95
        detekce3.height = 120
        self.detekce3 = detekce3

    def test_SameSize(self):
        self.assertEqual(self.sizeComparatorForDetections.compare(self.detekce1,self.detekce2),1, "Detections are same sized.")
        
    def test_DifferentSize(self):
        self.assertEqual(self.sizeComparatorForDetections.compare(self.detekce1,self.detekce3),0, "Detections are not same sized.")
        
class TestSizeComparatorForTrajectories(unittest.TestCase):
    @classmethod
    def setUpClass(self):
        self.sizeComparatorForTrajectories = SizeComparatorForTrajectories()
        self.sizeComparatorForTrajectories.setSelf()

        detekce1 = MagicMock ()
        detekce1.width = 90
        detekce1.height = 110
        self.detekce1 = detekce1

        detekce2 = MagicMock ()
        detekce2.width = 95
        detekce2.height = 120
        self.detekce2 = detekce2
        
        traj1 = MagicMock()
        traj1.getBeginPoint = MagicMock (return_value=(datetime.fromtimestamp(0),100,100))
        traj1.getEndPoint = MagicMock (return_value=(datetime.fromtimestamp(10),100,200))
        traj1.getBeginTime = MagicMock (return_value=(datetime.fromtimestamp(0)))
        traj1.getEndTime = MagicMock (return_value=(datetime.fromtimestamp(10)))
        traj1.getBeginDetection = MagicMock (return_value=(detekce1)) 
        traj1.getEndDetection = MagicMock (return_value=(detekce1)) 
        self.traj1 = traj1
        
        traj2 = MagicMock()
        traj2.getBeginPoint = MagicMock (return_value=(datetime.fromtimestamp(11),100,100))
        traj2.getEndPoint = MagicMock (return_value=(datetime.fromtimestamp(20),100,200))
        traj2.getBeginTime = MagicMock (return_value=(datetime.fromtimestamp(11)))
        traj2.getEndTime = MagicMock (return_value=(datetime.fromtimestamp(20)))
        traj2.getBeginDetection = MagicMock (return_value=(detekce1)) 
        traj2.getEndDetection = MagicMock (return_value=(detekce1)) 
        self.traj2 = traj2
        
        traj3 = MagicMock()
        traj3.getBeginPoint = MagicMock (return_value=(datetime.fromtimestamp(11),100,100))
        traj3.getEndPoint = MagicMock (return_value=(datetime.fromtimestamp(20),100,200))
        traj3.getBeginTime = MagicMock (return_value=(datetime.fromtimestamp(11)))
        traj3.getEndTime = MagicMock (return_value=(datetime.fromtimestamp(20)))
        traj3.getBeginDetection = MagicMock (return_value=(detekce2)) 
        traj3.getEndDetection = MagicMock (return_value=(detekce2)) 
        self.traj3 = traj3

    def test_SameSize(self):
        self.assertEqual(self.sizeComparatorForTrajectories.compare(self.traj1,self.traj2),1, "Detections are same sized.")
        
    def test_DifferentSize(self):
        self.assertEqual(self.sizeComparatorForTrajectories.compare(self.traj1,self.traj3),0, "Detections are not same sized.")

