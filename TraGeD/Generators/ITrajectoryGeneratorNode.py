from Generators.IGroupsGenerators import *
from Common.Functions import *

class ITrajectoryGeneratorNode(IGroupsGeneratorNode):

    def generateInputGroups(self, cache)->list:
        """Evaluate sub generator"""
        result = [self.builder.generateTrajectories(traj,cache) for traj in self.params.trajectories]
        return flatten(result)
        


