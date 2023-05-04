from distutils.dir_util import create_tree
from os import times
from re import sub
import cv2
import numpy as np
from itertools import combinations
from datetime import datetime, timedelta

from Database.DBConnector  import * 
from Structures.DB_Structures import *
from Common.Functions  import * 

from shapely.geometry import Point
from shapely.geometry.polygon import Polygon
from shapely.geometry import LineString

from enum import Enum
#graphs  
import matplotlib.pyplot as plt
import numpy as np

class GroupedBlocks:
    def __init__(self,value):
        self.value = value
        self.blocks = []
        
    def belong(self,value):
        return self.value == value
    
    def add_block(self,block):
        self.blocks.append(block)
            
        

#FEATURES###################################################################       
class Feature(object):

    def featureName(self):
        raise Exception("The feature name has to be defined.")
    
    def className(self):
        raise Exception("The class name has to be defined.")

    def defineFeature(self, detections,displayGraph=False):
        raise Exception("The feature it self has to be defined.")
 
    def displayGraph(self,valueX,valueY,title="FEATURE",axisX="X",axisY="Y"):
        plt.title(title)
        plt.xlabel(axisX)
        plt.ylabel(axisY)
        plt.plot(valueX, valueY)
        plt.show()
    
    def compareValues(self,first,second):
        if(not first or not second):
            return 0
        first = getattr(first, self.featureName()) 
        second = getattr(second, self.featureName())
        return(second - first)
     
    def classifyBlockTriplet(self,block,first_block,first,second_block,second):
        raise Exception("The feature it self has to be defined.")
    
    class Source(Enum):
        Data = 0
        Filled = 1
    
    # Return block, and its members
    def classifyBlocks(self,values):
        classified = []
        for (block,(first_bloc,first),(second_bloc,second)) in values:
            if(not block):
                continue # skip filled data - None
            
            src = Feature.Source.Data 
            if not first or not second:
                src = Feature.Source.Filled

            classified.append((block,self.classifyBlockTriplet(block,first_bloc,first,second_bloc,second),src))
        return classified
    
    def groupBlocks(self,blocks):
        grouped = []
        last = None
        for block,value,source in blocks:
            if not last or not last.belong(value):
                last = GroupedBlocks(value)
                grouped.append(last)
            
            last.add_block(block) 
        return grouped  
    
    def makeSubBlocks(self,trajectory):
        blocks = trajectory.blocks
        values = [(second,(first,self.compareValues(first,second)),(second,self.compareValues(second,third))) for first,second,third in zip([None]+blocks,blocks,blocks[1::]+[None])]
        #group data to blocks
        blocks = self.classifyBlocks(values)
        [setattr(b, self.className(), val) for b,*val in blocks]
        trajectory.addGeneratedFeature(self.className())
        grouped = self.groupBlocks(blocks)
        trajectory.setGrouping(self.className(),grouped)
            
class SpeedFeature(Feature):
    
    def featureName(self):
        return "speed"
    
    def distance(self,det1,det2):
        x = det1.center_x - det2.center_x
        y = det1.center_y - det2.center_y
        _distance = math.sqrt(x**2+y**2) 
        return _distance
    
    def time(self,det1,det2):
        _time = abs(det1.timestamp - det2.timestamp).total_seconds()
        return _time
    
    def AVGSpeed(self,block):
        if len(block)<=1:
            avg_speed = 0
        else:
            subdetections = sorted(block,key= lambda d: d.timestamp)
            det_first = subdetections[0] 
            det_last = subdetections[-1]
            speed_main = self.distance(det_first, det_last)/self.time(det_first,det_last)
            if(len(subdetections)>2):
                det_middle = subdetections[int(len(subdetections)/2)]
                speed_start = self.distance(det_first, det_middle)/self.time(det_first,det_middle)
                speed_end = self.distance(det_middle, det_last)/self.time(det_middle,det_last)
                avg_speed = (speed_main+speed_start+speed_end)/3
            else:
                avg_speed = speed_main
            return avg_speed
            
    def defineFeature(self,blocks = None, displayGraph=False):
        timestamps = []
        speeds = [] 
        for measureBlock in blocks:
            block = measureBlock.detections
            #COUNT THE AVG SPEED 
            avg_speed = self.AVGSpeed(block)
            # MAKE DATA FOR GRAPH
            timestamps.append(block[0].timestamp)
            speeds.append(avg_speed)
            #SET VALUE TO BLOCK
            setattr(measureBlock, self.featureName(), avg_speed)
        
        if(displayGraph):
            self.displayGraph(timestamps,speeds,"SPEED","timestamps","speed")
            
        return blocks
              
