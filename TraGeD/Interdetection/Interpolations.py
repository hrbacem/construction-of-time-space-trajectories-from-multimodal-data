from Interdetection.Structures import * 
def subtract_lists(a,b):
    return [i for i in a if i not in b]

class FillMissingDetectioGenerator(object):
    
    def __init__(self,framesMapping):
        self.framesMapping = framesMapping
        
    def generateDetections(self,trajectory):
        backGeneratedDets = self.interpolateTrajectory(trajectory)
        
        for generated in backGeneratedDets:
            generated.target_trajectory = trajectory
        trajectory.fillMissingDetectioGenerator = backGeneratedDets
        trajectory.addGeneratedDetections("fillMissingDetectioGenerator",backGeneratedDets)
    
    def interpolateTrajectory(self,trajectory):
        class_ = trajectory.getClass()
        detections = sorted(trajectory.detections,key=lambda x: x.timestamp.timestamp() * 1000)
        det_times = [d.timestamp.timestamp() * 1000 for d in detections]
        x_coords = [d.center_x for d in detections]
        y_coords = [d.center_y for d in detections]
        det_widths = [d.width for d in detections]
        det_heights = [d.height for d in detections]
        
        min_id = detections[0].frame
        max_id = detections[-1].frame
        min_time = detections[0].timestamp.timestamp() * 1000
        max_time = detections[-1].timestamp.timestamp() * 1000
        times_to_interpolate = [time.timestamp() * 1000 for frameId,time in self.framesMapping.items() if min_id < frameId < max_id ]
        times_to_interpolate = subtract_lists(times_to_interpolate, det_times)
        times_to_interpolate = [time for time in times_to_interpolate if min_time < time < max_time ] #STAY ON A SAFE SIDE -> REMOVE VALUES OUT OF RANGE FRO INTERPOLATION

        interpolateted_ids = [frameId for frameId in self.framesMapping if min_id < frameId < max_id ]
        det_ids = [d.frame for d in detections]
        interpolateted_ids = subtract_lists(interpolateted_ids, det_ids)
        import matplotlib.pyplot as plt
        import numpy as np
        
        x_interpolation = self.interpolate(det_times,x_coords)
        new_x = x_interpolation(times_to_interpolate)
        
        y_interpolation = self.interpolate(det_times,y_coords)
        new_y = y_interpolation(times_to_interpolate)
               
        width_interpolation = self.interpolate(det_times,det_widths)
        new_width = width_interpolation(times_to_interpolate)
        
        height_interpolation = self.interpolate(det_times,det_heights)
        new_height = height_interpolation(times_to_interpolate)
        
        return [Interdetection(x,y,id,frame,width,height,origin=Origin.Interpolated,class_=class_) for x,y,id,frame,width,height in zip(new_x,new_y,interpolateted_ids,times_to_interpolate,new_width,new_height)]

        
    def interpolate(self,x_axes,y_axes):
        from scipy.interpolate import interp1d
        import numpy as np
        self.interp_func = interp1d(x_axes,y_axes)
        return self.interp_func

class ExtendMissingDetectioGenerator(object):
    
    def __init__(self,framesMapping,width,height):
        self.framesMapping = framesMapping
        self.width = width
        self.height = height
    
    def generateDetections(self,trajectory,use_back_generated_detections=False):
        backGeneratedDets = self.interpolateTrajectory(trajectory,use_back_generated_detections) 
        for generated in backGeneratedDets:
            generated.target_trajectory = trajectory
        trajectory.extendMissingDetectioGenerator = backGeneratedDets
        trajectory.addGeneratedDetections("extendMissingDetectioGenerator",backGeneratedDets)     
        
    def isInPicture(self,x,y):
        if (x < 0 or y < 0):
            return False
        
        if(y > self.height  or x > self.width ):
            return False
        
        return True 
    
    def interpolateTrajectory(self,trajectory,use_back_generated_detections):
        class_ = trajectory.getClass()
        detections = trajectory.detections[::]
        det_times = [d.timestamp.timestamp() * 1000 for d in detections]
        if False and use_back_generated_detections :
            back_generated = trajectory.backGeneratedDets
            detections.extend(back_generated)
            det_times.extend([d.timestamp for d in back_generated])
            
        det_times = sorted(det_times)
        
        x_coords = [d.center_x for d in detections]
        y_coords = [d.center_y for d in detections]
        det_widths = [d.width for d in detections]
        det_heights = [d.height for d in detections]
        det_frames = [d.frame  for d in detections]
        
        min_id = detections[0].frame
        max_id = detections[-1].frame
        
        #MAKE TIMES, UNTIL object is outy of image
        #position interpolation 
        x_interpolation = self.interpolate(det_times,x_coords)
    
        y_interpolation = self.interpolate(det_times,y_coords)
        
        times_to_interpolate = []
        times_to_interpolate_before = sorted([time.timestamp() * 1000 for frameId,time in self.framesMapping.items() if frameId < min_id],reverse=True)
        times_to_interpolate_after = sorted([time.timestamp() * 1000 for frameId,time in self.framesMapping.items() if max_id < frameId])

        for i in times_to_interpolate_before:
            if not self.isInPicture(x_interpolation(i),y_interpolation(i)):
                break
            times_to_interpolate.append(i)
            
        for i in times_to_interpolate_after:
            if not self.isInPicture(x_interpolation(i),y_interpolation(i)):
                break
            times_to_interpolate.append(i)
    
        import matplotlib.pyplot as plt
        import numpy as np
        
        new_x = x_interpolation(times_to_interpolate)

        new_y = y_interpolation(times_to_interpolate)

        position_sizes = [(d.center_x,d.center_y,d.width,d.height) for d in detections]    #FIX           
        x_axes = [x[0] for x in position_sizes]
        y_axes = [x[1] for x in position_sizes]
        w_axes = [x[2] for x in position_sizes]
        h_axes = [x[3] for x in position_sizes]
        
        width_interpolation = self.interpolateD2(x_axes,y_axes,w_axes)
        new_width = width_interpolation(new_x,new_y)
        print(new_x,new_y,new_width)
        ax = plt.axes(projection='3d')
        
        #ax.plot3D(x_axes,y_axes,w_axes, 'green')
        
        ax.plot3D(new_x,new_y,new_width, 'green')
        plt.show()
        
        height_interpolation = self.interpolateD2(x_axes,y_axes,h_axes)
        new_height = height_interpolation(new_x,new_y)
        ax = plt.axes(projection='3d')
        
        rev = {time.timestamp() * 1000:frameId for frameId,time in self.framesMapping.items()}
        frames_ids = [rev[t] for t in times_to_interpolate]     
         
        possible = [Interdetection(x,y,id,frame,width,height,origin=Origin.Exterpolated,class_=class_) for x,y,id,frame,width,height in zip(new_x,new_y,frames_ids,times_to_interpolate,new_width,new_height)]

        return possible

    def interpolateD2(self,x_axes,y_axes,z_axes):        
        from scipy.interpolate import interp2d
        import matplotlib.pyplot as plt
        f = interp2d(x_axes,y_axes,z_axes, kind='cubic')#,fill_value="extrapolate") #FIX
        return f
            
    def interpolate(self,x_axes,y_axes):
        from scipy.interpolate import interp1d
        import numpy as np           
        parts = max(1,int(len(x_axes)/31))
        print(parts,len(x_axes),len(x_axes[0::parts]))
        self.interp_func = interp1d(x_axes[0::parts],y_axes[0::parts],fill_value="extrapolate")
         
        return self.interp_func
