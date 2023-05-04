
#METHODS TO GET PARAMETERS
def _isSelfVariableSet(properties,selfName,variable):
    if(selfName in properties):
        properties = properties[selfName]
        return (variable in properties)
    return False

def _isVariableSet(properties,variable):
    return (variable in properties)

def _getSelfVariable(properties,selfName,variable,default=None):
    value = default
    if(selfName in properties):
        properties = properties[selfName]
        if(variable in properties):
            value = properties[variable]
    return value

def _getMandatoryVariable(properties,selfName,variable):
    if(variable in properties):
        return properties[variable] 
    error("Missing mandatory variable %s in %s element"%(variable,selfName))

def _getVariable(properties,variable,default=None):
    description = default
    if(variable in properties):
        description = properties[variable]
    return description

#CONFIGURTION PROPERTIES:
class METADATA:
    _name = "metadata"
    _options = "options"
    _generator = "generator"
    _description = "description"

    def __init__(self,config):
        """
        Get configuration properties.
            
        generator : str, optional
            The name of the configuration. Information for the users.
            
        description : str, optional
            The description of the configuration. Information for the users.         
        """
        self.generator = _getSelfVariable(config,self._name,self._generator,"UNSET") 
        self.description = _getSelfVariable(config,self._name,self._description,"UNSET") 

class FRAMES:
    _name = "loadFrames"
    _numberOfFrames = "frames"
    _skipOfFrames = "skip"
    _framesPerSecond = "perSecond"
    _supportedClasses = "classes"

    def __init__(self,config):
        """
        Get configuration properties.
            
        numberOfFrames : int, optional
            The count of frames to be loaded. Default value is -1. If -1, load all frames from the database.
            
        skipOfFrames : int, optional
            The count of frames to be skipped. Default value is 0.  
            
        framesPerSecond : int, optional
            The description of the configuration. Information for the users. 
            
        supportedClasses : [str], optional
            The list of classes, that should be loaded and proccesd. Default is None. If None procees all classes. 
            
        loadAndMerge : LOAD_MERGE, optional
            The dictionary with LOAD_MERGE data.         
        """
        self.numberOfFrames = _getSelfVariable(config,self._name,self._numberOfFrames,-1)
        self.skipOfFrames = _getSelfVariable(config,self._name,self._skipOfFrames,0)
        self.framesPerSecond = _getSelfVariable(config,self._name,self._framesPerSecond,-1)
        self.supportedClasses = _getSelfVariable(config,self._name,self._supportedClasses)
        self.loadAndMerge = None
        if(_isSelfVariableSet(config,FRAMES._name,FRAMES.LOAD_MERGE._name)):
            self.loadAndMerge = FRAMES.LOAD_MERGE(config[self._name])

    class LOAD_MERGE:
        _name = "loadAndMerge" 
        _concatSize = "concatSize"
        _maximalNumberOfFramesToLoad = "maxLoad"
        _connector = "connector"
        _overlap = "overlap"

        def __init__(self,config):
            self.concatSize = _getSelfVariable(config,self._name,self._concatSize)
            self.maximalNumberOfFramesToLoad = _getSelfVariable(config,self._name,self._maximalNumberOfFramesToLoad)
            self.connector = _getSelfVariable(config,self._name,self._connector)
            self.overlap = _getSelfVariable(config,self._name,self._overlap,0)
    
class LEAF:
    def __init__(self,config):
        pass

class NODE(LEAF):
    _trajectories = "trajectories" 
    
    def __init__(self,config):
        """
        Get configuration properties.
            
        trajectories : [LEAF], mandatory
            The list of sub-generators.                     
        """
        LEAF.__init__(self,config)
        self.trajectories = _getMandatoryVariable(config,self._name,self._trajectories)

class COMPARATOR:
    _name = "comparator"
    def __init__(self,config):
        """
        Get configuration properties.
            
        name : str, mandatory
            The name of comparator. Should be a string with class name of conparator.
        
        params : dict, optional
            The dictionary of parameters for comparator. See PARAMETERS.                    
        """
        self.name = _getMandatoryVariable(config,self._name,self._name)
        self.params = _getVariable(config,PARAMETERS.name,None)

class  CLASSIFY:
    _name = "classifier"
    def __init__(self,config):
        """
        Get configuration properties.
            
        name : str, mandatory
            The name of classifier. Should be a string with class name of classifier.
        
        params : dict, optional
            The dictionary of parameters for classifier. See PARAMETERS.                    
        """
        self.name = _getMandatoryVariable(config,self._name,self._name)
        self.params = _getVariable(config,PARAMETERS.name,None)

