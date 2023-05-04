from Transformers.ITransformer import *
from Common.PropertiesJSON import *

class DetectionsFilter(ITransformer):
    """Remove trajectories, having less detections than defined."""

    def setSelf(self):
        ITransformer.setSelf(self)
        self.setParameters(
            PARAMETERS.tryGetParameter(self,PARAMETERS.minimalNumberOfDetections,2)
            )

    def setParameters(self,numberOfDetections):
        self.minimalNumberOfDetections = numberOfDetections

    def generate(self,groups):
        minDet = self.minimalNumberOfDetections
        return [ obj for obj in groups if (len(obj.detections) >= minDet)]

class TimeFilter(ITransformer):
    """Remove trajectories shorter than the specified time."""

    def setSelf(self):
        ITransformer.setSelf(self)
        self.setParameters(
            PARAMETERS.tryGetParameter(self,PARAMETERS.timems,0.0)
            )

    def setParameters(self,time):
        self.minimalTime = time

    def _checkTime(self,traj):
        time = self.minimalTime
        tm = abs(traj.getEndTime()-traj.getBeginTime()).total_seconds()
        return tm >= time

    def generate(self,groups):
        return [obj for obj in groups if self._checkTime(obj)]