class ShapeFeature(Feature):
    def featureName(self):
        return "shape"
    
    def AVGShape(self,block):
        widths = []
        heights = []
        for detection in block:
            widths.append(detection.width)
            heights.append(detection.height)
        width = sum(widths)/len(widths)
        height = sum(heights)/len(heights)            
        return (width,height)
    
    def defineFeature(self, blocks = None, displayGraph=False):
        timestamps = []
        speeds = [] 
        for measureBlock in blocks:
            block = measureBlock.detections
            #COUNT THE AVG SPEED 
            avg_shape= self.AVGShape(block)
            # MAKE DATA FOR GRAPH
            timestamps.append(block[0].timestamp)
            volume = avg_shape[0]*avg_shape[1]
            speeds.append(volume)
            #SET VALUE TO BLOCK
            setattr(measureBlock, self.featureName(), avg_shape)
        
        if(displayGraph):
            self.displayGraph(timestamps,speeds,"SHAPE","timestamps","volume")
            
        return blocks

#################################################################
"""
Basic arithmetic 
"""
def dotproduct(v1, v2):
    return sum((a*b) for a, b in zip(v1, v2))

def length(v):
    return math.sqrt(dotproduct(v, v))

def angle(v1, v2):
    leng = (length(v1) * length(v2))
    if leng == 0 :
        return 0 # Not Moving object have the same angle
    val = dotproduct(v1, v2) / leng
    val = min(1,val) #REMOVE VAL >1
    val = max(-1,val) #REMOVE VAL < -1
    return math.acos(val)

def toDegrees(angle):
    return angle*(360/(2*math.pi))   

class DirectionFeature(Feature):
    
    def featureName(self):
        return "direction"
    
    def directionChunks(self,detections):
        """
            0|
        270__|__90
             |
             |180
        """
        vx2 = detections[-1].center_x - detections[0].center_x 
        vy2 = detections[-1].center_y - detections[0].center_y 
        vec1 = [0,-1]
        vec2 = [vx2,vy2]
        ang = toDegrees(angle(vec1,vec2))
        vec1 = [1,0]
        ang2 = toDegrees(angle(vec1,vec2))
        if(ang2>90): # TRANSFORM TO TYPE AS UPPER
            ang = 360 -ang
        return ang
        
    def getDirection(self,block):
        if len(block)<=1:
                raise Exception("There hast o be >1 detections")
        subdetections = sorted(block,key= lambda d: d.timestamp)
        det_first = subdetections[0] 
        det_last = subdetections[-1]
        direction_main = self.directionChunks([det_first, det_last])
        avg_direction= direction_main
        return avg_direction
    
    def defineFeature(self,blocks = None,displayGraph=False):
        timestamps = []
        angles = [] 
        for measureBlock in blocks:
            block = measureBlock.detections
            avg_direction = self.getDirection(block)          
            timestamps.append(block[0].timestamp)
            angles.append(avg_direction)
            measureBlock.direction = avg_direction
               
        if(displayGraph):
            self.displayGraph(timestamps,angles,"DIRECTION","timestamps","angle")
            
        return blocks
    
    def compareValues(self,first,second):
        if(not first or not second):
            return 0
        first = getattr(first, self.featureName()) 
        if(first>180):
            first = first-360 
        second = getattr(second, self.featureName())
        if(second>180):
            second = second-360
        return(second - first)
    
    class Direction(Enum):
        SharpLeft = 0
        Left = 1
        Straight = 2
        Right = 3
        SharpRight = 4
        NotMoving = 5
        
    class Angle(Enum):
        Less_15 = 15
        Less_30 = 30
        Less_45 = 45
        Less_90 = 90
        Less_180 = 180
        
        
    def className(self):
        return "DirectionClassification" 
        
    def classifyBlockTriplet(self,block,first_block,first,second_block,second):
        sum_up = first + second
        direction = DirectionFeature.Direction.Straight
        boundary = 15
        sharp_boundary = 90
        
        
        if(sum_up > boundary):
            direction = DirectionFeature.Direction.Right
            
        if( sum_up > sharp_boundary):
            direction = DirectionFeature.Direction.Right
            
        if(sum_up < -boundary):
            direction = DirectionFeature.Direction.Left 
            
        if(sum_up < -sharp_boundary):
            direction = DirectionFeature.Direction.Left 
            
        #STANDING OBJECT 
        speed_val = block.speedPerShape
        if(speed_val <= SpeedSizedFeature.Action.Stand.value):
            direction = DirectionFeature.Direction.NotMoving
        
        angle = DirectionFeature.Angle.Less_180
        
        for v in DirectionFeature.Angle:
            if(sum_up<v.value):
                angle = v
                break
        
        return (direction)#,angle)
     
