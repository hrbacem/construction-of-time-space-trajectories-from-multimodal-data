from Common.PropertiesJSON import *
class IClassification:

    def __init__(self,parametry):
        self._parametry = parametry
        self.setParams(parametry)

    def setParams(self,params):        
        self.params = params
        for value in params:
            self.__dict__[value] = params[value]
        self.threshold = PARAMETERS.tryGetParameter(self,PARAMETERS.threshold,-1)

    def classify(self,vals):
        return vals[0]

    def thresholdCheck(self,value):
        return (value > self.threshold)



import statistics
class MeanClassification(IClassification):
    """ If vector contains 0 value-> return 0, otherwise an average value.  """
    def classify(self,vals):
        if(min(vals)<=0):
            return 0
        val = statistics.mean(vals)
        return val

class CrossClassification(IClassification):
    """ Return a product of a vector."""
    def classify(self,vals):
        val = 1
        for v in vals :
            val = val*v
        return val

class MaxValueClassification(IClassification):
    """ Return a max value of the vector."""
    def classify(self,vals):
        if(min(vals)<=0):
            return 0
        return max(vals)


#In the future we will implement more methods. But for now this is fine. 
 

