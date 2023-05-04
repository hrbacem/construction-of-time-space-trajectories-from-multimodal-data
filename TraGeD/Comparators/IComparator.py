from Common.PropertiesJSON import *
class IComparator:

    def __init__(self):
        self.threshold = -1

    def setParams(self,params):
        self._params = params
        for value in params:
            self.__dict__[value] = params[value]

    def compare(self,det1,det2):
        return 1

    def isValid(self, value):
        return self.checkRange(value)

    def checkRange(self,value):
        return True
        return self.threshold < value
        
        
    def setSelf(self):
        self.maxDiff = PARAMETERS.tryGetParameter(self,PARAMETERS.maximalDifference,0)
        self.minProb = PARAMETERS.tryGetParameter(self,PARAMETERS.minimalProbability,0)
        self.time = PARAMETERS.tryGetParameter(self,PARAMETERS.timems,15)
        self.tolerance = PARAMETERS.tryGetParameter(self,PARAMETERS.tolerance,0)
        self.penalization = PARAMETERS.tryGetParameter(self,PARAMETERS.penalization,0)
        
    def transformToProbability(self,value,referenceValue):
        #Minimal probability comparator can return 
        #(Can be used in cases when we are not to sure if reference value is good enought and we are not going to excluyde compared)
        minProb = self.minProb
        tolerance = self.tolerance
        maxDiff = self.maxDiff
        
        #The difference between the two values (value and reference value) is in tolerance
        if(value <= referenceValue*(1+tolerance)):
            return 1

        #The difference between the two values (value and reference value) isabsolutely out of our expected values
        if(value >= referenceValue*(1+maxDiff)):
            return minProb
        #The Value is bigger than the tolerance but smaller than our maximal expectation
        #We will assign linearry assign the probability 
        ration = value/referenceValue-(1+tolerance)
        space = (maxDiff-tolerance)
        ration = 1-ration/space #Less is better
        return ration*(1-minProb) + minProb
    