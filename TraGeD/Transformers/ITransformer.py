class ITransformer:
    
    def __init__(self):
        pass

    def setParams(self,params):
        self._params = params
        for value in params:
            self.__dict__[value] = params[value]
    
    def generate(self,groups):
        return groups
    
    def setSelf(self):
        pass