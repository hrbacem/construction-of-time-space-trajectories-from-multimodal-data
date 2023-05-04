import unittest
from  Comparators.TimeComparator import *

#DETECTIONS
class TestComparator(unittest.TestCase):     
        
    def test_valueBiggerThan(self):
        self.comparator = IComparator()
        self.comparator.setSelf()
        #THOSE VALUES ARE SET FROM Common.PropertiesJSON
        self.comparator.time = 0
        self.comparator.maxDiff = 0
        self.comparator.minProb = 0  
        self.assertTrue(self.comparator.transformToProbability(20,30)==1,  "Value is smaller than referenceValue")
        self.assertTrue(self.comparator.transformToProbability(30,30)==1,  "Value is smaller than referenceValue")
        self.assertTrue(self.comparator.transformToProbability(1,1.0001)==1,  "Value is smaller than referenceValue")
        self.assertTrue(self.comparator.transformToProbability(0.001,0.11)==1,  "Value is smaller than referenceValue")
        
        
    def test_valueInTolerance(self):
        self.comparator = IComparator()
        self.comparator.setSelf()
        #THOSE VALUES ARE SET FROM Common.PropertiesJSON
        self.comparator.tolerance = 1
        self.comparator.maxDiff = 0
        self.comparator.minProb = 0  
        self.assertTrue(self.comparator.transformToProbability(40,30)==1,  "Value is in tolerance")
        self.assertTrue(self.comparator.transformToProbability(60,30)==1,  "Value is in tolerance")
        
    def test_valueInMaximalDifference(self):
        self.comparator = IComparator()
        self.comparator.setSelf()
        #THOSE VALUES ARE SET FROM Common.PropertiesJSON
        self.comparator.tolerance = 0
        self.comparator.maxDiff = 1
        self.comparator.minProb = 0  
        self.assertTrue(self.comparator.transformToProbability(45,30)==0.5,  "Value is in maximal difference")
        self.assertTrue(self.comparator.transformToProbability(70,40)==0.25,  "Value is in maximal difference")
        
def test_valueIsOutOfBoundaries(self):
        self.comparator = Comparator()
        self.comparator.setSelf()
        #THOSE VALUES ARE SET FROM Common.PropertiesJSON
        self.comparator.tolerance = 0
        self.comparator.maxDiff = 1
        self.comparator.minProb = 2  
        self.assertTrue(self.comparator.transformToProbability(40,10)==0,  "Value is out of boundaries")
        self.assertTrue(self.comparator.transformToProbability(70,20)==0.25,  "Value is out of boundaries")
    
def test_mix(self):
        self.comparator = Comparator()
        self.comparator.setSelf()
        #THOSE VALUES ARE SET FROM Common.PropertiesJSON
        self.comparator.tolerance = 0
        self.comparator.maxDiff = 1
        self.comparator.minProb = 2  
        self.assertTrue(self.comparator.transformToProbability(20,10)==1,  "Value is tolerance")
        self.assertTrue(self.comparator.transformToProbability(15,10)==1,  "Value is tolerance")
        self.assertTrue(self.comparator.transformToProbability(25,10)==0.5,  "Value is in maximum difference")
        self.assertTrue(self.comparator.transformToProbability(30,10)==0,  "Value is in maximum difference")
        self.assertTrue(self.comparator.transformToProbability(70,20)==0,  "Value is out of boundaries")
        
        
