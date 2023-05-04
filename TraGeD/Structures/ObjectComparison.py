
class ObjectComparison:
    def __init__(self,det1,det2,com,validity):
        self.det1 = det1
        self.det2 = det2
        self.com = com
        self.validity = validity 
        self.classification = None

    def setClassification(self,value):
        self.classification = value

    @property
    def getClassification(self):
        return self.classification

    @property
    def getDet1(self):
        return self.det1

    @property
    def getDet2(self):
        return self.det2

    @property
    def getComparison(self):
        return self.com

    @property
    def isValid(self):
        return self.validity