class SpeedSizedFeature(SpeedFeature,ShapeFeature):
    
    def featureName(self):
        return "speedPerShape"
    
    def defineFeature(self, blocks, displayGraph=False):
        timestamps = []
        speeds = [] 
        for measureBlock in blocks:
            block = measureBlock.detections
            #COUNT THE AVG SPEED AND SHAPE
            avg_speed = self.AVGSpeed(block)
            w,h = self.AVGShape(block)
            size = max(w,h)
            avg_speed = avg_speed/size
            # MAKE DATA FOR GRAPH
            timestamps.append(block[0].timestamp)
            speeds.append(avg_speed)
            #SET VALUE TO BLOCK
            setattr(measureBlock, self.featureName(), avg_speed)
        
        if(displayGraph):
            self.displayGraph(timestamps,speeds,"SPEED","timestamps","speed")
            
        return blocks
    
    class SpeedChange(Enum):
        Deceleration = 1
        Same = 2
        Acceleration = 3
        
    class Speed(Enum):
        Less_005 = 0.05
        Less_02 = 0.2
        Less_04 = 0.4
        Less_06 = 0.6
        Less_08 = 0.8
        Less_10 = 1.0
        
        
    class Action(Enum):
        Stand = 0.05
        Walk = 1 # object size is height ~ 1.7m ~speed is 6km/h
        Run = 2 
        Sprint = 10
        
        
    def className(self):
        return "SpeedClassification"
        
    def classifyBlockTriplet(self,block,first_block,first,second_block,second):
        sum_up = first + second
        speed_change = SpeedSizedFeature.SpeedChange.Same
        boundary = 0.1
        
        if(sum_up > boundary):
            speed_change = SpeedSizedFeature.SpeedChange.Deceleration
            
        if(sum_up < -boundary):
            speed_change = SpeedSizedFeature.SpeedChange.Acceleration
            
        #CURRENTLY DESABLED
        speed_change = SpeedSizedFeature.SpeedChange.Same
        
        
        speed = SpeedSizedFeature.Speed.Less_005
        speed_val = block.speedPerShape
        for v in SpeedSizedFeature.Speed:
            if(speed_val<v.value):
                speed = v
                break
        
        action =  SpeedSizedFeature.Action.Stand

        if(speed_val > SpeedSizedFeature.Action.Stand.value):
            action = SpeedSizedFeature.Action.Walk
            
        if(speed_val > SpeedSizedFeature.Action.Walk.value):
            action = SpeedSizedFeature.Action.Run
        
        
        return (action)#,speed)
       
