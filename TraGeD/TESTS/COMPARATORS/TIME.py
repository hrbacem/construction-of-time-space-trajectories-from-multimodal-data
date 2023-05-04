import unittest
from unittest.mock import MagicMock
from Comparators.TimeComparator import *
from Common.Functions import *
from datetime import datetime


#DETECTIONS
class TestTimeComparatorForDetections(unittest.TestCase):
    @classmethod
    def setUpClass(self):
        self.timeComparatorForDetections = TimeComparatorForDetections()
        self.timeComparatorForDetections.setSelf()

        detekce1 = MagicMock ()
        ref = Cache()
        ref.timestamp = datetime.fromtimestamp(10)
        detekce1.getRefFrame = MagicMock (return_value=ref)
        self.detekce1 = detekce1

        detekce2 = MagicMock ()
        ref = Cache()
        ref.timestamp = datetime.fromtimestamp(12)
        detekce2.getRefFrame = MagicMock (return_value=ref)
        self.detekce2 = detekce2

        detekce3 = MagicMock ()
        ref = Cache()
        ref.timestamp = datetime.fromtimestamp(30)
        detekce3.getRefFrame = MagicMock (return_value=ref)
        self.detekce3 = detekce3
        
        detekce4 = MagicMock ()
        ref = Cache()
        ref.timestamp = datetime.fromtimestamp(10.5)
        detekce4.getRefFrame = MagicMock (return_value=ref)
        self.detekce4 = detekce4

    def test_NearEnought(self):
        self.assertTrue(self.timeComparatorForDetections.compare(self.detekce1,self.detekce2)>0.5,  "Detections are not too much far away.")
        
    def test_InTolerance(self):
        self.assertTrue(self.timeComparatorForDetections.compare(self.detekce1,self.detekce4)>0.9,  "Detections are not too much far away.")
        
    def test_tooFar(self):
        self.assertEqual(self.timeComparatorForDetections.compare(self.detekce1,self.detekce3),0,  "Detections are too much far away.")
        
class TestTimeComparatorForTrajectories(unittest.TestCase):
    @classmethod
    def setUpClass(self):
        self.timeComparatorForTrajectories = TimeComparatorForTrajectories()
        self.timeComparatorForTrajectories.setSelf()

        traj1 = MagicMock()
        traj1.getBeginTime = MagicMock (return_value=(datetime.fromtimestamp(0)))
        traj1.getEndTime = MagicMock (return_value=(datetime.fromtimestamp(10)))
        self.traj1 = traj1
        
        traj2 = MagicMock()
        traj2.getBeginTime = MagicMock (return_value=(datetime.fromtimestamp(11)))
        traj2.getEndTime = MagicMock (return_value=(datetime.fromtimestamp(20)))
        self.traj2 = traj2
        
        traj3 = MagicMock()
        traj3.getBeginTime = MagicMock (return_value=(datetime.fromtimestamp(30)))
        traj3.getEndTime = MagicMock (return_value=(datetime.fromtimestamp(40)))
        self.traj3 = traj3

    def test_SameSize(self):
        self.assertTrue(self.timeComparatorForTrajectories.compare(self.traj1,self.traj2)>0.9, "Detections are same sized.")
        
    def test_DifferentSize(self):
        self.assertEqual(self.timeComparatorForTrajectories.compare(self.traj1,self.traj3),0, "Detections are not same sized.")

