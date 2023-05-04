import random
import datetime
import os
from Visualization.Gifs import *
from Visualization.Trajectories import *
import sys
import logging
import itertools


log_timmingF = True
generate_vizF = True

def getOutputLevel(x):
    options = {
        'DEBUG': logging.DEBUG,
        'INFO': logging.INFO,
        'WARNING': logging.WARNING,
        'ERROR': logging.ERROR,
        'CRITICAL': logging.CRITICAL

    }
    if(x not in options):
        return logging.DEBUG
    return options[x]

def setLogingLevel(outputLevel):
    logging.basicConfig(stream=sys.stderr, level=getOutputLevel(outputLevel))

# Text output:
def timePrint(msg, prev = None):
    """Print time message with timestamp. If exist previous timeStamp, print differece. Return timestamp."""
    #print message with timestamp
    if(not log_timmingF):
        return
    start = datetime.datetime.now()
    print(msg+" "+str(start))
    if(prev != None):
        print("DIFF: "+str(start-prev))
    return start

def dump(it, dep = 0):
    """Print out object and its atributes."""
    attrs = vars(it)
    print(', '.join("%s: %s" % item for item in attrs.items()))

def generateVizualization(fil_name,trajectories):
    
    if(not generate_vizF):
        return
    
    nm = fil_name.split(".")[0]
    nm = nm.split("/")
    gifs = "viz/gifs_"+str(nm[len(nm)-1])
    numb = 0
    while os.path.isdir(gifs+str(numb)) :
        numb = numb+1   
    gifs = gifs+str(numb)
    os.mkdir(gifs)
    index = 0 
    for traj in trajectories:
        index = index + 1 
        Gifs.createAndSaveGif(traj.getImages(),str(gifs)+"/"+str(index)+"_"+str(traj.id)+"_"+str(len(traj.getImages()))+"fs_traj.gif")

def error(txt:str):
    """Handeling errors."""
    #In the current state, we are throwing an exception,but in the future, we can change this approach.
    raise Exception(txt)

#COMMON FUNCTIONS
def randomInt(bot = 1,top = 100):
    return random.randint(bot,top)

def _returnList(maybeList):
    if isinstance(maybeList, list) :
        return maybeList
    return [maybeList]

def _containsList(lst):
    for item in lst:
        if(isinstance(item, list)):
            return True
    return False
    
def flatten(trajectories):
    if(isinstance(trajectories, list) and _containsList(trajectories)):
        return flatten([item for sublist in trajectories for item in _returnList(sublist)])
    return trajectories

def intersection(lst1, lst2):
    return set(lst1).intersection(lst2)

def split(list_, chunk_size,overlap=0):
    """Split list into list of sublists of defined size and with overlapping."""
    if(not overlap < chunk_size):
        overlap = chunk_size-1
    n = chunk_size  # group size
    m = overlap  # overlap size
    return [list_[i:i+n] for i in range(0, len(list_), n-m)]

#COMMON OBJECTS
class Cache:
    """Empty object, prepared to be used as a cache. Programmer can insert big/computed data to cache."""
    def __init__(self):
        pass



