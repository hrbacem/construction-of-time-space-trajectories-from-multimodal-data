from Common.PropertiesJSON import *
import Transformers.ITransformer
from Transformers.Connectors import *
from Transformers.Cleaners import *
from Transformers import *
from Database.DBConnector import *
        
class TransformerBuilder :
    def __init__(self,transformatorsData,cache):
        self.buildTransformers(transformatorsData,cache)

    def instantiateClass(self,stringName):
        exec("self.obj = "+stringName+"()")
        return self.obj

    def buildTransformers(self,transformatorsData,cache):
        self.transformators = []
        for transformator in  transformatorsData:
            comp = self.instantiateClass(transformator.name)
            self.transformators.append(comp)
            if(transformator.params) :
                comp.setParams(transformator.params)
            comp.cache = cache
            comp.setSelf()
                    
    def generate(self,groups:list):
        generated = groups
        for transformer in self.transformators :
            generated = transformer.generate(generated)
        return generated
