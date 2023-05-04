from PIL import Image

class Gifs:
    @staticmethod
    def createAndShowGif(imgs):
        mWidth, mHeight = Gifs.getMaxSize(imgs)
        emptyImage = Image.new('RGB', (mWidth, mHeight))
        emptyImage.show(duration=100, append_images=imgs, loop=0)
 
    @staticmethod
    def getMaxSize(imgs):
        mWidth, mHeight = 0 ,0
        for im in imgs:
            width, height = im.size
            mWidth = width if width > mWidth else mWidth
            mHeight = height if height > mHeight else mHeight
        return mWidth, mHeight
    
    @staticmethod
    def createAndSaveGif(imgs,target):
        mWidth, mHeight = Gifs.getMaxSize(imgs)
        emptyImage = Image.new('RGB', (mWidth, mHeight))
        emptyImage.save(target, save_all=True, duration=250, append_images=imgs, loop=0)