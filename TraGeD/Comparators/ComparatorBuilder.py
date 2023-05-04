from Comparators.ClassComparator import *
from Comparators.Classification import *
from Comparators.ConnectabilityComparator import *
from Comparators.DirectionComparator import *
from Comparators.DistanceComparator import *
from Comparators.HistogramComparator import *
from Comparators.SizeComparator import *
from Comparators.TimeComparator import *
from Comparators import *


class ComparatorBuilder :
    def __init__(self,comparators,classify):
        self.buildComparators(comparators)
        self.setclassifier(classify)

    def instantiateClass(self,stringName):
        exec("self.obj = "+stringName+"()")
        return self.obj

    def instantiateClassParams(self,stringName,params):
        exec("self.obj = "+stringName+"(params)")
        return self.obj 

    def setclassifier(self,data):
        dt = data
        classif = dt.name 
        params = dt.params
        self.classifier = self.instantiateClassParams(classif,params)

    # MAKE THE COMPARING CHAIN
    def buildComparators(self,comparators):
        self.comparators = []
        for comparator in  comparators:
            comp = self.instantiateClass(comparator.name)
            self.comparators.append(comp)
            if(comparator.params) :
                comp.setParams(comparator.params)
            comp.setSelf()  

    # COMPARE TWO DETECTIONS 
    def compare(self,det1,det2):
        compared = [] 
        for comp in self.comparators :
            value = comp.compare(det1,det2)
            compared.append(value)
            if not comp.isValid(value) :
                return False, []
        return True, compared

    def generateClassification(self,vals):
        return self.classifier.classify(vals)

    def filter(self,comp):
        filtered = []
        for c in comp:
            if(c.isValid and self.checkTreshold(c.getClassification)): #FIX
                filtered.append(c)
        return filtered

    def checkTreshold(self,value):
        return self.classifier.thresholdCheck(value)


