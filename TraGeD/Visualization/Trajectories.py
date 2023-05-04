from PIL import Image

class Trajectories:
    
    @staticmethod
    def createAndSaveTrajectory(centroids,shape,target):
        emptyImage = Image.new('RGB', (shape[0],shape[1]))
        for cen in centroids :  
            emptyImage.putpixel([int(cen[0]),int(cen[1])],(255,255,255))
        emptyImage.save(target)
        