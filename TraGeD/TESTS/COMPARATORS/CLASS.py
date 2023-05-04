import unittest
from unittest.mock import MagicMock
from  Comparators.ClassComparator import *

#DETECTIONS
class TestClassComparatorForDetections(unittest.TestCase):
    @classmethod
    def setUpClass(self):
        self.classComparatorForDetections = ClassComparatorForDetections()
        self.classComparatorForDetections.setSelf()
        self.classComparatorForDetections.setParameters(0)

        detekce1 = MagicMock ()
        detekce1.getClass = MagicMock (return_value=("PERSON"))
        self.detekce1 = detekce1

        detekce2 = MagicMock ()
        detekce2.getClass = MagicMock (return_value=("PERSON"))
        self.detekce2 = detekce2

        detekce3 = MagicMock ()
        detekce3.getClass = MagicMock (return_value=("CAR"))

        self.detekce3 = detekce3

    def test_SameClass(self):
        self.assertEqual(self.classComparatorForDetections.compare(self.detekce1,self.detekce2),1, "Trajectories are same class.")
        
    def test_DifferentClass(self):
        self.assertEqual(self.classComparatorForDetections.compare(self.detekce1,self.detekce3),0, "Trajectories are not same class.")
        
class TestClassComparatorForTrajectories(unittest.TestCase):
    @classmethod
    def setUpClass(self):
        self.classComparatorForTrajectories = ClassComparatorForTrajectories()
        self.classComparatorForTrajectories.setSelf()
        self.classComparatorForTrajectories.setParameters(0)

        traj1 = MagicMock ()
        traj1.getClass = MagicMock (return_value=("PERSON"))
        self.traj1 = traj1

        traj2 = MagicMock ()
        traj2.getClass = MagicMock (return_value=("PERSON"))
        self.traj2 = traj2

        traj3 = MagicMock ()
        traj3.getClass = MagicMock (return_value=("CAR"))
        self.traj3 = traj3

    def test_SameClass(self):
        self.assertEqual(self.classComparatorForTrajectories.compare(self.traj1,self.traj2),1, "Detections are same class.")
        
    def test_DifferentClass(self):
        self.assertEqual(self.classComparatorForTrajectories.compare(self.traj1,self.traj3),0, "Detections are not same class.")
        
        
class TestMergableComparatorForTrajectories(unittest.TestCase):
    @classmethod
    def setUpClass(self):
        self.mergableComparatorForTrajectories = MergableComparatorForTrajectories()

        traj1 = Trajectory(MagicMock ())
        traj1.getSequenceNumbers = MagicMock (return_value=([0,1]))  
        traj1.getDetectionBySequenceNumber = MagicMock (return_value=(1))
        self.traj1 = traj1

        traj2 = Trajectory(MagicMock ())
        traj2.getSequenceNumbers = MagicMock (return_value=([2,3]))  
        traj2.getDetectionBySequenceNumber = MagicMock (return_value=(2))
        self.traj2 = traj2

        traj3 =Trajectory(MagicMock ())
        traj3.getSequenceNumbers = MagicMock (return_value=([1,2]))
        traj3.getDetectionBySequenceNumber = MagicMock (return_value=(3))
        self.traj3 = traj3

    def test_SameClass(self):
        self.assertEqual(self.mergableComparatorForTrajectories.compare(self.traj1,self.traj2),1, "Trajectories are mergable.")
        
    def test_DifferentClass(self):
        self.assertEqual(self.mergableComparatorForTrajectories.compare(self.traj1,self.traj3),0, "Trajectories are not mergable")

