from Common.Functions import *

#Object has a cahche -> Place where can a third party class store data 
class ICacheable:

    def __init__(self):
        self.cache = Cache()

    def resetCache(self):
        del self.cache 
        self.cache = Cache()

class Connectable:
    pass

class IUnit(ICacheable,Connectable):
    
    def areUnitsConnectable(self,unit)-> bool:
        raise Exception("NotImplementedException")

class IGroup(ICacheable,Connectable):

    def areGroupsMergable(self,group:int) -> bool:
        raise Exception("NotImplementedException")

    def addUnit(self,unit):
        raise Exception("NotImplementedException")

    def removeUnit(self,unit):
        raise Exception("NotImplementedException")

    def isUnitAddable(self,unit)-> bool:
        raise Exception("NotImplementedException")

    def absorbGroup(self,group):
        raise Exception("NotImplementedException")