class COMPARE:
    _comparators = "comparators"
    _classify = "classify"
    def __init__(self,config):
        """
        Get configuration properties.
            
        comparators : [COMPARATOR], mandatory
            The list of comparators, to use to compare objects.
            
        classify : CLASSIFY, mandatory
            The classifier to use to classify objects.
                                 
        """
        
        comparators = _getMandatoryVariable(config,self._name,self._comparators)
        self.comparators = [COMPARATOR(c) for c in comparators]
        classifyConfig = _getMandatoryVariable(config,self._name,self._classify)
        self.classify = CLASSIFY(classifyConfig)

class TRANSFORMATOR:
    _name = "transformator"
    name = "transformator"
    
    def __init__(self,config):
        """
        Get configuration properties.
            
        name : str, mandatory
            The name of Transformator. Should be a string with class name of Transformator.
        
        params : dict, optional
            The dictionary of parameters for transformator. See PARAMETERS.                    
        """
        self.name = _getMandatoryVariable(config,self._name,self._name)
        self.params = _getVariable(config,PARAMETERS.name,None)

class TRANSFORM:
    _transformators = "transformators"

    def __init__(self,config):
        """
        Get configuration properties.
            
        transformators : [TRANSFORMATOR], mandatory
            The list of transformators, to use to transform trajectories.
        """
        
        transformators = _getMandatoryVariable(config,self._name,self._transformators)
        self.transformators = [TRANSFORMATOR(trans) for trans in transformators]    
       
class TRAJECTORIES(NODE,COMPARE):
    _name = "TrajectoriesToTrajectories"
    
    def getname():
        return TRAJECTORIES._name
    
    def __init__(self,conf):
        """
        Get configuration properties.
        
        splitByChunks : SplitByChunks, optional
            The method to split data, before processing. See SplitByChunks.
            
        splitByGrid : SplitByGrid, optional
            The method to split data, before processing. See SplitByGrid.
        """
        NODE.__init__(self,conf)
        COMPARE.__init__(self,conf)

        self.splitByChunks = None
        if(_isVariableSet(conf,TRAJECTORIES.SplitByChunks._name)):
            self.splitByChunks = TRAJECTORIES.SplitByChunks(conf)

        self.splitByGrid = None
        if(_isVariableSet(conf,TRAJECTORIES.SplitByGrid._name)):
            self.splitByGrid = TRAJECTORIES.SplitByGrid(conf)

    class SplitByChunks:
        _name = "splitByChunks"
        _chunkSize = "chunkSize"
        _connectSize = "connectSize"
        _depth = "depth"
        _overlap = "overlap"

        def __init__(self,conf):
            """
            Get configuration properties.
            
            chunkSize : int, optional
                Count of frames to be in one chunk. Default is 100.
                
            connectSize : int, optional
                How manyframes to connect in one during processing. Default is 5.
                
            depth : int, optional
                How many times reran the computation, default is 1..
                
            overlap : int, optional
                Overlap between the chunks we are connecting. Default is 0.
            """
            
            conf = conf[self._name]
            self.chunkSize = _getVariable(conf,self._chunkSize,100)
            self.connectSize = _getVariable(conf,self._connectSize,5)
            self.depth = _getVariable(conf,self._depth,1)
            self.overlap = _getVariable(conf,self._overlap,0)

    class SplitByGrid:
        _name = "splitByGrid"
        _numberOfGridParts = "numberOfGridParts"
        _windowsSize = "windowsSize"
        def __init__(self,conf):
            """
            Get configuration properties.
            
            numberOfGridParts : int, mandatory
                The number of parts into which the images are divided.
                
            windowsSize : int, optional
                Size of the neighborhood to compare with. . Default is 2.
            """
            
            conf = conf[self._name]
            self.numberOfGridParts = _getMandatoryVariable(conf,self._name,self._numberOfGridParts)
            self.windowsSize = _getSelfVariable(conf,self._name,self._windowsSize,2)
    
class GENERATING(NODE,TRANSFORM):
    _name = "TrajectoryTransformer"
    
    def getname():
        return GENERATING._name

    def __init__(self,conf):
        NODE.__init__(self,conf)
        TRANSFORM.__init__(self,conf)
        
