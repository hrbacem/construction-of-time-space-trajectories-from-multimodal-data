from distutils.dir_util import create_tree
from os import times
from re import sub
from datetime import  timedelta

from Database.DBConnector  import * 
from Structures.DB_Structures import *
from Common.Functions  import * 
from Descriptors.Structures import *


# DEFINE BLOCKS#############################################################
# DefineBlock define a way how to split detections from the trajectory 
class DefineBlock(object):
    
    def splitToBlocks(self, detections):
        pass
  
class SimplifiedBlocks(DefineBlock):
    
    def generateBlocks(self,borders,detections):
        det_index = 0
        blocks = []
        
        for i in range(1,len(borders)):
            start = borders[i-1]
            end = borders[i]
            newBlock = Block(start, end)
            while(start!=(detections[det_index].center_point_rounded)):
                det_index+=1
            
            while(end!=(detections[det_index].center_point_rounded)):
                newBlock.add(detections[det_index])
                det_index+=1           
            newBlock.setBorders()  
            blocks.append(newBlock) 
        merged = []
        while(len(blocks)>1):
            bl = blocks.pop(0)
            if len(bl.detections)<=1:
                blocks[0].addAll(bl.detections)
                blocks[0].setBorders()
            else:
                merged.append(bl) 
        if(len(blocks)>0):
            bl = blocks.pop(0)
            if len(bl.detections)<=1:
                merged[-1].addAll(bl.detections)
                merged[-1].setBorders()
            else:
                merged.append(bl) 
            
        return merged
    
    def splitToBlocks(self, detections):
        points = [(int(det.center_x),int(det.center_y)) for det in detections]
        smoothening = min(max(1,len(points)/10),20) #FOR NAW< BMY LOG ? 
        # smoothening = 15 #min(max(1,len(points)/20),20)
        if(len(points)>1):
            shape = LineString(points)
        else:
            shape = Point(points[0])
        shape = shape.simplify(smoothening)
        points = shape.coords
        blocks = self.generateBlocks(points,detections)
        return blocks
   
class FixSizeBlocks(DefineBlock):
    
    def __init__(self,size) -> None:
        super().__init__()
        self.size = size
        
    def splitToBlocks(self, detections):
        bl = split(detections, self.size)
        if(len(bl[-1])<=1):
            bl[-2].extend(bl[-1])
            bl.remove(bl[-1])
        blocks = []
        for b in bl:
            detections = sorted(b,key= lambda d: d.timestamp)
            block = Block(detections[0],detections[-1])
            block.addAll(detections)
            blocks.append(block)
        return blocks

class FixTimeBlocks(DefineBlock):
    
    def __init__(self,miliseconds,smallestPossibleBlock=4) -> None:
        super().__init__()
        self.miliseconds = miliseconds
        self.smallestPossibleBlock = smallestPossibleBlock
       
    def mergeToNearest(self,blocks):
        current = 0
        while current<len(blocks):
            if(len(blocks[current])<self.smallestPossibleBlock):
                #first and the last block
                if(current==0):
                    rm = blocks.pop(0)
                    blocks[0].extend(rm)
                    continue
      
                if(current==len(blocks)-1):
                    rm = blocks.pop(-1)
                    blocks[-1].extend(rm)
                    continue
                prev = blocks[current-1][-1].timestamp
                next = blocks[current+1][0].timestamp
                prev_time = blocks[current][0].timestamp - prev
                next_time = next - blocks[current][-1].timestamp
                
                if(prev_time<next_time):
                    rm = blocks.pop(current)
                    blocks[current-1].extend(rm)
                else:
                    rm = blocks.pop(current)
                    blocks[current].extend(rm)
            else:
                current += 1 
        return blocks
         
    def splitToTimeBlocks(self,detections):

        detections = sorted(detections,key= lambda d: d.timestamp)
        pivot = detections[0].timestamp
        delta = timedelta(milliseconds=self.miliseconds)
        blocks = []
        current_block = []
        for i in range(len(detections)):
            if pivot + delta >= detections[i].timestamp:
                current_block.append(detections[i])
            else:
                pivot = detections[i].timestamp
                blocks.append(current_block)
                current_block = [detections[i]]
        blocks.append(current_block)      

        if(self.smallestPossibleBlock):
            blocks = self.mergeToNearest(blocks)

        return blocks
                 
    
    def splitToBlocks(self, detections):
        splitToTime = self.splitToTimeBlocks(detections)
        blocks = []
        for b in splitToTime:
            detections = sorted(b,key= lambda d: d.timestamp)
            block = Block(detections[0],detections[-1])
            block.addAll(detections)
            blocks.append(block)
        return blocks