class MovementFeature(DirectionFeature,SpeedSizedFeature):
    
    def featureName(self):
        return "typeOfMovement"
    
    def __init__(self):
        self.directionOperations = {
            "straight":lambda x:abs(x)<30,
            "left":lambda x:x<90,
            "sharp left":lambda x:x<180,
            "right":lambda x:x<360 and x > 270,
            "sharp right":lambda x:x<270 and x > 180,
            "undefined":lambda x:True
        }
        
        self.speedOperations = {
            # speed, directionDelta
            "acceleration":lambda x:x>0.2,
            "slowdown":lambda x:x<-0.2,
            "uniform":lambda x:True
        }
        
        self.speedTypes = {
            # speed, directionDelta
            "standing ":lambda x:x<0.1,
            "slow":lambda x:x<0.5,
            "fast":lambda x:x>1.5,
            "normal":lambda x:True
        }
        
    def classifyMovement(self,current_direction,direction_delta,current_speed,speed_delta):
        
        for key,conditions in self.directionOperations.items():
            if (conditions(direction_delta)) :
                directionOperations = key
                break
            
        for key,conditions in self.speedOperations.items():
            if (conditions(speed_delta)) :
                speedOperations = key
                break
            
        for key,conditions in self.speedTypes.items():
            if (conditions(current_speed)) :
                speedTypes = key
                break
        return (directionOperations,"speedOperations",speedTypes)
                
    def generateSpeed(self,blocks):
        try:
            speedFeature = self.speedFeature
        except:
            self.speedFeature = SpeedSizedFeature()
            speedFeature = self.speedFeature
        speedFeature.defineFeature(blocks)
        
    def generateDirections(self,blocks):
        try:
            directionFeature = self.directionFeature
        except:
            self.directionFeature = DirectionFeature()
            directionFeature = self.directionFeature
        directionFeature.defineFeature(blocks)
           
    def getDirection(self,block,blocks):  
        try:
            direction = block.direction
        except:
            self.generateDirections(blocks)
        direction = block.direction
        return direction
    
    def getSpeed(self,block,blocks):  
        try:
            speedPerShape = block.speedPerShape
        except:
            self.generateSpeed(blocks)
        speedPerShape = block.speedPerShape
        return speedPerShape
    
    def getSpeedSizedFeature(self,block):
        avg_speed = self.AVGSpeed(block)
        w,h = self.AVGShape(block)
        diagonal = math.sqrt(w*w+h*h)
        avg_speed = avg_speed/diagonal
        return avg_speed
    
    def countInternalFeatures(self,block):
        detections = block.detections
        half = int(len(detections)/2)
        firstBlock = detections[:half]
        secondBlock = detections[half:]
        
        first_direction = self.directionChunks(firstBlock)
        second_direction = self.directionChunks(secondBlock)
        
        first_speed = self.getSpeedSizedFeature(firstBlock)
        second_speed = self.getSpeedSizedFeature(secondBlock)
        
        print("INNER",first_direction,second_direction,first_speed,second_speed)
        return (second_direction-first_direction,second_speed-first_speed)
    
    def defineFeature(self, blocks, displayGraph=False):
        
        timestamps = []
        speeds = []
        directions = []
        for i in range(len(blocks)):
            
            first = blocks[i]

            delta_internalDirection, delta_internalSpeed = self.countInternalFeatures(first)
            first_speed = self.getSpeed(first,blocks)
            first_direction = self.getDirection(first,blocks)
            central = self.classifyMovement(first_direction,delta_internalDirection,first_speed,delta_internalSpeed)
            
            if(i+1<len(blocks)):
                second = blocks[i+1]
                second_speed = self.getSpeed(second,blocks)
                second_direction = self.getDirection(second,blocks)
                delta_speed = second_speed - first_speed
                delta_direction = second_direction - first_direction
                end = self.classifyMovement(first_direction,delta_direction,first_speed, delta_speed)
                
                timestamps.append(first.detections[0].timestamp)
                speeds.append(delta_speed)
                directions.append(delta_direction)
            else:
                end = "undefined"
            movement = (central,end)
            setattr(first, self.featureName(), movement)
            
        #if(displayGraph):
            #self.displayGraph(timestamps,speeds,"SPEED","timestamps","speed")
            #self.displayGraph(timestamps,directions,"DIRECTION","timestamps","direction")
            #self.displayGraph(timestamps,movement,"MOVEMENT","timestamps","move")
        return blocks
     
class DistanceFeature(Feature):
    pass      
    
class Visualization:
    def __init__(self,source):
        self.image = cv2.imread(source)
        
    def insertPoints(self,points,color= (255, 0, 0)):
        for p in points:
            self.image = cv2.circle(self.image, self.max(p), radius=1, color=color, thickness=3)
            
    def insertLines(self,points,color = (0, 255, 255)):
        for tuple in points:
            cv2.line(self.image,self.max(tuple[0]),self.max(tuple[1]),color,2)

    def show(self,name='image'):
        scaled = cv2.resize(self.image, (1920, 1080))    
        #scaled = cv2.resize(self.image, (400, 270))    
        cv2.imshow( name,scaled)
        cv2.waitKey(0)
    
    def max(self,v):
        return (int(self.maxWidth(v[0])),int(self.maxHeight(v[1])))
 
    def maxWidth(self,value):
        return value
            
    def maxHeight(self,value):
        return value
    
    def insertText(self,point,text,color = (255, 0, 0)):
        font = cv2.FONT_HERSHEY_SIMPLEX
        fontScale = 1
        thickness = 1
        self.image = cv2.putText(self.image, str(text), self.max(point), font, fontScale, color, thickness, cv2.LINE_AA)

    def formate(self, values):
        try:
            if(isinstance(values, list) or isinstance(values, tuple)):
                try:
                    return str([str(round(i,2)) for i in values])
                except:
                    return str([str(i) for i in values])
            else:
                return str(round(values,2))
        except:
            return str(values)    

    def insertMapping(self,mapping):
        for code,block in mapping.items():
            color = (randomInt(0,255),randomInt(0,255),randomInt(0,255))
            self.insertPoints([d.center_point for d in block.detections],color)
            try:               
                self.insertText(tuple(map(int,block.detections[int(len(block.detections)/4)].center_point)),code,color)
            except:
                None
        self.show(name="MAPPING")

    def insertBlocks(self,blocks,attribute):
        for block in blocks:
            color = (randomInt(0,255),randomInt(0,255),randomInt(0,255))
            self.insertPoints([d.center_point for d in block.detections],color)
            try:
                getattr(block,attribute)
                txt_value = self.formate(getattr(block,attribute))
                
                self.insertText(tuple(map(int,block.detections[int(len(block.detections)/4)].center_point)),txt_value,color)
            except:
                None
        self.show(name=attribute)
                