class DETECTIONS(LEAF,COMPARE):
    _name = "DetectionsToTrajectories"
    _sizeOfChunk = "chunkSize"
    _overlap = "overlap"
    _chunkOffset = "offset"
    _framesPerSecond = "framesPerSecond"
    _numberOfGridParts = "numberOfGridParts"
    
    def getname():
        return DETECTIONS._name

    def __init__(self,conf):
        """
        Get configuration properties.
            
        sizeOfChunk : int, optional
            Count of frames to be in one chunk. Default is None.
            
        overlap : int, optional
            Overlap between the chunks we are connecting. Default is 1.
            
        chunkOffset : int, optional
            Then offset between chunks. Default is None.
            
        framesPerSecond : int, optional
            How many frames load per second. If -1 load them all. Default is -1.
            
        numberOfGridParts : int, optional
            The number of parts into which the images are divided. Default is 1.
        """
        LEAF.__init__(self,conf)
        COMPARE.__init__(self,conf)
        self.sizeOfChunk = _getVariable(conf,self._sizeOfChunk)
        self.overlap = _getVariable(conf,self._overlap,1)
        self.chunkOffset =  _getVariable(conf,self._chunkOffset)
        self.framesPerSecond =  _getVariable(conf,self._framesPerSecond,-1)
        self.numberOfGridParts =  _getVariable(conf,self._numberOfGridParts,1) 
        
class REUSING(LEAF):
    _name = "TrajectoryGetter"
    _sizeOfChunk = "chunkSize"
    _overlap = "overlap"
    
    def getname():
        return REUSING._name

    def __init__(self,conf):
        """
        Get configuration properties.
            
        sizeOfChunk : int, optional
            Count of frames to be in one chunk. Default is -1.
                
        overlap : int, optional
            Overlap between the chunks. Default is 0.
        """
        
        LEAF.__init__(self,conf)
        self.sizeOfChunk = _getVariable(conf,self._sizeOfChunk,-1)
        self.overlap = _getVariable(conf,self._overlap,0)

class LOADING(LEAF):
    _name  = "LoaderFromDatabase"
    _model = "model"
    _camera = "camera"
    
    def getname():
        return LOADING._name

    def __init__(self,conf):
        """
        Get configuration properties.
            
        model : int, mandatory
            The ID of the model used to create trajectories.
                
        camera : int, mandatory
            The ID of video/camera we want to load. (Model can be used for multiple cameras/videos.)
        """
        LEAF.__init__(self,conf)
        self.model = _getMandatoryVariable(conf,self._name,self._model)
        self.camera = _getMandatoryVariable(conf,self._name,self._camera)
         
class PARAMETERS:
    name = "params"
    threshold = "threshold"
    minimalProbability = "minProb"
    tolerance = "tolerance"
    maxAngle = "maxAngle"
    maximalDifference = "maxDiff"
    penalization = "penalization"
    timems = "time"
    times = "times"
    crop = "crop"
    minValueForHistogram = "minV"
    pickImgs = "pick"
    numberOfImgs = "size"
    maximalDistance ="maxDis"
    minimalNumberOfDetections = "minNumOfDet"
    cropList="cropList"

    classify = "classify"
    comparators = "comparators"
    gridSize = "gridSize"
    borderSize = "borderSize"
    excludedArea = "excludedArea"

    sizeOfPrediction = "predictionSize"
    bufferSize = "bufferSize"
    borders = "borders"
    
    def __init__ (self):
        """
        Get configuration properties.
        This class only hold the names and the JSON values. 
        The comparators define the real representations of the value, but here is described original purpose of the values.
        
        threshold : float, optional
            The method to split data, before processing. See SplitByChunks.
        
        minimalProbability : float, optional
            The minimal probality, that return comparator.
        
        tolerance : float, optional
            The ration value taht is still toleratent and return the 1 probability.
        
        maxAngle : int, optional
            The maximal angle between trajectorie, that is toleratent.
        
        maximalDifference : float, optional
            The maximal ratio difference to be still process.
        
        penalization : float, optional
            The probability to retun if comparator say so.
        
        timems : float, optional
            The time in seconds.
        
        times : float, optional
            How many times the baseline.
        
        crop : float, optional
            The procentual crop of the image.
        
        minValueForHistogram : float, optional
            The minimal value to used for interpolation.
        
        pickImgs : int, optional
            The method how to pick images, thatshould be used during comparison.
        
        numberOfImgs : int, optional
            The count of images to compare.
        
        maximalDistance : float, optional
            The maximal acceptable distance.
        
        minimalNumberOfDetections : int, optional
            The minimal number of detections, that trajectories should contains.
        
        cropList : [[points]], optional
            The list of different fariants of crop.
        
        classify : CLASSIFY, optional
            The classification.
        
        comparators : [COMPARATOR], optional
            The list of comparators.
        
        gridSize : int, optional
            The number of grid rows & columns.
        
        borderSize : float, optional
            The percentual part to by filter out.
        
        excludedArea : [areas], optional
            The list of areas to exclude.
        
        sizeOfPrediction : float, optional
            The size (size of object*) that to be used for creating of a connection.
        
        bufferSize : float, optional
            The size of surrouding of a line      
        """
        pass

    @staticmethod
    def tryGetParameter(obj,name,default):
        if(not hasattr(obj,name) or getattr(obj,name) == None):
            return default
        else:
            return getattr(obj,name)