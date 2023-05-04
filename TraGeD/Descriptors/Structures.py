from Database.DBConnector  import * 
from Structures.DB_Structures import *
from Common.Functions  import * 

#OBJECTS #####################################################################
#We will redefine trajectories-> split them to the blocks and generate features for each block.
class SemanticTrajectory:
    def __init__(self,trajId,detections,blockGenerator):
        self.detections = detections
        self.id = trajId
        self.blocks = blockGenerator.splitToBlocks(detections)
        self.generatedFeatures = set()
        self.generatedGrouping = []
        
    def addGeneratedFeature(self,featurename):
        self.generatedFeatures.add(featurename) 
        
    def generate(self,feature,displayGraph=False):
        feature.defineFeature(blocks = self.blocks,displayGraph=displayGraph)
        self.generatedFeatures.add(feature.featureName())   
    
    def setGrouping(self,groupingName,mapping):
        self.generatedGrouping.append((groupingName,mapping)) 
            
    
    def visualizeTrajectory(self,visualtization):
        for feature in self.generatedFeatures:
            visualtization.insertBlocks(self.blocks,feature)
            
    def visualizeTrajectoryMapping(self,visualtization):
        mapping = {key:self.blocks[key] for key in range(len(self.blocks))}
        print("Trajectory features, traj:",self.id)
        print("code",str([feature for feature in self.generatedFeatures]))   
        for k,item in mapping.items():
            print(k,[str(getattr(item,feature)) for feature in self.generatedFeatures])
        print("DESCRIPTION")
        for groupingName,groups in self.generatedGrouping:
            print(groupingName)
            for group in groups: 
                print(group.value,[self.blocks.index(bloc) for bloc in group.blocks])    
               
        visualtization.insertMapping(mapping)
         
         
    def storeToDatabase(self,generation,camera,model):
        connector = SingletonConnector.getInstance()
        #OVER ALL BLOCKS:
        block_ids ={}
        mapping = {key:self.blocks[key] for key in range(len(self.blocks))}
        for k,item in mapping.items():
            query = """
            INSERT INTO BLOCK 
            (TRAJECTORY, BLOCK_ORDER, GENERATION, ANGLE, SPEED)
            VALUES 
            (%s, %s, %s, %s ,%s) RETURNING ID"""%(self.id,k,generation,item.direction,item.speedPerShape) #CHANGE! getattr(item,feature)           
            cursor = connector.getCursor()
            cursor.execute(query)
            block_id = cursor.fetchone()[0]
            block_ids[item] = block_id #Connect block with id in DB
             
            blocks = ', '.join(["(%s,%s,\'%s\')"%(block_id,id,source) for id,source in item.getDetectionsSource()])
            query = "INSERT INTO BLOCK_DETECTION (BLOCK,DETECTION,SOURCE_TABLE) VALUES %s" % (blocks)
            cursor.execute(query)
            connector.commit()
            #######################         
        order = 0
        for groupingName,groups in self.generatedGrouping:
            for group in groups: 
                query = """
                INSERT INTO DESCRIPTOR 
                (TRAJECTORY, BLOCK_ORDER, GENERATION, PROPERTY, VALUE)
                VALUES 
                (%s, %s, %s, \'%s\' ,\'%s\') RETURNING ID"""%(self.id,order,generation,groupingName[:9],str(group.value.name)) #CHANGE! getattr(item,feature)           
                order+=1
                cursor = connector.getCursor()
                cursor.execute(query)
                block_id = cursor.fetchone()[0]
                block_ids[k] = block_id #Connect block with id in DB
                
                blocks = ', '.join(["(%s,%s)"%(block_id,block_ids[block]) for block in group.blocks])
                query = "INSERT INTO BLOCK_DESCRIPTOR (DESCRIPTOR,BLOCK) VALUES %s" % (blocks)
                cursor.execute(query)
                connector.commit()
                           
        
class Block:
    def __init__(self,start,end):
        self.detections = []
        self.start = start
        self.end = end
        
    def add(self,detection):
        self.detections.append(detection)
        
    def getDetectionsSource(self):
        return [(det.id, det.source) for det in self.detections]
            
    
    def remove(self,detection):
        self.detections.remove(detection)
    
    def addAll(self,detections):
        self.detections.extend(detections)
    
    def setBorders(self):
        self.detections = sorted(self.detections,key= lambda d: d.timestamp)
        self.start = self.detections[0]
        self.end = self.detections[-1]
 