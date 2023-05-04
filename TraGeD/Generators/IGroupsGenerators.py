class IGroupsGenerator:

    def __init__(self,json,builder):
        self.json = json
        self.builder = builder
        

    def getLabel(self):
        return "GROUP GENERATOR - UNLABELED"

    # The group generator
    def generateGroups(self,groups:list) -> list:
        pass

class IGroupsGeneratorNode(IGroupsGenerator):

    def getLabel(self):
        return "GROUP GENERATOR - NODE"

    def generateInputGroups():
        pass

