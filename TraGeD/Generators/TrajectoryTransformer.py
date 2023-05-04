from Generators.ITrajectoryGeneratorNode import * 
from Common.PropertiesJSON import GENERATING
from Transformers.TransformerBuilder import *
class TrajectoryTransformer(ITrajectoryGeneratorNode):

    def __init__(self,config,builder):
        ITrajectoryGeneratorNode.__init__(self,config,builder)
        self.params = GENERATING(config)
      
    def getLabel(self):
        return "GENERATING A CLEARING."

    def generateGroups(self,conf,cache):
        trajectories = self.generateInputGroups(cache)
        #Build a transformer an run it on the data
        transformator = TransformerBuilder(self.params.transformators,cache)
        trajectories = transformator.generate(trajectories)
        return [trajectories]
