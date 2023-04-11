# 
# Authors : Lili ZHENG and Emilie LIN
# 
# Based on: World of Isotiles from nicolas.bredeche(at)sorbonne-universite.fr
#
# Started: 2018-11-17
# purpose: basic code developped for teaching artificial life and ecological simulation at Sorbonne Univ. (SU)
# couse: L2, 2i013 Projet, "Vie Artificielle"
# licence: CC-BY-SA
#
# Credits for third party resources used in this project:
# - Assets: https://www.kenney.nl/ (great assets by Kenney Vleugels with *public domain license*)
#           https://craftpix.net/file-licenses/ 
#           <a href="https://fr.freepik.com/vecteurs-libre/ruche-abeille-style-dessin-anime-conception-illustration-brindille_36611128.htm#query=miel&position=13&from_view=search&track=sph">Image de logturnal</a> sur Freepik
# - https://www.uihere.com/free-cliparts/space-invaders-extreme-2-video-game-arcade-game-8-bit-space-invaders-3996521
#
# Random bookmarks:
# - scaling images: https://stackoverflow.com/questions/43196126/how-do-you-scale-a-design-resolution-to-other-resolutions-with-pygame
# - thoughts on grid worlds: http://www-cs-students.stanford.edu/~amitp/game-programming/grids/
# - key pressed? https://stackoverflow.com/questions/16044229/how-to-get-keyboard-input-in-pygame
# - basic example to display tiles: https://stackoverflow.com/questions/20629885/how-to-render-an-isometric-tile-based-world-in-python
# - pygame key codes: https://www.pygame.org/docs/ref/key.html
# - pygame capture key combination: https://stackoverflow.com/questions/24923078/python-keydown-combinations-ctrl-key-or-shift-key
# - methods to initialize a 2D array: https://stackoverflow.com/questions/2397141/how-to-initialize-a-two-dimensional-array-in-python
# - bug with SysFont - cf. https://www.reddit.com/r/pygame/comments/1fhq6d/pygamefontsysfont_causes_my_script_to_freeze_why/
#       myfont = pygame.font.SysFont(pygame.font.get_default_font(), 16)
#       myText = myfont.render("Hello, World", True, (0, 128, 0))
#       screen.blit(myText, (screenWidth/2 - text.get_width() / 2, screenHeight/2 - text.get_height() / 2))
#       ... will fail.

import sys
import datetime
from random import *
import math
import time
import copy
from Launcher import debut
import pygame
from pygame.locals import *
import csv
from cvsWriter import csvappend,csvwrite

filename = sys.argv[1] #le fichier entre en param 
#Creation entete du fichier et vide le fichier
csvwrite(filename, [["#it",'Ours', 'Poisson', 'Arbre']])

versionTag = "2023-03-19_3h03"

### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###

# display screen dimensions
screenWidth = 930 #930
screenHeight = 640 #640
size=1 #valeur compris entre 1,2
# world dimensions (ie. nb of cells in total)
worldWidth = 32*size
worldHeight = 32*size

# concentration de map pour un multiple de 32
# après avoir fait un echantillonage, on obtient une equation du type ax = y 
# avec x la taille de la map, a le coef directeur et y la concentration terre/map
CONCENTRATION = 1559/(32**2 * 2)*worldWidth*worldHeight
pourcentageArbre = 0.2
pourcentageMiel = pourcentageArbre * 0.015

# set surface of displayed tiles (ie. nb of cells that are rendered) -- must be superior to worldWidth and worldHeight
viewWidth = 32 #32
viewHeight = 32 #32

scaleMultiplier = 0.25 # re-scaling of loaded images

objectMapLevels = 8 # number of levels for the objectMap. This determines how many objects you can pile upon one another.

# set scope of displayed tiles
xViewOffset = 0
yViewOffset = 0

addNoise = 1

maxFps = 30 # set up maximum number of frames-per-second

verbose = False # display message in console on/off
verboseFps = False # display FPS every once in a while



### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###


pygame.init()

debut()

pygame.key.set_repeat(5,5)

fpsClock = pygame.time.Clock()

screen = pygame.display.set_mode((screenWidth, screenHeight), DOUBLEBUF)


pygame.display.set_caption('Echo-System')

###

# spritesheet-specific -- as stored on the disk ==> !!! here, assume 128x111 with 64 pixels upper-surface !!!
# Values will be updated *after* image loading and *before* display starts
tileTotalWidth = 111  # width of tile image
tileTotalHeight = 128 # height of tile image
tileVisibleHeight = 64 # height "visible" part of the image, i.e. top part without subterranean part

###
"""
Et on les lie à des variables identifiants 
On chargera les images objectType[arbreId] 
Tel que objectType : la selection d'image
Et arbreId : le choix de l'image
"""

def loadImage(filename):
    image = pygame.image.load(filename).convert_alpha()
    image = pygame.transform.scale(image, (int(tileTotalWidth*scaleMultiplier), int(tileTotalHeight*scaleMultiplier)))
    return image

tileType = [
    loadImage('assets/basic111x128/platformerTile_05.png'), #water
    loadImage('assets/basic111x128/voxelTile_55.png'), # grass
    loadImage('assets/basic111x128/platformerTile_33.png'), # brick
    loadImage('assets/basic111x128/abstractTile_12.png'), # blue grass (?)
    loadImage('assets/basic111x128/abstractTile_09.png'), # grey brock
    loadImage('assets/basic111x128/platformerTile_04.png') #sand
]

objectType = [
    None, # default -- never drawn 0
    loadImage('assets/basic111x128/tree_small_NW_ret.png'), # normal tree 1
    loadImage('assets/basic111x128/blockHuge_N_ret.png'), # construction block 2
    loadImage('assets/other/fire.png'), # burning tree / fire 3
    loadImage('assets/other/honey.png'), #honey 4
    loadImage('assets/basic111x128/cacarbre1.png'),#cacarbre 5
    loadImage('assets/basic111x128/tronc.png'), #tronc 6
    loadImage('assets/basic111x128/tree_V.png'), #ARBRE DE LA VIE WSH 7
    loadImage('assets/basic111x128/caca.png') #cacaemote 8
]

agentType = [
    None, # default -- never drawn
    loadImage('assets/basic111x128/invader_ret.png'), # invader
    loadImage('assets/craftpix/Icons_04.png'), #fish
    loadImage('assets/other/ours.png'), #ours
    loadImage('assets/other/ourson.png') #ourson haribo
]

noObjectId = noAgentId = 0
waterId = 0
grassId = 1
treeId = 1
burningTreeId = 3
burnedTreeId = 6
honeyId = 4
invaderId = 1
fishId = 2
bearId = 3
blockId = 2
cacaId = 8
cacaArbreId = 5


###

# re-scale reference image size -- must be done *after* loading sprites
tileTotalWidth = tileTotalWidth * scaleMultiplier  # width of tile image, as stored in memory
tileTotalHeight = tileTotalHeight * scaleMultiplier # height of tile image, as stored in memory
tileVisibleHeight = tileVisibleHeight * scaleMultiplier # height "visible" part of the image, as stored in memory

heightMultiplier = tileTotalHeight/2 # should be less than (or equal to) tileTotalHeight

###

terrainMap = [x[:] for x in [[0] * worldWidth] * worldHeight]
heightMap  = [x[:] for x in [[0] * worldWidth] * worldHeight]
objectMap = [ [ [ 0 for i in range(worldWidth) ] for j in range(worldHeight) ] for k in range(objectMapLevels) ]
agentMap   = [x[:] for x in [[0] * worldWidth] * worldHeight]

###

# set initial position for display on screen
xScreenOffset = screenWidth/2 - tileTotalWidth/2
yScreenOffset = 3*tileTotalHeight # border. Could be 0.

###

# collection of agents 
agentsInformation = {
    'agents' : [],
    'fish_pheromones' : [x[:] for x in [[0] * worldWidth] * worldHeight],
    'salinite' : 0
}


honeyPos = []
treeList = []
burningTreeList = []
shitList = []
shitTreeList = []

### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###


def displayWelcomeMessage():

    print ("")
    print ("=-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-=")
    print ("=-=         Echo-System                         =-=")
    print ("=-=         LU2IN013                            =-=") 
    print ("=-=                                             =-=") 
    print ("=-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-=")
    print (">> v.",versionTag)
    print ("")

    print ("Screen resolution : (",screenWidth,",",screenHeight,")")
    print ("World surface     : (",worldWidth,",",worldHeight,")")
    print ("View surface      : (",viewWidth,",",viewHeight,")")
    print ("Verbose all       :",verbose)
    print ("Verbose fps       :",verboseFps)
    print ("Maximum fps       :",maxFps)
    print ("")

    print ("# Hotkeys:")
    print ("\tcursor keys : move around (use shift for tile-by-tile move)")
    print ("\tv           : verbose mode")
    print ("\tf           : display frames-per-second")
    print ("\to           : decrease view surface")
    print ("\tO           : increase view surface")
    print ("\tESC         : quit")
    print ("\tN           : change wave mode")
    print ("")

    return

def getWorldWidth():
    return worldWidth

def getWorldHeight():
    return worldHeight

def getViewWidth():
    return viewWidth

def getViewHeight():
    return viewHeight

def getTerrainAt(x,y):
    return terrainMap[y][x]

def setTerrainAt(x,y,type):
    terrainMap[y][x] = type

def getHeightAt(x,y):
    return heightMap[y][x]

def setHeightAt(x,y,height):
    heightMap[y][x] = height

def setHeightAt2(x,y,height): #version accumulative
    if heightMap[y][x]<height:
        heightMap[y][x] = height

def getObjectAt(x,y,level=0):
    if level < objectMapLevels:
        return objectMap[level][y][x]
    else:
        print ("[ERROR] getObjectMap(.) -- Cannot return object. Level does not exist.")
        return 0

def setObjectAt(x,y,type,level=0): # negative values are possible: invisible but tangible objects (ie. no display, collision)
    if level < objectMapLevels:
        objectMap[level][y][x] = type
    else:
        print ("[ERROR] setObjectMap(.) -- Cannot set object. Level does not exist.")
        return 0

def getAgentAt(x,y):
    return agentMap[y][x]

def setAgentAt(x,y,type):
    agentMap[y][x] = type

def getFishPheromones(x, y):
    return agentsInformation['fish_pheromones'][x][y]

def setFishPheromonesAt(x, y, ph):
    agentsInformation['fish_pheromones'][x][y] += ph 

def getMooreNeighborhood(x, y):
    neighborhood = {}
    for i in [-1, 0, 1]:
        for j in [-1, 0, 1]:
            if i != 0 and j != 0:
                neighborhood.update({getFishPheromones(i, j) : (x + i, y + j)})
    return neighborhood

def getInstanceAt(x, y):
    for i in agentsInformation['agents']:
        if i.x == x and i.y == y:
            return i
    
    return None



def getDistance(x1, y1, x2, y2):
    return math.sqrt((y2-y1)**2 + (x2-x1)**2)

def getSameKind(kind):
    population = 0
    for i in agentsInformation['agents']:
        if i.type == kind:
            population += 1
    return population

### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### Agents
###
###

class BasicAgent:
    ident = 0
    def __init__(self,imageId, x = None, y = None, energy = 10):
        self.type = imageId
        BasicAgent.ident = BasicAgent.ident + 1
        self.id = BasicAgent.ident
        self.dirX = [-1, 0, +1][randint(0,2)]
        self.dirY = [-1, 0, +1][randint(0,2)] 
        self.reset()
        if x is not None and y is not None:
            self.move2(x, y)
        self.energy = energy
        return

    def reset(self):
        self.x = randint(0,getWorldWidth()-1)
        self.y = randint(0,getWorldWidth()-1)
        while getTerrainAt(self.x,self.y) != 0 or getObjectAt(self.x,self.y) != 0 or getAgentAt(self.x,self.y) != 0:
            self.x = randint(0,getWorldWidth()-1)
            self.y = randint(0,getWorldHeight()-1)
        setAgentAt(self.x,self.y,self.type)
        return

    def move(self):
        pass 

    def move2(self,xNew,yNew):
        success = False
        if getObjectAt( (self.x+xNew+worldWidth)%worldWidth , (self.y+yNew+worldHeight)%worldHeight ) == 0 and getAgentAt(self.x,self.y) != 0: 
            setAgentAt( self.x, self.y, noAgentId)
            self.x = ( self.x + xNew + worldWidth ) % worldWidth
            self.y = ( self.y + yNew + worldHeight ) % worldHeight
            setAgentAt( self.x, self.y, self.type)
            success = True
        if verbose == True:
            if success == False and verbose:
                print ("agent of type ",str(self.type)," cannot move.")
            else:
                print ("agent of type ",str(self.type)," moved to (",self.x,",",self.y,")")
        return

    def getPosition(self):
        return (self.x,self.y)
    
    def getDirection(self):
        return (self.dirX, self.dirY)

    def getType(self):
        return self.type

    def reproduce(self):  
        for i in agentsInformation['agents']:
            for p in [-1, 0, 1]:
                for q in [-1, 0, 1]:
                    if i != self and i.type == self.type:
                        if (self.x + p, self.y + q) == (i.x, i.y):
                            #if self.energy > 0:
                            return (self.x + p, self.y + q)
        return (None, None)
    
    def killAgent(self):
        setAgentAt(self.x,self.y,noAgentId)
        agentsInformation['agents'].remove(self)
        del self
        return 

    def loseEnergy(self):
        self.energy -= CONCENTRATION*getSameKind(self.type)
    
    def setEnergy(self, x):
        self.energy = self.energy + x

 ######################   
    def setCheatCodeEnergy(self, min, energyBoost):
        if getSameKind(self.type) == min:
            for i in agentsInformation['agents']:
                if i.type == self.type:
                    i.energy += energyBoost 
            #agentsInformation['fish_pheromones'] = [x[:] for x in [[0] * worldWidth] * worldHeight]
        return 
 #######################

class Poisson(BasicAgent):
    fishEnergy = 30
    maxFish = round(CONCENTRATION*pourcentageArbre)//(3*size)
    minFish = round(CONCENTRATION*0.008)
    pReprodFish = 0.0005
    def __init__(self, imageId = 2, x = None, y = None):
        BasicAgent.__init__(self, imageId, x, y, Poisson.fishEnergy)

    def move(self):
        xNew = self.x
        yNew = self.y
        attempt = 5
        if random() < 0.5:
            xNew = ( self.x + [-1,+1][randint(0,1)] + getWorldWidth() ) % getWorldWidth()
            while getTerrainAt(xNew,self.y) == 1:
                xNew = ( self.x + [-1,+1][randint(0,1)] + getWorldWidth() ) % getWorldWidth()
                attempt = attempt - 1
                if attempt > 0:
                    return 
            
        else:
            yNew = ( self.y + [-1,+1][randint(0,1)] + getWorldHeight() ) % getWorldHeight()
            while (getTerrainAt(self.x,yNew) == 1):
                yNew = ( self.y + [-1,+1][randint(0,1)] + getWorldHeight() ) % getWorldHeight()
                attempt = attempt - 1
                if attempt > 0:
                    return
        
        if getObjectAt(xNew,yNew) in {waterId, cacaId} and getAgentAt(xNew,yNew) != fishId and getAgentAt(xNew, yNew) == noAgentId: #don't collide with object and an instance of same kind
            setAgentAt(self.x,self.y,noAgentId)
            self.x = xNew
            self.y = yNew
            setAgentAt(self.x,self.y,self.type)
            setFishPheromonesAt(self.x, self.y, 1)
            #self.eatCaca()
            #self.loseEnergy()
        if verbose == True:
            print ("agent of type ",str(self.type),"located at (",self.x,",",self.y,")")
        return

    def moveToMate(self):
        buffer = getMooreNeighborhood(self.x, self.y)
        max_pheromones = max(buffer.keys())
        xNew, yNew = buffer[max_pheromones]
        xNew = (xNew + getWorldWidth()) % getWorldWidth()
        yNew = (yNew + getWorldHeight()) % getWorldHeight()

        if getObjectAt(xNew,yNew) in {waterId, cacaId} and getTerrainAt(xNew,yNew) != 1 and getAgentAt(xNew, yNew) == noAgentId: # dont move if collide with object or is on land
            setAgentAt(self.x,self.y,noAgentId)
            self.x = xNew
            self.y = yNew
            setAgentAt(self.x,self.y,self.type)
            setFishPheromonesAt(self.x, self.y, 1)
            self.setCheatCodeEnergy(Poisson.minFish,Poisson.fishEnergy)
        if verbose == True:
            print ("agent of type ",str(self.type),"located at (",self.x,",",self.y,")")
        return


    """
    def moveToMate(self):
        buffer = getMooreNeighborhood(self.x, self.y)
        max_pheromones = max(buffer.keys())
        xNew, yNew = buffer[max_pheromones]
        disparait=True

        if (xNew>getWorldWidth() or xNew<0 or yNew>getWorldHeight() or yNew<0) and random() < (0.5):#ajouter a la proba le nombre de phero dans la map diviser 1000
            disparait=False

        xNew = (xNew + getWorldWidth()) % getWorldWidth()
        yNew = (yNew + getWorldHeight()) % getWorldHeight()
        if not disparait :
            if getObjectAt(xNew,yNew) == 0 and getTerrainAt(xNew,yNew) != 1 and getAgentAt(xNew,yNew) != fishId: # bouge si pas d'objet, ni de terre, ni d'autres agents
                setAgentAt(self.x,self.y,noAgentId)
                self.x = xNew
                self.y = yNew
                setAgentAt(self.x,self.y,self.type)
                setFishPheromonesAt(self.x, self.y, 1)
                self.loseEnergy()
            if verbose == True:
                print ("agent of type ",str(self.type),"located at (",self.x,",",self.y,")")
        else :
            pass
            #self.killAgent()
        return
    """

    def reproduce(self):  
        xNew, yNew = BasicAgent.reproduce(self)
        if (xNew is not None and yNew is not None and Poisson.maxFish > getSameKind(self.type)) or getSameKind(self.type) < Poisson.minFish and random() < Poisson.pReprodFish:
            newFish = Poisson(fishId)
            agentsInformation['agents'].append(newFish)
            self.energy = self.energy - 2
            if verbose == True:
                print ("agent of type ",str(self.type),"reproduced at (",self.x,",",self.y,")")
        return
    
    def eatCaca(self):
        if (self.x, self.y) in shitList:
            shitList.remove((self.x, self.y))
            setObjectAt(self.x, self.y, noObjectId)
            if verbose == True:
                print ("agent of type ",str(self.type),"ate at (",self.x,",",self.y,")")


class Ours(BasicAgent):
    maxBear = round(0.015*CONCENTRATION) 
    minBear = 5
    bearEnergy = 15
    pReprodBear = 0.5
    def __init__(self, imageId = 3, x = None, y = None):
        self.manger = -1
        super().__init__(imageId, x, y, Ours.bearEnergy)
        super().move2(getWorldWidth() // 2, getWorldHeight() // 2)
    
    def move(self):
        if getAgentAt(self.x, self.y) == fishId:
            self.eatFish()
        elif getObjectAt(self.x, self.y) == honeyId:
            self.eatHoney()

        xNew = self.x
        yNew = self.y
        if random() < 0.5:
            xNew = ( self.x + [-1,+1][randint(0,1)] + getWorldWidth() ) % getWorldWidth()
        else:
            yNew = ( self.y + [-1,+1][randint(0,1)] + getWorldHeight() ) % getWorldHeight()
        #can move anywhere
        setAgentAt(self.x,self.y,noAgentId)
        self.x = xNew
        self.y = yNew
        setAgentAt(self.x,self.y,self.type)
        self.loseEnergy()
        
        """
        if self.manger <= -1:
            if getAgentAt(self.x, self.y) == fishId:
                self.eatFish()
            elif getObjectAt(self.x, self.y) == honeyId:
                self.eatHoney()
        """
        if self.manger == 0:
            if getObjectAt(self.x, self.y) in {treeId,burnedTreeId}:
                setObjectAt(self.x, self.y, cacaArbreId)
                shitTreeList.append((self.x, self.y))
            else:
                setObjectAt(self.x, self.y, cacaId)
                shitList.append((self.x, self.y))
            if verbose == True:
                print ("agent of type ",str(self.type),"took a shit at (",self.x,",",self.y,")")
        if verbose == True:
            print ("agent of type ",str(self.type),"located at (",self.x,",",self.y,")")
        return
        
    
    def move2(self, xNew, yNew):
        if getAgentAt(self.x, self.y) == fishId:
            self.eatFish()
        elif getObjectAt(self.x, self.y) == honeyId:
            self.eatHoney()
        success = False
  
        setAgentAt( self.x, self.y, noAgentId)
        self.x = ( self.x + xNew + worldWidth ) % worldWidth
        self.y = ( self.y + yNew + worldHeight ) % worldHeight
        setAgentAt( self.x, self.y, self.type)
        success = True

        """
        if self.manger <= -1:
            if getAgentAt(self.x, self.y) == fishId:
                self.eatFish()
            elif getObjectAt(self.x, self.y) == honeyId:
                self.eatHoney()
        """
        if self.manger == 0:
            if getObjectAt(self.x, self.y) in {treeId,burnedTreeId}:
                setObjectAt(self.x, self.y, cacaArbreId)
                shitTreeList.append((self.x, self.y))
            else:
                setObjectAt(self.x, self.y, cacaId)
                shitList.append((self.x, self.y)) 
            if verbose == True:
                print ("agent of type ",str(self.type),"took a shit at (",self.x,",",self.y,")")
        if verbose == True:
            if success == False and verbose:
                print ("agent of type ",str(self.type)," cannot move.")
            else:
                print ("agent of type ",str(self.type)," moved to (",self.x,",",self.y,")")
        return
    
    
    def move3(self):
        
        if getAgentAt(self.x, self.y) == fishId:
            self.eatFish()
        elif getObjectAt(self.x, self.y) == honeyId:
            self.eatHoney()

        xNew = self.x
        yNew = self.y
        if random() < 0.5:
            self.dirX = [-1, 0, +1][randint(0,2)]
        else:
            self.dirY = [-1, 0, +1][randint(0,2)]
        xNew = ( self.x + self.dirX + getWorldWidth() ) % getWorldWidth()
        yNew = ( self.y + self.dirY + getWorldHeight() ) % getWorldHeight()
        #can move anywhere
        setAgentAt(self.x,self.y,noAgentId)
        self.x = xNew
        self.y = yNew
        setAgentAt(self.x,self.y,self.type)
        self.loseEnergy()
        
        """
        if self.manger <= -1:
            if getAgentAt(self.x, self.y) == fishId:
                self.eatFish()
            elif getObjectAt(self.x, self.y) == honeyId:
                self.eatHoney()
        """
        if self.manger == 0:
            if getObjectAt(self.x, self.y) in {treeId,burnedTreeId}:
                setObjectAt(self.x, self.y, cacaArbreId)
                shitTreeList.append((self.x, self.y))
            else:
                setObjectAt(self.x, self.y, cacaId)
                shitList.append((self.x, self.y))
            if verbose == True:
                print ("agent of type ",str(self.type),"took a shit at (",self.x,",",self.y,")")
        if verbose == True:
            print ("agent of type ",str(self.type),"located at (",self.x,",",self.y,")")
        return

    def reproduce(self):  
        xNew, yNew = BasicAgent.reproduce(self)
        if xNew is not None and yNew is not None and Ours.maxBear > getSameKind(self.type)or getSameKind(self.type) < Ours.minBear and random() < Ours.pReprodBear:
            newBear = Ours(bearId, xNew, yNew)
            agentsInformation['agents'].append(newBear)
            if verbose == True:
                print ("agent of type ",str(self.type),"reproduced at (",self.x,",",self.y,")")
        return
    
    def eatFish(self):
        for p in [-1, 0, 1]:
            for q in [-1, 0, 1]:
                if getAgentAt((self.x + p + getWorldWidth())%getWorldWidth(), (self.y + q + getWorldHeight())%getWorldHeight()) == fishId:
                    prey = getInstanceAt((self.x + p + getWorldWidth())%getWorldWidth(), (self.y + q + getWorldHeight())%getWorldHeight())
                    if prey is not None:
                        prey.killAgent()
                        self.setEnergy(1)
                        if self.manger < 0:
                            self.manger = 10
                        if verbose == True:
                            print ("agent of type ",str(self.type),"ate a fish at (",self.x,",",self.y,")")

    
    def eatHoney(self):
        for p in [-1, 0, 1]:
            for q in [-1, 0, 1]:
                if getObjectAt((self.x + p + getWorldWidth())%getWorldWidth(), (self.y + q + getWorldHeight())%getWorldHeight()) == honeyId:
                        self.energy += math.ceil(CONCENTRATION*pourcentageMiel)
                        if self.manger < 0:
                            self.manger = 10
                        if verbose == True:
                            print ("agent of type ",str(self.type),"ate honey at (",self.x,",",self.y,")")
    
    def getEnergy(self):
        print("Energie : ", self.energy)
        return
    
    def nearestFood(self):
        honeyX, honeyY = honeyPos[0]
        dist1 = getDistance(honeyX, honeyY, self.x, self.y)
        for i in honeyPos:
            posX, posY = i 
            dist1 = getDistance(honeyX, honeyY, self.x, self.y)
            dist2 = getDistance(posX, posY, self.x, self.y)
            if dist2 < dist1:
                honeyX, honeyY = posX, posY 
        

        fishX, fishY = 0, 0
        dist1 = getDistance(fishX, fishY, self.x, self.y)
        for i in agentsInformation['agents']:
            if i.type == fishId:
                dist1 = getDistance(fishX, fishY, self.x, self.y)
                dist2 = getDistance(i.x, i.y, self.x, self.y)
                if dist2 < dist1:
                    fishX, fishY = i.x, i.y 
        
        return min((honeyX, honeyY), (fishX, fishY))
    
    def moveToNearestFood(self):
        X, Y = self.nearestFood()
        tmpX = X 
        tmpY = Y  
        if tmpX > 0:
            if tmpY > 0:
                self.move2(1, 1)
            elif tmpY < 0 :
                self.move2(1, - 1)
            else:
                self.move2(1, 0 )
        elif tmpX == 0:
            if tmpY > 0:
                self.move2(0, 1)
            else:
                self.move2(0,-1)
        else:
            if tmpY > 0:
                self.move2(-1, 1)
            elif tmpY < 0 :
                self.move2(-1, -1)
            else:
                self.move2(-1, 0)       
        
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### AJOUTS ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###

def setCoord(x_offset, y_offset, terrain, hauteur):
    for x in range( len( terrain[0] ) ):
        for y in range( len( terrain ) ):
            setTerrainAt( x+x_offset, y+y_offset, terrain[x][y] )
            setHeightAt( x+x_offset, y+y_offset, hauteur[x][y] )
            setObjectAt( x+x_offset, y+y_offset, -1 ) # add a virtual object: not displayed, but used to forbid agent(s) to come here.

def setCoord2(x_offset, y_offset, terrain, hauteur):# version accumulative
    for x in range( len( terrain[0] ) ):
        for y in range( len( terrain ) ):
            if terrain[x][y]!=0:
                setTerrainAt( x+x_offset, y+y_offset, terrain[x][y] )
                setHeightAt2( x+x_offset, y+y_offset, hauteur[x][y] )
                setObjectAt( x+x_offset, y+y_offset, 0 ) # add a virtual object: not displayed, but used to forbid agent(s) to come here.


### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
            #SHAPE
# add squarre shape
carre = [
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
]
carreHauteur = [
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
]

# L shape
L = [
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
]
LHauteur = [
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
]
# I Shape
I = [
    [ 1, 1, 1, 1, 1 ],
    [ 0, 1, 1, 1, 0 ],
    [ 0, 0, 1, 0, 0 ],
    [ 0, 1, 1, 1, 0 ],
    [ 1, 1, 1, 1, 1 ],
]
IHauteur = [
    [ 1, 1, 1, 1, 1 ],
    [ 0, 1, 1, 1, 0 ],
    [ 0, 0, 1, 0, 0 ],
    [ 0, 1, 1, 1, 0 ],
    [ 1, 1, 1, 1, 1 ],
]
#Zshape
Z = [
    [ 1, 1, 1, 1, 1 ],
    [ 0, 0, 1, 1, 0 ],
    [ 0, 1, 1, 0, 0 ],
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 1, 1, 1 ],
]
ZHauteur = [
    [ 1, 1, 1, 1, 1 ],
    [ 0, 0, 1, 1, 0 ],
    [ 0, 1, 1, 0, 0 ],
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 1, 1, 1 ],
]
#E-shape

E = [
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 0, 0 ],
    [ 1, 1, 1, 1, 0 ],
    [ 1, 1, 1, 0, 0 ],
    [ 1, 1, 1, 1, 1 ],
]
EHauteur = [
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 0, 0 ],
    [ 1, 1, 1, 1, 0 ],
    [ 1, 1, 1, 0, 0 ],
    [ 1, 1, 1, 1, 1 ],
]
# add another pyramid-shape building with a tree on top
building2TerrainMap = [
    [ 0, 1, 1, 1, 0 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 0, 1, 1, 1, 0 ]
]
building2HeightMap = [
    [ 0, 1, 1, 1, 0 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 0, 1, 1, 1, 0 ]
]

patternmap =[(carre,carreHauteur),(L,LHauteur),(I,IHauteur),(Z,ZHauteur),(E,EHauteur),(building2TerrainMap,building2HeightMap)]

rotation =[[[0,0,0,0,1],
            [0,0,0,1,0],
            [0,0,1,0,0],
            [0,1,0,0,0],
            [1,0,0,0,0],],
            [[1,0,0,0,0],
            [0,1,0,0,0],
            [0,0,1,0,0],
            [0,0,0,1,0],
            [0,0,0,0,1],]]

#MULTIPLIE DES MATRIX UNIQUEMENT POUR MATRICE CARRE
def multMatrix(M1,M2):
    result=[[0 for i in range(len(M2))] for j in range(len(M2))]
    for i in range(len(M1)):
        for j in range(len(M2[0])):
            for k in range(len(M2)):
                result[i][j] += M1[i][k] * M2[k][j]
    return result
###########################################################################

def randCollePattern(offsetX,offsetY, listpattern) :
    patternTerrain,patternHauteur=listpattern[randint(0,len(listpattern)-1)] #on prend l'element et on defait le couple

    #opelem gauss colone
    randrotC=rotation[randint(0,1)] 
    patternTerrain,patternHauteur=multMatrix(patternTerrain,randrotC),multMatrix(patternHauteur,randrotC)

    #opelem gauss ligne
    randrotL=rotation[randint(0,1)] 
    patternTerrain,patternHauteur=multMatrix(randrotL,patternTerrain),multMatrix(randrotL,patternHauteur)

    #on colle le pattern sur la map
    setCoord2(offsetX, offsetY,patternTerrain,patternHauteur)
    return

def initWorld():
    global xAgent, yAgent

    #on prend un pattern au hasard et on colle au milieux de la map
    X=(worldHeight//2-1)
    Y=(worldWidth//2-1)
    for i in range(worldHeight//3): #c'est ici qu'on regle de ratio de terre
        #on repete l'operation factoriel taille de la map pour avoir une terre pleine
        #ile en forme de carre
        [randCollePattern(  (X+randint((-i) ,(i)))%(worldHeight-(5+3))+3 ,(Y+randint((-i) ,(i)))%(worldWidth-(5+3))+3 , patternmap) for y in range(2*i)] 
        #ile en forme d'etoile
        #[randCollePattern(  (X+i*[1,-1,0][randint(0,2)]+randint((-3),(3)))%(worldHeight-(5+3))+3 ,(Y+i*[1,-1,0][randint(0,2)]+randint((-3),(3)))%(worldWidth-(5+3))+3 , patternmap) for y in range(i)] 

    x_offset = 4
    y_offset = 13
    for x in range( len( building2TerrainMap[0] ) ):
        for y in range( len( building2TerrainMap ) ):
            setTerrainAt( x+x_offset, y+y_offset, building2TerrainMap[y][x] )
            setHeightAt( x+x_offset, y+y_offset, building2HeightMap[y][x] )
            setObjectAt( x+x_offset, y+y_offset, -1 ) # add a virtual object: not displayed, but used to forbid agent(s) to come here.
    setObjectAt( x_offset+3, y_offset+4, 7 )

    for i in range(Poisson.minFish):
        agentsInformation['agents'].append(Poisson(fishId))
    for i in range(Ours.minBear):
        agentsInformation['agents'].append(Ours(bearId))

    nbTrees =  math.ceil(CONCENTRATION*pourcentageArbre ) 
    #print("ARBRE:",nbTrees)
    for i in range(nbTrees):
        x = randint(0,getWorldWidth()-1)
        y = randint(0,getWorldHeight()-1)
        while getTerrainAt(x,y) != 1 and getObjectAt(x,y, 1) != 1:
            x = randint(0,getWorldWidth()-1)
            y = randint(0,getWorldHeight()-1)
        setObjectAt(x,y,treeId)
        treeList.append((x, y))
    """
    nbBurningTrees = 15
    for i in range(nbBurningTrees):
        x = randint(0,getWorldWidth()-1)
        y = randint(0,getWorldHeight()-1)
        while getTerrainAt(x,y) != 1 and getObjectAt(x,y, 1) != 1:
            x = randint(0,getWorldWidth()-1)
            y = randint(0,getWorldHeight()-1)
        setObjectAt(x, y,burningTreeId)
    """

    nbHoney = math.ceil(CONCENTRATION*pourcentageMiel)
    for i in range(nbHoney):
        x = randint(0,getWorldWidth()-1)
        y = randint(0,getWorldHeight()-1)
        while getTerrainAt(x,y) != 1 and getObjectAt(x,y, 1) != 1:
            x = randint(0,getWorldWidth()-1)
            y = randint(0,getWorldHeight()-1)
        setObjectAt(x,y,honeyId)
        honeyPos.append((x, y))

    
    

##

def stepWorld( it = 0 ):
    global xAgent, yAgent, xViewOffset, yViewOffset

    pygame.draw.rect(screen, (0,0,0), (0, 0, screenWidth, screenHeight), 0) # overkill - can be optimized. (most sprites are already "naturally" overwritten)
    

    for y in range(getViewHeight()):
        for x in range(getViewWidth()):
            # assume: north-is-upper-right

            xTile = ( xViewOffset + x + getWorldWidth() ) % getWorldWidth()
            yTile = ( yViewOffset + y + getWorldHeight() ) % getWorldHeight()

            heightNoise = -8 #en pixel (permet de reajuster le niveau de l'eau)

            if addNoise % 3 == 1: # mode1
                if terrainMap[yTile][xTile]==0:
                    # v1.
                    heightNoise = math.sin((it)/23+yTile) * math.sin((it)/7+xTile) * heightMultiplier/10 + math.cos((it)/17+yTile+xTile) * math.cos((it)/31+yTile) * heightMultiplier
                    heightNoise = math.sin((it)/199) * heightNoise
            elif addNoise % 3 == 2:
                if terrainMap[yTile][xTile]==0:
                    # v2.
                    heightNoise = math.sin((it)/13+yTile*19) * math.cos((it)/17+xTile*41) * heightMultiplier
                    heightNoise = math.sin((it)/199) * heightNoise


            height = getHeightAt( xTile , yTile ) * heightMultiplier + heightNoise

            xScreen = xScreenOffset + x * tileTotalWidth / 2 - y * tileTotalWidth / 2
            yScreen = yScreenOffset + y * tileVisibleHeight / 2 + x * tileVisibleHeight / 2 - height

            

            screen.blit( tileType[ getTerrainAt( xTile , yTile ) ] , (xScreen, yScreen)) # display terrain

            for level in range(objectMapLevels):
                if getObjectAt( xTile , yTile , level)  > 0: # object on terrain?
                    screen.blit( objectType[ getObjectAt( xTile , yTile, level) ] , (xScreen, yScreen - heightMultiplier*(level+1) ))

            if getAgentAt( xTile, yTile ) != 0: # agent on terrain?
                screen.blit( agentType[ getAgentAt( xTile, yTile ) ] , (xScreen, yScreen - heightMultiplier ))

    return

def stepAgents(it = 0):
    # move agent
    if it % (maxFps/10) == 0:
        shuffle(agentsInformation['agents']) # shuffle agents in in-place (i.e. agents is modified)
        
        for a in agentsInformation['agents']:   
            if a.type == fishId and random() < 0.5:
                a.moveToMate()
            else:
                if a.type == bearId:
                    a.manger-=1
                    
                    if a.manger <= 0:
                        a.moveToNearestFood()
                        #continue
                    
                    if a.manger > 0:
                        a.move3()
                        continue
                    
                a.move()
            #if random() < 0.08:
            a.reproduce()
    return
### ### ### ### ### ### ### #### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### FIRE ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### #### ### ### ### ### ### ### ### ###

#firstFire = False 
#xFire, yFire = None, None

def noMoreObject(obj, level = 1):
    boolean = True 
    for i in range(getWorldWidth()):
        for j in range(getWorldHeight()):
            if getObjectAt(i, j, level) == obj:
                boolean = False
    return boolean

"""
def spreadFire(x, y):
    treeNeighbors = []
    for i in [-1, 0, 1]:
        for j in [-1, 0, 1]:
            if i == 0 and j == 0:
                continue
            if getObjectAt(x+i, y+j, 1) in {1, 5}:#arbre caca ou normal
                setObjectAt(x+i, y+j, burningTreeId)
                treeNeighbors.append((x+i, y+j))
    return treeNeighbors

def neighborsFire(x, y, rayon = 1):
    treeNeighbors = []
    for i in range(-rayon, rayon+1):
        for j in range(-rayon, rayon+1):
            if i == 0 and j == 0: #cas où on tombe sur notre case actuelle, on saute !
                continue
            xNeighbor = (x + i + getWorldWidth()) % getWorldWidth()
            yNeighbor = (y + j + getWorldHeight()) % getWorldHeight()
            treeNeighbors.append((xNeighbor, yNeighbor))
    return treeNeighbors 
"""

def startFire():
    """
    x = randint(0,getWorldWidth()-1)
    y = randint(0,getWorldHeight()-1)
    while getTerrainAt(x,y) != grassId and getObjectAt(x,y,1) != treeId:
        x = randint(0,getWorldWidth()-1)
        y = randint(0,getWorldHeight()-1)
    """
    if len(treeList) > 0:
        shuffle(treeList)
        x,y=treeList[0]
        setObjectAt(x,y,noObjectId)
        setObjectAt(x,y,burningTreeId)
        treeList.remove((x, y))
        burningTreeList.append((x, y))
        return x, y 

def startFire2(x, y):
    setObjectAt(x,y,noObjectId)
    setObjectAt(x,y,burningTreeId)
    treeList.remove((x, y))
    burningTreeList.append((x, y))
    return x, y 

def spreadFire(rayon = 2):
    moore = {i for i in range(-rayon,rayon+1)}
    copyTree = copy.deepcopy(treeList)
    copyBTree = copy.deepcopy(burningTreeList)

    newBurningTreeList = []
    for i1, i2 in copyBTree:
        for j1, j2 in copyTree:
            if j1-i1 in moore and j2-i2 in moore :
                x,y=startFire2(j1, j2)
                copyTree.remove((x,y))
                newBurningTreeList.append((x, y))
    #on remplace tous les arbre qui brule par des arbre eteint.
    for x,y in copyBTree:
        setObjectAt(x,y,burnedTreeId)

    burningTreeList.clear()
    return newBurningTreeList
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### COMPTEUR ### ### ### ### ### ### ### ##
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###

def MajScore(font,it):
    a=getSameKind(bearId)
    b=getSameKind(fishId)
    c=len(treeList)
    ScOurs = font.render(f"Nb Ours : {a} / {Ours.maxBear}", True, (255, 255, 255))
    screen.blit(ScOurs, (0, 0))
    ScFish = font.render(f"Nb Poisson : {b} / {Poisson.maxFish}", True, (255, 255, 255))
    screen.blit(ScFish, (0, 20))
    ScArbre= font.render(f"Nb Arbre : {c} / {NBArbre}", True, (255, 255, 255))
    screen.blit(ScArbre,(0,40))
    csvappend(filename,[[it, a,b,c]])

def Fin(font):
    affiche = font.render(f"Game Over", True, (255, 255, 255))
    screen.blit(affiche, (((screenWidth-6*37)/2), 2*37))

def Pause():
    pause=True
    
    while pause==True:
        for event in pygame.event.get():
            #quitte la simu quand on veut
            if event.type == QUIT:
                pygame.quit()
                sys.exit()
            if event.type == KEYUP:
                #idem
                if event.key == K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                #barra space: pour dépause
                if event.key == K_SPACE:
                    pause=False



### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###

timestamp = datetime.datetime.now().timestamp()

displayWelcomeMessage()

initWorld()
NBArbre=len(treeList)
font = pygame.font.SysFont(None, 25)
font2= pygame.font.SysFont(None, 60)
print ("initWorld:",datetime.datetime.now().timestamp()-timestamp,"second(s)")
timeStampStart = timeStamp = datetime.datetime.now().timestamp()

it = itStamp = 0

userExit = False
Affichage=False
while userExit == False:
    if it != 0 and it % 100 == 0 and verboseFps:
        print ("[fps] ", ( it - itStamp ) / ( datetime.datetime.now().timestamp()-timeStamp ) )
        timeStamp = datetime.datetime.now().timestamp()
        itStamp = it

    #screen.blit(pygame.font.render(str(currentFps), True, (255,255,255)), (screenWidth-100, screenHeight-50))

    stepWorld(it)

    if treeList==[] and burningTreeList ==[]:#condition de game over
        Fin(font2)
    else:
        stepAgents(it)

    #if getSameKind(fishId) == 0:
    #setFire()
    if random() < (len(shitList) + len(shitTreeList)) / (100*len(treeList)+1):
        startFire()
    if(it%150==0):
        burningTreeList =spreadFire()

    ####################Key COMMAND######################
    # continuous stroke
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT] and not ( keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] ) and xViewOffset > 0:
        xViewOffset  = (xViewOffset - 1 + getWorldWidth() ) % getWorldWidth()
        if verbose:
            print("View at (",xViewOffset ,",",yViewOffset,")")
    elif keys[pygame.K_RIGHT] and not ( keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] ) and xViewOffset + viewWidth < getWorldWidth():
        xViewOffset = (xViewOffset + 1 ) % getWorldWidth()
        if verbose:
            print("View at (",xViewOffset ,",",yViewOffset,")")
    elif keys[pygame.K_DOWN] and not ( keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] ) and (yViewOffset + viewHeight < getWorldHeight()):
        yViewOffset = (yViewOffset + 1 )
        if verbose:
            print("View at (",xViewOffset,",",yViewOffset,")")
    elif keys[pygame.K_UP] and not ( keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] ) and yViewOffset > 0:
        yViewOffset = (yViewOffset - 1 + getWorldHeight() ) % getWorldHeight()
        if verbose:
            print("View at (",xViewOffset,",",yViewOffset,")")

    # single stroke
    for event in pygame.event.get():
        #condition d'arret
        if event.type == QUIT:
            pygame.quit()
            sys.exit()
        #si on relache le bouton
        if event.type == KEYUP:
            #echap: pour sortir du jeux
            if event.key == K_ESCAPE:
                userExit = True
            #barra space: pour pause
            elif event.key == K_SPACE:
                Pause()
            #Shit+n: pour changer les vagues
            elif event.key == pygame.K_n and pygame.key.get_mods() & pygame.KMOD_SHIFT:
                addNoise +=1
                print ("noise is",addNoise%3==0)
            #shift+a: pour mettre l'affichage
            elif pygame.key.get_mods() & pygame.KMOD_SHIFT and event.key == pygame.K_a:
                Affichage=not Affichage
            #s: prend des screenshots
            elif event.key == pygame.K_s:
                pygame.image.save(screen, "capture"+str(it)+".png")
            #v: pour verbose (afficher les details)
            elif event.key == pygame.K_v:
                verbose = not(verbose)
                print ("verbose is",verbose)
            #f: affiche les fps (toutes les 100 iteration)
            elif event.key == pygame.K_f:
                verboseFps = not(verboseFps)
                print ("verbose FPS is",verboseFps)
            #fleche: les direction de la camera
            elif event.key == pygame.K_LEFT and pygame.key.get_mods() & pygame.KMOD_SHIFT and xViewOffset > 0:
                xViewOffset  = (xViewOffset - 1 + getWorldWidth() ) % getWorldWidth()
                if verbose:
                    print("View at (",xViewOffset ,",",yViewOffset,")")
            elif event.key == pygame.K_RIGHT and pygame.key.get_mods() & pygame.KMOD_SHIFT and xViewOffset + viewWidth < getWorldWidth() :
                xViewOffsevt = (xViewOffset + 1 ) % getWorldWidth()
                if verbose:
                    print("View at (",xViewOffset ,",",yViewOffset,")")
            elif event.key == pygame.K_DOWN and pygame.key.get_mods() & pygame.KMOD_SHIFT and yViewOffset + viewHeight < getWorldHeight():
                yViewOffset = (yViewOffset + 1 + getWorldHeight()) % getWorldHeight() 
                if verbose:
                    print("View at (",xViewOffset,",",yViewOffset,")")
            elif event.key == pygame.K_UP and pygame.key.get_mods() & pygame.KMOD_SHIFT and yViewOffset > 0 :
                yViewOffset = (yViewOffset - 1 + getWorldHeight() ) % getWorldHeight()
                if verbose:
                    print("View at (",xViewOffset,",",yViewOffset,")")
            #SHIFT+o: aggrandi le nombre de case mais pas de zoom et/ou dezoom
            elif event.key == pygame.K_o and not( pygame.key.get_mods() & pygame.KMOD_SHIFT ) :
                if viewWidth > 1:
                    viewWidth = viewWidth - 1
                    viewHeight = viewHeight - 1
                if verbose:
                    print ("View surface is (",viewWidth,",",viewHeight,")")
            #o: retreci le nombre de case du monde!
            elif event.key == pygame.K_o and pygame.key.get_mods() & pygame.KMOD_SHIFT:
                if viewWidth < worldWidth :
                    viewWidth = viewWidth + 1
                    viewHeight = viewHeight + 1
                if verbose:
                    print ("View surface is (",viewWidth,",",viewHeight,")")
    ##################FIN KEY COMMAND#########################################
    if Affichage :
        MajScore(font, it)
    pygame.display.flip()
    
    fpsClock.tick(maxFps) # recommended: 30 fps

    it += 1
    

fps = it / ( datetime.datetime.now().timestamp()-timeStampStart )
print ("[Quit] (", fps,"frames per second )")

pygame.quit()
sys.exit()# 
# Authors : Lili ZHENG and Emilie LIN
# 
# Based on: World of Isotiles from nicolas.bredeche(at)sorbonne-universite.fr
#
# Started: 2018-11-17
# purpose: basic code developped for teaching artificial life and ecological simulation at Sorbonne Univ. (SU)
# couse: L2, 2i013 Projet, "Vie Artificielle"
# licence: CC-BY-SA
#
# Credits for third party resources used in this project:
# - Assets: https://www.kenney.nl/ (great assets by Kenney Vleugels with *public domain license*)
#           https://craftpix.net/file-licenses/ 
#           <a href="https://fr.freepik.com/vecteurs-libre/ruche-abeille-style-dessin-anime-conception-illustration-brindille_36611128.htm#query=miel&position=13&from_view=search&track=sph">Image de logturnal</a> sur Freepik
# - https://www.uihere.com/free-cliparts/space-invaders-extreme-2-video-game-arcade-game-8-bit-space-invaders-3996521
#
# Random bookmarks:
# - scaling images: https://stackoverflow.com/questions/43196126/how-do-you-scale-a-design-resolution-to-other-resolutions-with-pygame
# - thoughts on grid worlds: http://www-cs-students.stanford.edu/~amitp/game-programming/grids/
# - key pressed? https://stackoverflow.com/questions/16044229/how-to-get-keyboard-input-in-pygame
# - basic example to display tiles: https://stackoverflow.com/questions/20629885/how-to-render-an-isometric-tile-based-world-in-python
# - pygame key codes: https://www.pygame.org/docs/ref/key.html
# - pygame capture key combination: https://stackoverflow.com/questions/24923078/python-keydown-combinations-ctrl-key-or-shift-key
# - methods to initialize a 2D array: https://stackoverflow.com/questions/2397141/how-to-initialize-a-two-dimensional-array-in-python
# - bug with SysFont - cf. https://www.reddit.com/r/pygame/comments/1fhq6d/pygamefontsysfont_causes_my_script_to_freeze_why/
#       myfont = pygame.font.SysFont(pygame.font.get_default_font(), 16)
#       myText = myfont.render("Hello, World", True, (0, 128, 0))
#       screen.blit(myText, (screenWidth/2 - text.get_width() / 2, screenHeight/2 - text.get_height() / 2))
#       ... will fail.

import sys
import datetime
from random import *
import math
import time
import copy
from Launcher import debut
import pygame
from pygame.locals import *
import csv
from cvsWriter import csvappend,csvwrite

filename = sys.argv[1] #le fichier entre en param 
#Creation entete du fichier et vide le fichier
csvwrite(filename, [["#it",'Ours', 'Poisson', 'Arbre']])

versionTag = "2023-03-19_3h03"

### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###

# display screen dimensions
screenWidth = 930 #930
screenHeight = 640 #640
size=1 #valeur compris entre 1,2
# world dimensions (ie. nb of cells in total)
worldWidth = 32*size
worldHeight = 32*size

# concentration de map pour un multiple de 32
# après avoir fait un echantillonage, on obtient une equation du type ax = y 
# avec x la taille de la map, a le coef directeur et y la concentration terre/map
CONCENTRATION = 1559/(32**2 * 2)*worldWidth*worldHeight
pourcentageArbre = 0.2
pourcentageMiel = pourcentageArbre * 0.015

# set surface of displayed tiles (ie. nb of cells that are rendered) -- must be superior to worldWidth and worldHeight
viewWidth = 32 #32
viewHeight = 32 #32

scaleMultiplier = 0.25 # re-scaling of loaded images

objectMapLevels = 8 # number of levels for the objectMap. This determines how many objects you can pile upon one another.

# set scope of displayed tiles
xViewOffset = 0
yViewOffset = 0

addNoise = 1

maxFps = 30 # set up maximum number of frames-per-second

verbose = False # display message in console on/off
verboseFps = False # display FPS every once in a while



### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###


pygame.init()

debut()

pygame.key.set_repeat(5,5)

fpsClock = pygame.time.Clock()

screen = pygame.display.set_mode((screenWidth, screenHeight), DOUBLEBUF)


pygame.display.set_caption('Echo-System')

###

# spritesheet-specific -- as stored on the disk ==> !!! here, assume 128x111 with 64 pixels upper-surface !!!
# Values will be updated *after* image loading and *before* display starts
tileTotalWidth = 111  # width of tile image
tileTotalHeight = 128 # height of tile image
tileVisibleHeight = 64 # height "visible" part of the image, i.e. top part without subterranean part

###
"""
Et on les lie à des variables identifiants 
On chargera les images objectType[arbreId] 
Tel que objectType : la selection d'image
Et arbreId : le choix de l'image
"""

def loadImage(filename):
    image = pygame.image.load(filename).convert_alpha()
    image = pygame.transform.scale(image, (int(tileTotalWidth*scaleMultiplier), int(tileTotalHeight*scaleMultiplier)))
    return image

tileType = [
    loadImage('assets/basic111x128/platformerTile_05.png'), #water
    loadImage('assets/basic111x128/voxelTile_55.png'), # grass
    loadImage('assets/basic111x128/platformerTile_33.png'), # brick
    loadImage('assets/basic111x128/abstractTile_12.png'), # blue grass (?)
    loadImage('assets/basic111x128/abstractTile_09.png'), # grey brock
    loadImage('assets/basic111x128/platformerTile_04.png') #sand
]

objectType = [
    None, # default -- never drawn 0
    loadImage('assets/basic111x128/tree_small_NW_ret.png'), # normal tree 1
    loadImage('assets/basic111x128/blockHuge_N_ret.png'), # construction block 2
    loadImage('assets/other/fire.png'), # burning tree / fire 3
    loadImage('assets/other/honey.png'), #honey 4
    loadImage('assets/basic111x128/cacarbre1.png'),#cacarbre 5
    loadImage('assets/basic111x128/tronc.png'), #tronc 6
    loadImage('assets/basic111x128/tree_V.png'), #ARBRE DE LA VIE WSH 7
    loadImage('assets/basic111x128/caca.png') #cacaemote 8
]

agentType = [
    None, # default -- never drawn
    loadImage('assets/basic111x128/invader_ret.png'), # invader
    loadImage('assets/craftpix/Icons_04.png'), #fish
    loadImage('assets/other/ours.png'), #ours
    loadImage('assets/other/ourson.png') #ourson haribo
]

noObjectId = noAgentId = 0
waterId = 0
grassId = 1
treeId = 1
burningTreeId = 3
burnedTreeId = 6
honeyId = 4
invaderId = 1
fishId = 2
bearId = 3
blockId = 2
cacaId = 8
cacaArbreId = 5


###

# re-scale reference image size -- must be done *after* loading sprites
tileTotalWidth = tileTotalWidth * scaleMultiplier  # width of tile image, as stored in memory
tileTotalHeight = tileTotalHeight * scaleMultiplier # height of tile image, as stored in memory
tileVisibleHeight = tileVisibleHeight * scaleMultiplier # height "visible" part of the image, as stored in memory

heightMultiplier = tileTotalHeight/2 # should be less than (or equal to) tileTotalHeight

###

terrainMap = [x[:] for x in [[0] * worldWidth] * worldHeight]
heightMap  = [x[:] for x in [[0] * worldWidth] * worldHeight]
objectMap = [ [ [ 0 for i in range(worldWidth) ] for j in range(worldHeight) ] for k in range(objectMapLevels) ]
agentMap   = [x[:] for x in [[0] * worldWidth] * worldHeight]

###

# set initial position for display on screen
xScreenOffset = screenWidth/2 - tileTotalWidth/2
yScreenOffset = 3*tileTotalHeight # border. Could be 0.

###

# collection of agents 
agentsInformation = {
    'agents' : [],
    'fish_pheromones' : [x[:] for x in [[0] * worldWidth] * worldHeight],
    'salinite' : 0
}


honeyPos = []
treeList = []
burningTreeList = []
shitList = []
shitTreeList = []

### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###


def displayWelcomeMessage():

    print ("")
    print ("=-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-=")
    print ("=-=         Echo-System                         =-=")
    print ("=-=         LU2IN013                            =-=") 
    print ("=-=                                             =-=") 
    print ("=-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-=")
    print (">> v.",versionTag)
    print ("")

    print ("Screen resolution : (",screenWidth,",",screenHeight,")")
    print ("World surface     : (",worldWidth,",",worldHeight,")")
    print ("View surface      : (",viewWidth,",",viewHeight,")")
    print ("Verbose all       :",verbose)
    print ("Verbose fps       :",verboseFps)
    print ("Maximum fps       :",maxFps)
    print ("")

    print ("# Hotkeys:")
    print ("\tcursor keys : move around (use shift for tile-by-tile move)")
    print ("\tv           : verbose mode")
    print ("\tf           : display frames-per-second")
    print ("\to           : decrease view surface")
    print ("\tO           : increase view surface")
    print ("\tESC         : quit")
    print ("\tN           : change wave mode")
    print ("")

    return

def getWorldWidth():
    return worldWidth

def getWorldHeight():
    return worldHeight

def getViewWidth():
    return viewWidth

def getViewHeight():
    return viewHeight

def getTerrainAt(x,y):
    return terrainMap[y][x]

def setTerrainAt(x,y,type):
    terrainMap[y][x] = type

def getHeightAt(x,y):
    return heightMap[y][x]

def setHeightAt(x,y,height):
    heightMap[y][x] = height

def setHeightAt2(x,y,height): #version accumulative
    if heightMap[y][x]<height:
        heightMap[y][x] = height

def getObjectAt(x,y,level=0):
    if level < objectMapLevels:
        return objectMap[level][y][x]
    else:
        print ("[ERROR] getObjectMap(.) -- Cannot return object. Level does not exist.")
        return 0

def setObjectAt(x,y,type,level=0): # negative values are possible: invisible but tangible objects (ie. no display, collision)
    if level < objectMapLevels:
        objectMap[level][y][x] = type
    else:
        print ("[ERROR] setObjectMap(.) -- Cannot set object. Level does not exist.")
        return 0

def getAgentAt(x,y):
    return agentMap[y][x]

def setAgentAt(x,y,type):
    agentMap[y][x] = type

def getFishPheromones(x, y):
    return agentsInformation['fish_pheromones'][x][y]

def setFishPheromonesAt(x, y, ph):
    agentsInformation['fish_pheromones'][x][y] += ph 

def getMooreNeighborhood(x, y):
    neighborhood = {}
    for i in [-1, 0, 1]:
        for j in [-1, 0, 1]:
            if i != 0 and j != 0:
                neighborhood.update({getFishPheromones(i, j) : (x + i, y + j)})
    return neighborhood

def getInstanceAt(x, y):
    for i in agentsInformation['agents']:
        if i.x == x and i.y == y:
            return i
    
    return None



def getDistance(x1, y1, x2, y2):
    return math.sqrt((y2-y1)**2 + (x2-x1)**2)

def getSameKind(kind):
    population = 0
    for i in agentsInformation['agents']:
        if i.type == kind:
            population += 1
    return population

### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### Agents
###
###

class BasicAgent:
    ident = 0
    def __init__(self,imageId, x = None, y = None, energy = 10):
        self.type = imageId
        BasicAgent.ident = BasicAgent.ident + 1
        self.id = BasicAgent.ident
        self.dirX = [-1, 0, +1][randint(0,2)]
        self.dirY = [-1, 0, +1][randint(0,2)] 
        self.reset()
        if x is not None and y is not None:
            self.move2(x, y)
        self.energy = energy
        return

    def reset(self):
        self.x = randint(0,getWorldWidth()-1)
        self.y = randint(0,getWorldWidth()-1)
        while getTerrainAt(self.x,self.y) != 0 or getObjectAt(self.x,self.y) != 0 or getAgentAt(self.x,self.y) != 0:
            self.x = randint(0,getWorldWidth()-1)
            self.y = randint(0,getWorldHeight()-1)
        setAgentAt(self.x,self.y,self.type)
        return

    def move(self):
        pass 

    def move2(self,xNew,yNew):
        success = False
        if getObjectAt( (self.x+xNew+worldWidth)%worldWidth , (self.y+yNew+worldHeight)%worldHeight ) == 0 and getAgentAt(self.x,self.y) != 0: 
            setAgentAt( self.x, self.y, noAgentId)
            self.x = ( self.x + xNew + worldWidth ) % worldWidth
            self.y = ( self.y + yNew + worldHeight ) % worldHeight
            setAgentAt( self.x, self.y, self.type)
            success = True
        if verbose == True:
            if success == False and verbose:
                print ("agent of type ",str(self.type)," cannot move.")
            else:
                print ("agent of type ",str(self.type)," moved to (",self.x,",",self.y,")")
        return

    def getPosition(self):
        return (self.x,self.y)
    
    def getDirection(self):
        return (self.dirX, self.dirY)

    def getType(self):
        return self.type

    def reproduce(self):  
        for i in agentsInformation['agents']:
            for p in [-1, 0, 1]:
                for q in [-1, 0, 1]:
                    if i != self and i.type == self.type:
                        if (self.x + p, self.y + q) == (i.x, i.y):
                            #if self.energy > 0:
                            return (self.x + p, self.y + q)
        return (None, None)
    
    def killAgent(self):
        setAgentAt(self.x,self.y,noAgentId)
        agentsInformation['agents'].remove(self)
        del self
        return 

    def loseEnergy(self):
        self.energy -= CONCENTRATION*getSameKind(self.type)
    
    def setEnergy(self, x):
        self.energy = self.energy + x

 ######################   
    def setCheatCodeEnergy(self, min, energyBoost):
        if getSameKind(self.type) == min:
            for i in agentsInformation['agents']:
                if i.type == self.type:
                    i.energy += energyBoost 
            #agentsInformation['fish_pheromones'] = [x[:] for x in [[0] * worldWidth] * worldHeight]
        return 
 #######################

class Poisson(BasicAgent):
    fishEnergy = 30
    maxFish = round(CONCENTRATION*pourcentageArbre)//(3*size)
    minFish = round(CONCENTRATION*0.008)
    pReprodFish = 0.0005
    def __init__(self, imageId = 2, x = None, y = None):
        BasicAgent.__init__(self, imageId, x, y, Poisson.fishEnergy)

    def move(self):
        xNew = self.x
        yNew = self.y
        attempt = 5
        if random() < 0.5:
            xNew = ( self.x + [-1,+1][randint(0,1)] + getWorldWidth() ) % getWorldWidth()
            while getTerrainAt(xNew,self.y) == 1:
                xNew = ( self.x + [-1,+1][randint(0,1)] + getWorldWidth() ) % getWorldWidth()
                attempt = attempt - 1
                if attempt > 0:
                    return 
            
        else:
            yNew = ( self.y + [-1,+1][randint(0,1)] + getWorldHeight() ) % getWorldHeight()
            while (getTerrainAt(self.x,yNew) == 1):
                yNew = ( self.y + [-1,+1][randint(0,1)] + getWorldHeight() ) % getWorldHeight()
                attempt = attempt - 1
                if attempt > 0:
                    return
        
        if getObjectAt(xNew,yNew) in {waterId, cacaId} and getAgentAt(xNew,yNew) != fishId and getAgentAt(xNew, yNew) == noAgentId: #don't collide with object and an instance of same kind
            setAgentAt(self.x,self.y,noAgentId)
            self.x = xNew
            self.y = yNew
            setAgentAt(self.x,self.y,self.type)
            setFishPheromonesAt(self.x, self.y, 1)
            #self.eatCaca()
            #self.loseEnergy()
        if verbose == True:
            print ("agent of type ",str(self.type),"located at (",self.x,",",self.y,")")
        return

    def moveToMate(self):
        buffer = getMooreNeighborhood(self.x, self.y)
        max_pheromones = max(buffer.keys())
        xNew, yNew = buffer[max_pheromones]
        xNew = (xNew + getWorldWidth()) % getWorldWidth()
        yNew = (yNew + getWorldHeight()) % getWorldHeight()

        if getObjectAt(xNew,yNew) in {waterId, cacaId} and getTerrainAt(xNew,yNew) != 1 and getAgentAt(xNew, yNew) == noAgentId: # dont move if collide with object or is on land
            setAgentAt(self.x,self.y,noAgentId)
            self.x = xNew
            self.y = yNew
            setAgentAt(self.x,self.y,self.type)
            setFishPheromonesAt(self.x, self.y, 1)
            self.setCheatCodeEnergy(Poisson.minFish,Poisson.fishEnergy)
        if verbose == True:
            print ("agent of type ",str(self.type),"located at (",self.x,",",self.y,")")
        return


    """
    def moveToMate(self):
        buffer = getMooreNeighborhood(self.x, self.y)
        max_pheromones = max(buffer.keys())
        xNew, yNew = buffer[max_pheromones]
        disparait=True

        if (xNew>getWorldWidth() or xNew<0 or yNew>getWorldHeight() or yNew<0) and random() < (0.5):#ajouter a la proba le nombre de phero dans la map diviser 1000
            disparait=False

        xNew = (xNew + getWorldWidth()) % getWorldWidth()
        yNew = (yNew + getWorldHeight()) % getWorldHeight()
        if not disparait :
            if getObjectAt(xNew,yNew) == 0 and getTerrainAt(xNew,yNew) != 1 and getAgentAt(xNew,yNew) != fishId: # bouge si pas d'objet, ni de terre, ni d'autres agents
                setAgentAt(self.x,self.y,noAgentId)
                self.x = xNew
                self.y = yNew
                setAgentAt(self.x,self.y,self.type)
                setFishPheromonesAt(self.x, self.y, 1)
                self.loseEnergy()
            if verbose == True:
                print ("agent of type ",str(self.type),"located at (",self.x,",",self.y,")")
        else :
            pass
            #self.killAgent()
        return
    """

    def reproduce(self):  
        xNew, yNew = BasicAgent.reproduce(self)
        if (xNew is not None and yNew is not None and Poisson.maxFish > getSameKind(self.type)) or getSameKind(self.type) < Poisson.minFish and random() < Poisson.pReprodFish:
            newFish = Poisson(fishId)
            agentsInformation['agents'].append(newFish)
            self.energy = self.energy - 2
            if verbose == True:
                print ("agent of type ",str(self.type),"reproduced at (",self.x,",",self.y,")")
        return
    
    def eatCaca(self):
        if (self.x, self.y) in shitList:
            shitList.remove((self.x, self.y))
            setObjectAt(self.x, self.y, noObjectId)
            if verbose == True:
                print ("agent of type ",str(self.type),"ate at (",self.x,",",self.y,")")


class Ours(BasicAgent):
    maxBear = round(0.015*CONCENTRATION) 
    minBear = 5
    bearEnergy = 15
    pReprodBear = 0.5
    def __init__(self, imageId = 3, x = None, y = None):
        self.manger = -1
        super().__init__(imageId, x, y, Ours.bearEnergy)
        super().move2(getWorldWidth() // 2, getWorldHeight() // 2)
    
    def move(self):
        if getAgentAt(self.x, self.y) == fishId:
            self.eatFish()
        elif getObjectAt(self.x, self.y) == honeyId:
            self.eatHoney()

        xNew = self.x
        yNew = self.y
        if random() < 0.5:
            xNew = ( self.x + [-1,+1][randint(0,1)] + getWorldWidth() ) % getWorldWidth()
        else:
            yNew = ( self.y + [-1,+1][randint(0,1)] + getWorldHeight() ) % getWorldHeight()
        #can move anywhere
        setAgentAt(self.x,self.y,noAgentId)
        self.x = xNew
        self.y = yNew
        setAgentAt(self.x,self.y,self.type)
        self.loseEnergy()
        
        """
        if self.manger <= -1:
            if getAgentAt(self.x, self.y) == fishId:
                self.eatFish()
            elif getObjectAt(self.x, self.y) == honeyId:
                self.eatHoney()
        """
        if self.manger == 0:
            if getObjectAt(self.x, self.y) in {treeId,burnedTreeId}:
                setObjectAt(self.x, self.y, cacaArbreId)
                shitTreeList.append((self.x, self.y))
            else:
                setObjectAt(self.x, self.y, cacaId)
                shitList.append((self.x, self.y))
            if verbose == True:
                print ("agent of type ",str(self.type),"took a shit at (",self.x,",",self.y,")")
        if verbose == True:
            print ("agent of type ",str(self.type),"located at (",self.x,",",self.y,")")
        return
        
    
    def move2(self, xNew, yNew):
        if getAgentAt(self.x, self.y) == fishId:
            self.eatFish()
        elif getObjectAt(self.x, self.y) == honeyId:
            self.eatHoney()
        success = False
  
        setAgentAt( self.x, self.y, noAgentId)
        self.x = ( self.x + xNew + worldWidth ) % worldWidth
        self.y = ( self.y + yNew + worldHeight ) % worldHeight
        setAgentAt( self.x, self.y, self.type)
        success = True

        """
        if self.manger <= -1:
            if getAgentAt(self.x, self.y) == fishId:
                self.eatFish()
            elif getObjectAt(self.x, self.y) == honeyId:
                self.eatHoney()
        """
        if self.manger == 0:
            if getObjectAt(self.x, self.y) in {treeId,burnedTreeId}:
                setObjectAt(self.x, self.y, cacaArbreId)
                shitTreeList.append((self.x, self.y))
            else:
                setObjectAt(self.x, self.y, cacaId)
                shitList.append((self.x, self.y)) 
            if verbose == True:
                print ("agent of type ",str(self.type),"took a shit at (",self.x,",",self.y,")")
        if verbose == True:
            if success == False and verbose:
                print ("agent of type ",str(self.type)," cannot move.")
            else:
                print ("agent of type ",str(self.type)," moved to (",self.x,",",self.y,")")
        return
    
    
    def move3(self):
        
        if getAgentAt(self.x, self.y) == fishId:
            self.eatFish()
        elif getObjectAt(self.x, self.y) == honeyId:
            self.eatHoney()

        xNew = self.x
        yNew = self.y
        if random() < 0.5:
            self.dirX = [-1, 0, +1][randint(0,2)]
        else:
            self.dirY = [-1, 0, +1][randint(0,2)]
        xNew = ( self.x + self.dirX + getWorldWidth() ) % getWorldWidth()
        yNew = ( self.y + self.dirY + getWorldHeight() ) % getWorldHeight()
        #can move anywhere
        setAgentAt(self.x,self.y,noAgentId)
        self.x = xNew
        self.y = yNew
        setAgentAt(self.x,self.y,self.type)
        self.loseEnergy()
        
        """
        if self.manger <= -1:
            if getAgentAt(self.x, self.y) == fishId:
                self.eatFish()
            elif getObjectAt(self.x, self.y) == honeyId:
                self.eatHoney()
        """
        if self.manger == 0:
            if getObjectAt(self.x, self.y) in {treeId,burnedTreeId}:
                setObjectAt(self.x, self.y, cacaArbreId)
                shitTreeList.append((self.x, self.y))
            else:
                setObjectAt(self.x, self.y, cacaId)
                shitList.append((self.x, self.y))
            if verbose == True:
                print ("agent of type ",str(self.type),"took a shit at (",self.x,",",self.y,")")
        if verbose == True:
            print ("agent of type ",str(self.type),"located at (",self.x,",",self.y,")")
        return

    def reproduce(self):  
        xNew, yNew = BasicAgent.reproduce(self)
        if xNew is not None and yNew is not None and Ours.maxBear > getSameKind(self.type)or getSameKind(self.type) < Ours.minBear and random() < Ours.pReprodBear:
            newBear = Ours(bearId, xNew, yNew)
            agentsInformation['agents'].append(newBear)
            if verbose == True:
                print ("agent of type ",str(self.type),"reproduced at (",self.x,",",self.y,")")
        return
    
    def eatFish(self):
        for p in [-1, 0, 1]:
            for q in [-1, 0, 1]:
                if getAgentAt((self.x + p + getWorldWidth())%getWorldWidth(), (self.y + q + getWorldHeight())%getWorldHeight()) == fishId:
                    prey = getInstanceAt((self.x + p + getWorldWidth())%getWorldWidth(), (self.y + q + getWorldHeight())%getWorldHeight())
                    if prey is not None:
                        prey.killAgent()
                        self.setEnergy(1)
                        if self.manger < 0:
                            self.manger = 10
                        if verbose == True:
                            print ("agent of type ",str(self.type),"ate a fish at (",self.x,",",self.y,")")

    
    def eatHoney(self):
        for p in [-1, 0, 1]:
            for q in [-1, 0, 1]:
                if getObjectAt((self.x + p + getWorldWidth())%getWorldWidth(), (self.y + q + getWorldHeight())%getWorldHeight()) == honeyId:
                        self.energy += math.ceil(CONCENTRATION*pourcentageMiel)
                        if self.manger < 0:
                            self.manger = 10
                        if verbose == True:
                            print ("agent of type ",str(self.type),"ate honey at (",self.x,",",self.y,")")
    
    def getEnergy(self):
        print("Energie : ", self.energy)
        return
    
    def nearestFood(self):
        honeyX, honeyY = honeyPos[0]
        dist1 = getDistance(honeyX, honeyY, self.x, self.y)
        for i in honeyPos:
            posX, posY = i 
            dist1 = getDistance(honeyX, honeyY, self.x, self.y)
            dist2 = getDistance(posX, posY, self.x, self.y)
            if dist2 < dist1:
                honeyX, honeyY = posX, posY 
        

        fishX, fishY = 0, 0
        dist1 = getDistance(fishX, fishY, self.x, self.y)
        for i in agentsInformation['agents']:
            if i.type == fishId:
                dist1 = getDistance(fishX, fishY, self.x, self.y)
                dist2 = getDistance(i.x, i.y, self.x, self.y)
                if dist2 < dist1:
                    fishX, fishY = i.x, i.y 
        
        return min((honeyX, honeyY), (fishX, fishY))
    
    def moveToNearestFood(self):
        X, Y = self.nearestFood()
        tmpX = X 
        tmpY = Y  
        if tmpX > 0:
            if tmpY > 0:
                self.move2(1, 1)
            elif tmpY < 0 :
                self.move2(1, - 1)
            else:
                self.move2(1, 0 )
        elif tmpX == 0:
            if tmpY > 0:
                self.move2(0, 1)
            else:
                self.move2(0,-1)
        else:
            if tmpY > 0:
                self.move2(-1, 1)
            elif tmpY < 0 :
                self.move2(-1, -1)
            else:
                self.move2(-1, 0)       
        
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### AJOUTS ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###

def setCoord(x_offset, y_offset, terrain, hauteur):
    for x in range( len( terrain[0] ) ):
        for y in range( len( terrain ) ):
            setTerrainAt( x+x_offset, y+y_offset, terrain[x][y] )
            setHeightAt( x+x_offset, y+y_offset, hauteur[x][y] )
            setObjectAt( x+x_offset, y+y_offset, -1 ) # add a virtual object: not displayed, but used to forbid agent(s) to come here.

def setCoord2(x_offset, y_offset, terrain, hauteur):# version accumulative
    for x in range( len( terrain[0] ) ):
        for y in range( len( terrain ) ):
            if terrain[x][y]!=0:
                setTerrainAt( x+x_offset, y+y_offset, terrain[x][y] )
                setHeightAt2( x+x_offset, y+y_offset, hauteur[x][y] )
                setObjectAt( x+x_offset, y+y_offset, 0 ) # add a virtual object: not displayed, but used to forbid agent(s) to come here.


### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
            #SHAPE
# add squarre shape
carre = [
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
]
carreHauteur = [
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
]

# L shape
L = [
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
]
LHauteur = [
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
]
# I Shape
I = [
    [ 1, 1, 1, 1, 1 ],
    [ 0, 1, 1, 1, 0 ],
    [ 0, 0, 1, 0, 0 ],
    [ 0, 1, 1, 1, 0 ],
    [ 1, 1, 1, 1, 1 ],
]
IHauteur = [
    [ 1, 1, 1, 1, 1 ],
    [ 0, 1, 1, 1, 0 ],
    [ 0, 0, 1, 0, 0 ],
    [ 0, 1, 1, 1, 0 ],
    [ 1, 1, 1, 1, 1 ],
]
#Zshape
Z = [
    [ 1, 1, 1, 1, 1 ],
    [ 0, 0, 1, 1, 0 ],
    [ 0, 1, 1, 0, 0 ],
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 1, 1, 1 ],
]
ZHauteur = [
    [ 1, 1, 1, 1, 1 ],
    [ 0, 0, 1, 1, 0 ],
    [ 0, 1, 1, 0, 0 ],
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 1, 1, 1 ],
]
#E-shape

E = [
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 0, 0 ],
    [ 1, 1, 1, 1, 0 ],
    [ 1, 1, 1, 0, 0 ],
    [ 1, 1, 1, 1, 1 ],
]
EHauteur = [
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 0, 0 ],
    [ 1, 1, 1, 1, 0 ],
    [ 1, 1, 1, 0, 0 ],
    [ 1, 1, 1, 1, 1 ],
]
# add another pyramid-shape building with a tree on top
building2TerrainMap = [
    [ 0, 1, 1, 1, 0 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 0, 1, 1, 1, 0 ]
]
building2HeightMap = [
    [ 0, 1, 1, 1, 0 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 0, 1, 1, 1, 0 ]
]

patternmap =[(carre,carreHauteur),(L,LHauteur),(I,IHauteur),(Z,ZHauteur),(E,EHauteur),(building2TerrainMap,building2HeightMap)]

rotation =[[[0,0,0,0,1],
            [0,0,0,1,0],
            [0,0,1,0,0],
            [0,1,0,0,0],
            [1,0,0,0,0],],
            [[1,0,0,0,0],
            [0,1,0,0,0],
            [0,0,1,0,0],
            [0,0,0,1,0],
            [0,0,0,0,1],]]

#MULTIPLIE DES MATRIX UNIQUEMENT POUR MATRICE CARRE
def multMatrix(M1,M2):
    result=[[0 for i in range(len(M2))] for j in range(len(M2))]
    for i in range(len(M1)):
        for j in range(len(M2[0])):
            for k in range(len(M2)):
                result[i][j] += M1[i][k] * M2[k][j]
    return result
###########################################################################

def randCollePattern(offsetX,offsetY, listpattern) :
    patternTerrain,patternHauteur=listpattern[randint(0,len(listpattern)-1)] #on prend l'element et on defait le couple

    #opelem gauss colone
    randrotC=rotation[randint(0,1)] 
    patternTerrain,patternHauteur=multMatrix(patternTerrain,randrotC),multMatrix(patternHauteur,randrotC)

    #opelem gauss ligne
    randrotL=rotation[randint(0,1)] 
    patternTerrain,patternHauteur=multMatrix(randrotL,patternTerrain),multMatrix(randrotL,patternHauteur)

    #on colle le pattern sur la map
    setCoord2(offsetX, offsetY,patternTerrain,patternHauteur)
    return

def initWorld():
    global xAgent, yAgent

    #on prend un pattern au hasard et on colle au milieux de la map
    X=(worldHeight//2-1)
    Y=(worldWidth//2-1)
    for i in range(worldHeight//3): #c'est ici qu'on regle de ratio de terre
        #on repete l'operation factoriel taille de la map pour avoir une terre pleine
        #ile en forme de carre
        [randCollePattern(  (X+randint((-i) ,(i)))%(worldHeight-(5+3))+3 ,(Y+randint((-i) ,(i)))%(worldWidth-(5+3))+3 , patternmap) for y in range(2*i)] 
        #ile en forme d'etoile
        #[randCollePattern(  (X+i*[1,-1,0][randint(0,2)]+randint((-3),(3)))%(worldHeight-(5+3))+3 ,(Y+i*[1,-1,0][randint(0,2)]+randint((-3),(3)))%(worldWidth-(5+3))+3 , patternmap) for y in range(i)] 

    x_offset = 4
    y_offset = 13
    for x in range( len( building2TerrainMap[0] ) ):
        for y in range( len( building2TerrainMap ) ):
            setTerrainAt( x+x_offset, y+y_offset, building2TerrainMap[y][x] )
            setHeightAt( x+x_offset, y+y_offset, building2HeightMap[y][x] )
            setObjectAt( x+x_offset, y+y_offset, -1 ) # add a virtual object: not displayed, but used to forbid agent(s) to come here.
    setObjectAt( x_offset+3, y_offset+4, 7 )

    for i in range(Poisson.minFish):
        agentsInformation['agents'].append(Poisson(fishId))
    for i in range(Ours.minBear):
        agentsInformation['agents'].append(Ours(bearId))

    nbTrees =  math.ceil(CONCENTRATION*pourcentageArbre ) 
    #print("ARBRE:",nbTrees)
    for i in range(nbTrees):
        x = randint(0,getWorldWidth()-1)
        y = randint(0,getWorldHeight()-1)
        while getTerrainAt(x,y) != 1 and getObjectAt(x,y, 1) != 1:
            x = randint(0,getWorldWidth()-1)
            y = randint(0,getWorldHeight()-1)
        setObjectAt(x,y,treeId)
        treeList.append((x, y))
    """
    nbBurningTrees = 15
    for i in range(nbBurningTrees):
        x = randint(0,getWorldWidth()-1)
        y = randint(0,getWorldHeight()-1)
        while getTerrainAt(x,y) != 1 and getObjectAt(x,y, 1) != 1:
            x = randint(0,getWorldWidth()-1)
            y = randint(0,getWorldHeight()-1)
        setObjectAt(x, y,burningTreeId)
    """

    nbHoney = math.ceil(CONCENTRATION*pourcentageMiel)
    for i in range(nbHoney):
        x = randint(0,getWorldWidth()-1)
        y = randint(0,getWorldHeight()-1)
        while getTerrainAt(x,y) != 1 and getObjectAt(x,y, 1) != 1:
            x = randint(0,getWorldWidth()-1)
            y = randint(0,getWorldHeight()-1)
        setObjectAt(x,y,honeyId)
        honeyPos.append((x, y))

    
    

##

def stepWorld( it = 0 ):
    global xAgent, yAgent, xViewOffset, yViewOffset

    pygame.draw.rect(screen, (0,0,0), (0, 0, screenWidth, screenHeight), 0) # overkill - can be optimized. (most sprites are already "naturally" overwritten)
    

    for y in range(getViewHeight()):
        for x in range(getViewWidth()):
            # assume: north-is-upper-right

            xTile = ( xViewOffset + x + getWorldWidth() ) % getWorldWidth()
            yTile = ( yViewOffset + y + getWorldHeight() ) % getWorldHeight()

            heightNoise = -8 #en pixel (permet de reajuster le niveau de l'eau)

            if addNoise % 3 == 1: # mode1
                if terrainMap[yTile][xTile]==0:
                    # v1.
                    heightNoise = math.sin((it)/23+yTile) * math.sin((it)/7+xTile) * heightMultiplier/10 + math.cos((it)/17+yTile+xTile) * math.cos((it)/31+yTile) * heightMultiplier
                    heightNoise = math.sin((it)/199) * heightNoise
            elif addNoise % 3 == 2:
                if terrainMap[yTile][xTile]==0:
                    # v2.
                    heightNoise = math.sin((it)/13+yTile*19) * math.cos((it)/17+xTile*41) * heightMultiplier
                    heightNoise = math.sin((it)/199) * heightNoise


            height = getHeightAt( xTile , yTile ) * heightMultiplier + heightNoise

            xScreen = xScreenOffset + x * tileTotalWidth / 2 - y * tileTotalWidth / 2
            yScreen = yScreenOffset + y * tileVisibleHeight / 2 + x * tileVisibleHeight / 2 - height

            

            screen.blit( tileType[ getTerrainAt( xTile , yTile ) ] , (xScreen, yScreen)) # display terrain

            for level in range(objectMapLevels):
                if getObjectAt( xTile , yTile , level)  > 0: # object on terrain?
                    screen.blit( objectType[ getObjectAt( xTile , yTile, level) ] , (xScreen, yScreen - heightMultiplier*(level+1) ))

            if getAgentAt( xTile, yTile ) != 0: # agent on terrain?
                screen.blit( agentType[ getAgentAt( xTile, yTile ) ] , (xScreen, yScreen - heightMultiplier ))

    return

def stepAgents(it = 0):
    # move agent
    if it % (maxFps/10) == 0:
        shuffle(agentsInformation['agents']) # shuffle agents in in-place (i.e. agents is modified)
        
        for a in agentsInformation['agents']:   
            if a.type == fishId and random() < 0.5:
                a.moveToMate()
            else:
                if a.type == bearId:
                    a.manger-=1
                    
                    if a.manger <= 0:
                        a.moveToNearestFood()
                        #continue
                    
                    if a.manger > 0:
                        a.move3()
                        continue
                    
                a.move()
            #if random() < 0.08:
            a.reproduce()
    return
### ### ### ### ### ### ### #### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### FIRE ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### #### ### ### ### ### ### ### ### ###

#firstFire = False 
#xFire, yFire = None, None

def noMoreObject(obj, level = 1):
    boolean = True 
    for i in range(getWorldWidth()):
        for j in range(getWorldHeight()):
            if getObjectAt(i, j, level) == obj:
                boolean = False
    return boolean

"""
def spreadFire(x, y):
    treeNeighbors = []
    for i in [-1, 0, 1]:
        for j in [-1, 0, 1]:
            if i == 0 and j == 0:
                continue
            if getObjectAt(x+i, y+j, 1) in {1, 5}:#arbre caca ou normal
                setObjectAt(x+i, y+j, burningTreeId)
                treeNeighbors.append((x+i, y+j))
    return treeNeighbors

def neighborsFire(x, y, rayon = 1):
    treeNeighbors = []
    for i in range(-rayon, rayon+1):
        for j in range(-rayon, rayon+1):
            if i == 0 and j == 0: #cas où on tombe sur notre case actuelle, on saute !
                continue
            xNeighbor = (x + i + getWorldWidth()) % getWorldWidth()
            yNeighbor = (y + j + getWorldHeight()) % getWorldHeight()
            treeNeighbors.append((xNeighbor, yNeighbor))
    return treeNeighbors 
"""

def startFire():
    """
    x = randint(0,getWorldWidth()-1)
    y = randint(0,getWorldHeight()-1)
    while getTerrainAt(x,y) != grassId and getObjectAt(x,y,1) != treeId:
        x = randint(0,getWorldWidth()-1)
        y = randint(0,getWorldHeight()-1)
    """
    if len(treeList) > 0:
        shuffle(treeList)
        x,y=treeList[0]
        setObjectAt(x,y,noObjectId)
        setObjectAt(x,y,burningTreeId)
        treeList.remove((x, y))
        burningTreeList.append((x, y))
        return x, y 

def startFire2(x, y):
    setObjectAt(x,y,noObjectId)
    setObjectAt(x,y,burningTreeId)
    treeList.remove((x, y))
    burningTreeList.append((x, y))
    return x, y 

def spreadFire(rayon = 2):
    moore = {i for i in range(-rayon,rayon+1)}
    copyTree = copy.deepcopy(treeList)
    copyBTree = copy.deepcopy(burningTreeList)

    newBurningTreeList = []
    for i1, i2 in copyBTree:
        for j1, j2 in copyTree:
            if j1-i1 in moore and j2-i2 in moore :
                x,y=startFire2(j1, j2)
                copyTree.remove((x,y))
                newBurningTreeList.append((x, y))
    #on remplace tous les arbre qui brule par des arbre eteint.
    for x,y in copyBTree:
        setObjectAt(x,y,burnedTreeId)

    burningTreeList.clear()
    return newBurningTreeList
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### COMPTEUR ### ### ### ### ### ### ### ##
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###

def MajScore(font,it):
    a=getSameKind(bearId)
    b=getSameKind(fishId)
    c=len(treeList)
    ScOurs = font.render(f"Nb Ours : {a} / {Ours.maxBear}", True, (255, 255, 255))
    screen.blit(ScOurs, (0, 0))
    ScFish = font.render(f"Nb Poisson : {b} / {Poisson.maxFish}", True, (255, 255, 255))
    screen.blit(ScFish, (0, 20))
    ScArbre= font.render(f"Nb Arbre : {c} / {NBArbre}", True, (255, 255, 255))
    screen.blit(ScArbre,(0,40))
    csvappend(filename,[[it, a,b,c]])

def Fin(font):
    affiche = font.render(f"Game Over", True, (255, 255, 255))
    screen.blit(affiche, (((screenWidth-6*37)/2), 2*37))

def Pause():
    pause=True
    
    while pause==True:
        for event in pygame.event.get():
            #quitte la simu quand on veut
            if event.type == QUIT:
                pygame.quit()
                sys.exit()
            if event.type == KEYUP:
                #idem
                if event.key == K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                #barra space: pour dépause
                if event.key == K_SPACE:
                    pause=False



### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###

timestamp = datetime.datetime.now().timestamp()

displayWelcomeMessage()

initWorld()
NBArbre=len(treeList)
font = pygame.font.SysFont(None, 25)
font2= pygame.font.SysFont(None, 60)
print ("initWorld:",datetime.datetime.now().timestamp()-timestamp,"second(s)")
timeStampStart = timeStamp = datetime.datetime.now().timestamp()

it = itStamp = 0

userExit = False
Affichage=False
while userExit == False:
    if it != 0 and it % 100 == 0 and verboseFps:
        print ("[fps] ", ( it - itStamp ) / ( datetime.datetime.now().timestamp()-timeStamp ) )
        timeStamp = datetime.datetime.now().timestamp()
        itStamp = it

    #screen.blit(pygame.font.render(str(currentFps), True, (255,255,255)), (screenWidth-100, screenHeight-50))

    stepWorld(it)

    if treeList==[] and burningTreeList ==[]:#condition de game over
        Fin(font2)
    else:
        stepAgents(it)

    #if getSameKind(fishId) == 0:
    #setFire()
    if random() < (len(shitList) + len(shitTreeList)) / (100*len(treeList)+1):
        startFire()
    if(it%150==0):
        burningTreeList =spreadFire()

    ####################Key COMMAND######################
    # continuous stroke
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT] and not ( keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] ) and xViewOffset > 0:
        xViewOffset  = (xViewOffset - 1 + getWorldWidth() ) % getWorldWidth()
        if verbose:
            print("View at (",xViewOffset ,",",yViewOffset,")")
    elif keys[pygame.K_RIGHT] and not ( keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] ) and xViewOffset + viewWidth < getWorldWidth():
        xViewOffset = (xViewOffset + 1 ) % getWorldWidth()
        if verbose:
            print("View at (",xViewOffset ,",",yViewOffset,")")
    elif keys[pygame.K_DOWN] and not ( keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] ) and (yViewOffset + viewHeight < getWorldHeight()):
        yViewOffset = (yViewOffset + 1 )
        if verbose:
            print("View at (",xViewOffset,",",yViewOffset,")")
    elif keys[pygame.K_UP] and not ( keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] ) and yViewOffset > 0:
        yViewOffset = (yViewOffset - 1 + getWorldHeight() ) % getWorldHeight()
        if verbose:
            print("View at (",xViewOffset,",",yViewOffset,")")

    # single stroke
    for event in pygame.event.get():
        #condition d'arret
        if event.type == QUIT:
            pygame.quit()
            sys.exit()
        #si on relache le bouton
        if event.type == KEYUP:
            #echap: pour sortir du jeux
            if event.key == K_ESCAPE:
                userExit = True
            #barra space: pour pause
            elif event.key == K_SPACE:
                Pause()
            #Shit+n: pour changer les vagues
            elif event.key == pygame.K_n and pygame.key.get_mods() & pygame.KMOD_SHIFT:
                addNoise +=1
                print ("noise is",addNoise%3==0)
            #shift+a: pour mettre l'affichage
            elif pygame.key.get_mods() & pygame.KMOD_SHIFT and event.key == pygame.K_a:
                Affichage=not Affichage
            #s: prend des screenshots
            elif event.key == pygame.K_s:
                pygame.image.save(screen, "capture"+str(it)+".png")
            #v: pour verbose (afficher les details)
            elif event.key == pygame.K_v:
                verbose = not(verbose)
                print ("verbose is",verbose)
            #f: affiche les fps (toutes les 100 iteration)
            elif event.key == pygame.K_f:
                verboseFps = not(verboseFps)
                print ("verbose FPS is",verboseFps)
            #fleche: les direction de la camera
            elif event.key == pygame.K_LEFT and pygame.key.get_mods() & pygame.KMOD_SHIFT and xViewOffset > 0:
                xViewOffset  = (xViewOffset - 1 + getWorldWidth() ) % getWorldWidth()
                if verbose:
                    print("View at (",xViewOffset ,",",yViewOffset,")")
            elif event.key == pygame.K_RIGHT and pygame.key.get_mods() & pygame.KMOD_SHIFT and xViewOffset + viewWidth < getWorldWidth() :
                xViewOffsevt = (xViewOffset + 1 ) % getWorldWidth()
                if verbose:
                    print("View at (",xViewOffset ,",",yViewOffset,")")
            elif event.key == pygame.K_DOWN and pygame.key.get_mods() & pygame.KMOD_SHIFT and yViewOffset + viewHeight < getWorldHeight():
                yViewOffset = (yViewOffset + 1 + getWorldHeight()) % getWorldHeight() 
                if verbose:
                    print("View at (",xViewOffset,",",yViewOffset,")")
            elif event.key == pygame.K_UP and pygame.key.get_mods() & pygame.KMOD_SHIFT and yViewOffset > 0 :
                yViewOffset = (yViewOffset - 1 + getWorldHeight() ) % getWorldHeight()
                if verbose:
                    print("View at (",xViewOffset,",",yViewOffset,")")
            #SHIFT+o: aggrandi le nombre de case mais pas de zoom et/ou dezoom
            elif event.key == pygame.K_o and not( pygame.key.get_mods() & pygame.KMOD_SHIFT ) :
                if viewWidth > 1:
                    viewWidth = viewWidth - 1
                    viewHeight = viewHeight - 1
                if verbose:
                    print ("View surface is (",viewWidth,",",viewHeight,")")
            #o: retreci le nombre de case du monde!
            elif event.key == pygame.K_o and pygame.key.get_mods() & pygame.KMOD_SHIFT:
                if viewWidth < worldWidth :
                    viewWidth = viewWidth + 1
                    viewHeight = viewHeight + 1
                if verbose:
                    print ("View surface is (",viewWidth,",",viewHeight,")")
    ##################FIN KEY COMMAND#########################################
    if Affichage :
        MajScore(font, it)
    pygame.display.flip()
    
    fpsClock.tick(maxFps) # recommended: 30 fps

    it += 1
    

fps = it / ( datetime.datetime.now().timestamp()-timeStampStart )
print ("[Quit] (", fps,"frames per second )")

pygame.quit()
sys.exit()# 
# Authors : Lili ZHENG and Emilie LIN
# 
# Based on: World of Isotiles from nicolas.bredeche(at)sorbonne-universite.fr
#
# Started: 2018-11-17
# purpose: basic code developped for teaching artificial life and ecological simulation at Sorbonne Univ. (SU)
# couse: L2, 2i013 Projet, "Vie Artificielle"
# licence: CC-BY-SA
#
# Credits for third party resources used in this project:
# - Assets: https://www.kenney.nl/ (great assets by Kenney Vleugels with *public domain license*)
#           https://craftpix.net/file-licenses/ 
#           <a href="https://fr.freepik.com/vecteurs-libre/ruche-abeille-style-dessin-anime-conception-illustration-brindille_36611128.htm#query=miel&position=13&from_view=search&track=sph">Image de logturnal</a> sur Freepik
# - https://www.uihere.com/free-cliparts/space-invaders-extreme-2-video-game-arcade-game-8-bit-space-invaders-3996521
#
# Random bookmarks:
# - scaling images: https://stackoverflow.com/questions/43196126/how-do-you-scale-a-design-resolution-to-other-resolutions-with-pygame
# - thoughts on grid worlds: http://www-cs-students.stanford.edu/~amitp/game-programming/grids/
# - key pressed? https://stackoverflow.com/questions/16044229/how-to-get-keyboard-input-in-pygame
# - basic example to display tiles: https://stackoverflow.com/questions/20629885/how-to-render-an-isometric-tile-based-world-in-python
# - pygame key codes: https://www.pygame.org/docs/ref/key.html
# - pygame capture key combination: https://stackoverflow.com/questions/24923078/python-keydown-combinations-ctrl-key-or-shift-key
# - methods to initialize a 2D array: https://stackoverflow.com/questions/2397141/how-to-initialize-a-two-dimensional-array-in-python
# - bug with SysFont - cf. https://www.reddit.com/r/pygame/comments/1fhq6d/pygamefontsysfont_causes_my_script_to_freeze_why/
#       myfont = pygame.font.SysFont(pygame.font.get_default_font(), 16)
#       myText = myfont.render("Hello, World", True, (0, 128, 0))
#       screen.blit(myText, (screenWidth/2 - text.get_width() / 2, screenHeight/2 - text.get_height() / 2))
#       ... will fail.

import sys
import datetime
from random import *
import math
import time
import copy
from Launcher import debut
import pygame
from pygame.locals import *
import csv
from cvsWriter import csvappend,csvwrite

filename = sys.argv[1] #le fichier entre en param 
#Creation entete du fichier et vide le fichier
csvwrite(filename, [["#it",'Ours', 'Poisson', 'Arbre']])

versionTag = "2023-03-19_3h03"

### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###

# display screen dimensions
screenWidth = 930 #930
screenHeight = 640 #640
size=1 #valeur compris entre 1,2
# world dimensions (ie. nb of cells in total)
worldWidth = 32*size
worldHeight = 32*size

# concentration de map pour un multiple de 32
# après avoir fait un echantillonage, on obtient une equation du type ax = y 
# avec x la taille de la map, a le coef directeur et y la concentration terre/map
CONCENTRATION = 1559/(32**2 * 2)*worldWidth*worldHeight
pourcentageArbre = 0.2
pourcentageMiel = pourcentageArbre * 0.015

# set surface of displayed tiles (ie. nb of cells that are rendered) -- must be superior to worldWidth and worldHeight
viewWidth = 32 #32
viewHeight = 32 #32

scaleMultiplier = 0.25 # re-scaling of loaded images

objectMapLevels = 8 # number of levels for the objectMap. This determines how many objects you can pile upon one another.

# set scope of displayed tiles
xViewOffset = 0
yViewOffset = 0

addNoise = 1

maxFps = 30 # set up maximum number of frames-per-second

verbose = False # display message in console on/off
verboseFps = False # display FPS every once in a while



### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###


pygame.init()

debut()

pygame.key.set_repeat(5,5)

fpsClock = pygame.time.Clock()

screen = pygame.display.set_mode((screenWidth, screenHeight), DOUBLEBUF)


pygame.display.set_caption('Echo-System')

###

# spritesheet-specific -- as stored on the disk ==> !!! here, assume 128x111 with 64 pixels upper-surface !!!
# Values will be updated *after* image loading and *before* display starts
tileTotalWidth = 111  # width of tile image
tileTotalHeight = 128 # height of tile image
tileVisibleHeight = 64 # height "visible" part of the image, i.e. top part without subterranean part

###
"""
Et on les lie à des variables identifiants 
On chargera les images objectType[arbreId] 
Tel que objectType : la selection d'image
Et arbreId : le choix de l'image
"""

def loadImage(filename):
    image = pygame.image.load(filename).convert_alpha()
    image = pygame.transform.scale(image, (int(tileTotalWidth*scaleMultiplier), int(tileTotalHeight*scaleMultiplier)))
    return image

tileType = [
    loadImage('assets/basic111x128/platformerTile_05.png'), #water
    loadImage('assets/basic111x128/voxelTile_55.png'), # grass
    loadImage('assets/basic111x128/platformerTile_33.png'), # brick
    loadImage('assets/basic111x128/abstractTile_12.png'), # blue grass (?)
    loadImage('assets/basic111x128/abstractTile_09.png'), # grey brock
    loadImage('assets/basic111x128/platformerTile_04.png') #sand
]

objectType = [
    None, # default -- never drawn 0
    loadImage('assets/basic111x128/tree_small_NW_ret.png'), # normal tree 1
    loadImage('assets/basic111x128/blockHuge_N_ret.png'), # construction block 2
    loadImage('assets/other/fire.png'), # burning tree / fire 3
    loadImage('assets/other/honey.png'), #honey 4
    loadImage('assets/basic111x128/cacarbre1.png'),#cacarbre 5
    loadImage('assets/basic111x128/tronc.png'), #tronc 6
    loadImage('assets/basic111x128/tree_V.png'), #ARBRE DE LA VIE WSH 7
    loadImage('assets/basic111x128/caca.png') #cacaemote 8
]

agentType = [
    None, # default -- never drawn
    loadImage('assets/basic111x128/invader_ret.png'), # invader
    loadImage('assets/craftpix/Icons_04.png'), #fish
    loadImage('assets/other/ours.png'), #ours
    loadImage('assets/other/ourson.png') #ourson haribo
]

noObjectId = noAgentId = 0
waterId = 0
grassId = 1
treeId = 1
burningTreeId = 3
burnedTreeId = 6
honeyId = 4
invaderId = 1
fishId = 2
bearId = 3
blockId = 2
cacaId = 8
cacaArbreId = 5


###

# re-scale reference image size -- must be done *after* loading sprites
tileTotalWidth = tileTotalWidth * scaleMultiplier  # width of tile image, as stored in memory
tileTotalHeight = tileTotalHeight * scaleMultiplier # height of tile image, as stored in memory
tileVisibleHeight = tileVisibleHeight * scaleMultiplier # height "visible" part of the image, as stored in memory

heightMultiplier = tileTotalHeight/2 # should be less than (or equal to) tileTotalHeight

###

terrainMap = [x[:] for x in [[0] * worldWidth] * worldHeight]
heightMap  = [x[:] for x in [[0] * worldWidth] * worldHeight]
objectMap = [ [ [ 0 for i in range(worldWidth) ] for j in range(worldHeight) ] for k in range(objectMapLevels) ]
agentMap   = [x[:] for x in [[0] * worldWidth] * worldHeight]

###

# set initial position for display on screen
xScreenOffset = screenWidth/2 - tileTotalWidth/2
yScreenOffset = 3*tileTotalHeight # border. Could be 0.

###

# collection of agents 
agentsInformation = {
    'agents' : [],
    'fish_pheromones' : [x[:] for x in [[0] * worldWidth] * worldHeight],
    'salinite' : 0
}


honeyPos = []
treeList = []
burningTreeList = []
shitList = []
shitTreeList = []

### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###


def displayWelcomeMessage():

    print ("")
    print ("=-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-=")
    print ("=-=         Echo-System                         =-=")
    print ("=-=         LU2IN013                            =-=") 
    print ("=-=                                             =-=") 
    print ("=-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-=")
    print (">> v.",versionTag)
    print ("")

    print ("Screen resolution : (",screenWidth,",",screenHeight,")")
    print ("World surface     : (",worldWidth,",",worldHeight,")")
    print ("View surface      : (",viewWidth,",",viewHeight,")")
    print ("Verbose all       :",verbose)
    print ("Verbose fps       :",verboseFps)
    print ("Maximum fps       :",maxFps)
    print ("")

    print ("# Hotkeys:")
    print ("\tcursor keys : move around (use shift for tile-by-tile move)")
    print ("\tv           : verbose mode")
    print ("\tf           : display frames-per-second")
    print ("\to           : decrease view surface")
    print ("\tO           : increase view surface")
    print ("\tESC         : quit")
    print ("\tN           : change wave mode")
    print ("")

    return

def getWorldWidth():
    return worldWidth

def getWorldHeight():
    return worldHeight

def getViewWidth():
    return viewWidth

def getViewHeight():
    return viewHeight

def getTerrainAt(x,y):
    return terrainMap[y][x]

def setTerrainAt(x,y,type):
    terrainMap[y][x] = type

def getHeightAt(x,y):
    return heightMap[y][x]

def setHeightAt(x,y,height):
    heightMap[y][x] = height

def setHeightAt2(x,y,height): #version accumulative
    if heightMap[y][x]<height:
        heightMap[y][x] = height

def getObjectAt(x,y,level=0):
    if level < objectMapLevels:
        return objectMap[level][y][x]
    else:
        print ("[ERROR] getObjectMap(.) -- Cannot return object. Level does not exist.")
        return 0

def setObjectAt(x,y,type,level=0): # negative values are possible: invisible but tangible objects (ie. no display, collision)
    if level < objectMapLevels:
        objectMap[level][y][x] = type
    else:
        print ("[ERROR] setObjectMap(.) -- Cannot set object. Level does not exist.")
        return 0

def getAgentAt(x,y):
    return agentMap[y][x]

def setAgentAt(x,y,type):
    agentMap[y][x] = type

def getFishPheromones(x, y):
    return agentsInformation['fish_pheromones'][x][y]

def setFishPheromonesAt(x, y, ph):
    agentsInformation['fish_pheromones'][x][y] += ph 

def getMooreNeighborhood(x, y):
    neighborhood = {}
    for i in [-1, 0, 1]:
        for j in [-1, 0, 1]:
            if i != 0 and j != 0:
                neighborhood.update({getFishPheromones(i, j) : (x + i, y + j)})
    return neighborhood

def getInstanceAt(x, y):
    for i in agentsInformation['agents']:
        if i.x == x and i.y == y:
            return i
    
    return None



def getDistance(x1, y1, x2, y2):
    return math.sqrt((y2-y1)**2 + (x2-x1)**2)

def getSameKind(kind):
    population = 0
    for i in agentsInformation['agents']:
        if i.type == kind:
            population += 1
    return population

### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### Agents
###
###

class BasicAgent:
    ident = 0
    def __init__(self,imageId, x = None, y = None, energy = 10):
        self.type = imageId
        BasicAgent.ident = BasicAgent.ident + 1
        self.id = BasicAgent.ident
        self.dirX = [-1, 0, +1][randint(0,2)]
        self.dirY = [-1, 0, +1][randint(0,2)] 
        self.reset()
        if x is not None and y is not None:
            self.move2(x, y)
        self.energy = energy
        return

    def reset(self):
        self.x = randint(0,getWorldWidth()-1)
        self.y = randint(0,getWorldWidth()-1)
        while getTerrainAt(self.x,self.y) != 0 or getObjectAt(self.x,self.y) != 0 or getAgentAt(self.x,self.y) != 0:
            self.x = randint(0,getWorldWidth()-1)
            self.y = randint(0,getWorldHeight()-1)
        setAgentAt(self.x,self.y,self.type)
        return

    def move(self):
        pass 

    def move2(self,xNew,yNew):
        success = False
        if getObjectAt( (self.x+xNew+worldWidth)%worldWidth , (self.y+yNew+worldHeight)%worldHeight ) == 0 and getAgentAt(self.x,self.y) != 0: 
            setAgentAt( self.x, self.y, noAgentId)
            self.x = ( self.x + xNew + worldWidth ) % worldWidth
            self.y = ( self.y + yNew + worldHeight ) % worldHeight
            setAgentAt( self.x, self.y, self.type)
            success = True
        if verbose == True:
            if success == False and verbose:
                print ("agent of type ",str(self.type)," cannot move.")
            else:
                print ("agent of type ",str(self.type)," moved to (",self.x,",",self.y,")")
        return

    def getPosition(self):
        return (self.x,self.y)
    
    def getDirection(self):
        return (self.dirX, self.dirY)

    def getType(self):
        return self.type

    def reproduce(self):  
        for i in agentsInformation['agents']:
            for p in [-1, 0, 1]:
                for q in [-1, 0, 1]:
                    if i != self and i.type == self.type:
                        if (self.x + p, self.y + q) == (i.x, i.y):
                            #if self.energy > 0:
                            return (self.x + p, self.y + q)
        return (None, None)
    
    def killAgent(self):
        setAgentAt(self.x,self.y,noAgentId)
        agentsInformation['agents'].remove(self)
        del self
        return 

    def loseEnergy(self):
        self.energy -= CONCENTRATION*getSameKind(self.type)
    
    def setEnergy(self, x):
        self.energy = self.energy + x

 ######################   
    def setCheatCodeEnergy(self, min, energyBoost):
        if getSameKind(self.type) == min:
            for i in agentsInformation['agents']:
                if i.type == self.type:
                    i.energy += energyBoost 
            #agentsInformation['fish_pheromones'] = [x[:] for x in [[0] * worldWidth] * worldHeight]
        return 
 #######################

class Poisson(BasicAgent):
    fishEnergy = 30
    maxFish = round(CONCENTRATION*pourcentageArbre)//(3*size)
    minFish = round(CONCENTRATION*0.008)
    pReprodFish = 0.0005
    def __init__(self, imageId = 2, x = None, y = None):
        BasicAgent.__init__(self, imageId, x, y, Poisson.fishEnergy)

    def move(self):
        xNew = self.x
        yNew = self.y
        attempt = 5
        if random() < 0.5:
            xNew = ( self.x + [-1,+1][randint(0,1)] + getWorldWidth() ) % getWorldWidth()
            while getTerrainAt(xNew,self.y) == 1:
                xNew = ( self.x + [-1,+1][randint(0,1)] + getWorldWidth() ) % getWorldWidth()
                attempt = attempt - 1
                if attempt > 0:
                    return 
            
        else:
            yNew = ( self.y + [-1,+1][randint(0,1)] + getWorldHeight() ) % getWorldHeight()
            while (getTerrainAt(self.x,yNew) == 1):
                yNew = ( self.y + [-1,+1][randint(0,1)] + getWorldHeight() ) % getWorldHeight()
                attempt = attempt - 1
                if attempt > 0:
                    return
        
        if getObjectAt(xNew,yNew) in {waterId, cacaId} and getAgentAt(xNew,yNew) != fishId and getAgentAt(xNew, yNew) == noAgentId: #don't collide with object and an instance of same kind
            setAgentAt(self.x,self.y,noAgentId)
            self.x = xNew
            self.y = yNew
            setAgentAt(self.x,self.y,self.type)
            setFishPheromonesAt(self.x, self.y, 1)
            #self.eatCaca()
            #self.loseEnergy()
        if verbose == True:
            print ("agent of type ",str(self.type),"located at (",self.x,",",self.y,")")
        return

    def moveToMate(self):
        buffer = getMooreNeighborhood(self.x, self.y)
        max_pheromones = max(buffer.keys())
        xNew, yNew = buffer[max_pheromones]
        xNew = (xNew + getWorldWidth()) % getWorldWidth()
        yNew = (yNew + getWorldHeight()) % getWorldHeight()

        if getObjectAt(xNew,yNew) in {waterId, cacaId} and getTerrainAt(xNew,yNew) != 1 and getAgentAt(xNew, yNew) == noAgentId: # dont move if collide with object or is on land
            setAgentAt(self.x,self.y,noAgentId)
            self.x = xNew
            self.y = yNew
            setAgentAt(self.x,self.y,self.type)
            setFishPheromonesAt(self.x, self.y, 1)
            self.setCheatCodeEnergy(Poisson.minFish,Poisson.fishEnergy)
        if verbose == True:
            print ("agent of type ",str(self.type),"located at (",self.x,",",self.y,")")
        return


    """
    def moveToMate(self):
        buffer = getMooreNeighborhood(self.x, self.y)
        max_pheromones = max(buffer.keys())
        xNew, yNew = buffer[max_pheromones]
        disparait=True

        if (xNew>getWorldWidth() or xNew<0 or yNew>getWorldHeight() or yNew<0) and random() < (0.5):#ajouter a la proba le nombre de phero dans la map diviser 1000
            disparait=False

        xNew = (xNew + getWorldWidth()) % getWorldWidth()
        yNew = (yNew + getWorldHeight()) % getWorldHeight()
        if not disparait :
            if getObjectAt(xNew,yNew) == 0 and getTerrainAt(xNew,yNew) != 1 and getAgentAt(xNew,yNew) != fishId: # bouge si pas d'objet, ni de terre, ni d'autres agents
                setAgentAt(self.x,self.y,noAgentId)
                self.x = xNew
                self.y = yNew
                setAgentAt(self.x,self.y,self.type)
                setFishPheromonesAt(self.x, self.y, 1)
                self.loseEnergy()
            if verbose == True:
                print ("agent of type ",str(self.type),"located at (",self.x,",",self.y,")")
        else :
            pass
            #self.killAgent()
        return
    """

    def reproduce(self):  
        xNew, yNew = BasicAgent.reproduce(self)
        if (xNew is not None and yNew is not None and Poisson.maxFish > getSameKind(self.type)) or getSameKind(self.type) < Poisson.minFish and random() < Poisson.pReprodFish:
            newFish = Poisson(fishId)
            agentsInformation['agents'].append(newFish)
            self.energy = self.energy - 2
            if verbose == True:
                print ("agent of type ",str(self.type),"reproduced at (",self.x,",",self.y,")")
        return
    
    def eatCaca(self):
        if (self.x, self.y) in shitList:
            shitList.remove((self.x, self.y))
            setObjectAt(self.x, self.y, noObjectId)
            if verbose == True:
                print ("agent of type ",str(self.type),"ate at (",self.x,",",self.y,")")


class Ours(BasicAgent):
    maxBear = round(0.015*CONCENTRATION) 
    minBear = 5
    bearEnergy = 15
    pReprodBear = 0.5
    def __init__(self, imageId = 3, x = None, y = None):
        self.manger = -1
        super().__init__(imageId, x, y, Ours.bearEnergy)
        super().move2(getWorldWidth() // 2, getWorldHeight() // 2)
    
    def move(self):
        if getAgentAt(self.x, self.y) == fishId:
            self.eatFish()
        elif getObjectAt(self.x, self.y) == honeyId:
            self.eatHoney()

        xNew = self.x
        yNew = self.y
        if random() < 0.5:
            xNew = ( self.x + [-1,+1][randint(0,1)] + getWorldWidth() ) % getWorldWidth()
        else:
            yNew = ( self.y + [-1,+1][randint(0,1)] + getWorldHeight() ) % getWorldHeight()
        #can move anywhere
        setAgentAt(self.x,self.y,noAgentId)
        self.x = xNew
        self.y = yNew
        setAgentAt(self.x,self.y,self.type)
        self.loseEnergy()
        
        """
        if self.manger <= -1:
            if getAgentAt(self.x, self.y) == fishId:
                self.eatFish()
            elif getObjectAt(self.x, self.y) == honeyId:
                self.eatHoney()
        """
        if self.manger == 0:
            if getObjectAt(self.x, self.y) in {treeId,burnedTreeId}:
                setObjectAt(self.x, self.y, cacaArbreId)
                shitTreeList.append((self.x, self.y))
            else:
                setObjectAt(self.x, self.y, cacaId)
                shitList.append((self.x, self.y))
            if verbose == True:
                print ("agent of type ",str(self.type),"took a shit at (",self.x,",",self.y,")")
        if verbose == True:
            print ("agent of type ",str(self.type),"located at (",self.x,",",self.y,")")
        return
        
    
    def move2(self, xNew, yNew):
        if getAgentAt(self.x, self.y) == fishId:
            self.eatFish()
        elif getObjectAt(self.x, self.y) == honeyId:
            self.eatHoney()
        success = False
  
        setAgentAt( self.x, self.y, noAgentId)
        self.x = ( self.x + xNew + worldWidth ) % worldWidth
        self.y = ( self.y + yNew + worldHeight ) % worldHeight
        setAgentAt( self.x, self.y, self.type)
        success = True

        """
        if self.manger <= -1:
            if getAgentAt(self.x, self.y) == fishId:
                self.eatFish()
            elif getObjectAt(self.x, self.y) == honeyId:
                self.eatHoney()
        """
        if self.manger == 0:
            if getObjectAt(self.x, self.y) in {treeId,burnedTreeId}:
                setObjectAt(self.x, self.y, cacaArbreId)
                shitTreeList.append((self.x, self.y))
            else:
                setObjectAt(self.x, self.y, cacaId)
                shitList.append((self.x, self.y)) 
            if verbose == True:
                print ("agent of type ",str(self.type),"took a shit at (",self.x,",",self.y,")")
        if verbose == True:
            if success == False and verbose:
                print ("agent of type ",str(self.type)," cannot move.")
            else:
                print ("agent of type ",str(self.type)," moved to (",self.x,",",self.y,")")
        return
    
    
    def move3(self):
        
        if getAgentAt(self.x, self.y) == fishId:
            self.eatFish()
        elif getObjectAt(self.x, self.y) == honeyId:
            self.eatHoney()

        xNew = self.x
        yNew = self.y
        if random() < 0.5:
            self.dirX = [-1, 0, +1][randint(0,2)]
        else:
            self.dirY = [-1, 0, +1][randint(0,2)]
        xNew = ( self.x + self.dirX + getWorldWidth() ) % getWorldWidth()
        yNew = ( self.y + self.dirY + getWorldHeight() ) % getWorldHeight()
        #can move anywhere
        setAgentAt(self.x,self.y,noAgentId)
        self.x = xNew
        self.y = yNew
        setAgentAt(self.x,self.y,self.type)
        self.loseEnergy()
        
        """
        if self.manger <= -1:
            if getAgentAt(self.x, self.y) == fishId:
                self.eatFish()
            elif getObjectAt(self.x, self.y) == honeyId:
                self.eatHoney()
        """
        if self.manger == 0:
            if getObjectAt(self.x, self.y) in {treeId,burnedTreeId}:
                setObjectAt(self.x, self.y, cacaArbreId)
                shitTreeList.append((self.x, self.y))
            else:
                setObjectAt(self.x, self.y, cacaId)
                shitList.append((self.x, self.y))
            if verbose == True:
                print ("agent of type ",str(self.type),"took a shit at (",self.x,",",self.y,")")
        if verbose == True:
            print ("agent of type ",str(self.type),"located at (",self.x,",",self.y,")")
        return

    def reproduce(self):  
        xNew, yNew = BasicAgent.reproduce(self)
        if xNew is not None and yNew is not None and Ours.maxBear > getSameKind(self.type)or getSameKind(self.type) < Ours.minBear and random() < Ours.pReprodBear:
            newBear = Ours(bearId, xNew, yNew)
            agentsInformation['agents'].append(newBear)
            if verbose == True:
                print ("agent of type ",str(self.type),"reproduced at (",self.x,",",self.y,")")
        return
    
    def eatFish(self):
        for p in [-1, 0, 1]:
            for q in [-1, 0, 1]:
                if getAgentAt((self.x + p + getWorldWidth())%getWorldWidth(), (self.y + q + getWorldHeight())%getWorldHeight()) == fishId:
                    prey = getInstanceAt((self.x + p + getWorldWidth())%getWorldWidth(), (self.y + q + getWorldHeight())%getWorldHeight())
                    if prey is not None:
                        prey.killAgent()
                        self.setEnergy(1)
                        if self.manger < 0:
                            self.manger = 10
                        if verbose == True:
                            print ("agent of type ",str(self.type),"ate a fish at (",self.x,",",self.y,")")

    
    def eatHoney(self):
        for p in [-1, 0, 1]:
            for q in [-1, 0, 1]:
                if getObjectAt((self.x + p + getWorldWidth())%getWorldWidth(), (self.y + q + getWorldHeight())%getWorldHeight()) == honeyId:
                        self.energy += math.ceil(CONCENTRATION*pourcentageMiel)
                        if self.manger < 0:
                            self.manger = 10
                        if verbose == True:
                            print ("agent of type ",str(self.type),"ate honey at (",self.x,",",self.y,")")
    
    def getEnergy(self):
        print("Energie : ", self.energy)
        return
    
    def nearestFood(self):
        honeyX, honeyY = honeyPos[0]
        dist1 = getDistance(honeyX, honeyY, self.x, self.y)
        for i in honeyPos:
            posX, posY = i 
            dist1 = getDistance(honeyX, honeyY, self.x, self.y)
            dist2 = getDistance(posX, posY, self.x, self.y)
            if dist2 < dist1:
                honeyX, honeyY = posX, posY 
        

        fishX, fishY = 0, 0
        dist1 = getDistance(fishX, fishY, self.x, self.y)
        for i in agentsInformation['agents']:
            if i.type == fishId:
                dist1 = getDistance(fishX, fishY, self.x, self.y)
                dist2 = getDistance(i.x, i.y, self.x, self.y)
                if dist2 < dist1:
                    fishX, fishY = i.x, i.y 
        
        return min((honeyX, honeyY), (fishX, fishY))
    
    def moveToNearestFood(self):
        X, Y = self.nearestFood()
        tmpX = X 
        tmpY = Y  
        if tmpX > 0:
            if tmpY > 0:
                self.move2(1, 1)
            elif tmpY < 0 :
                self.move2(1, - 1)
            else:
                self.move2(1, 0 )
        elif tmpX == 0:
            if tmpY > 0:
                self.move2(0, 1)
            else:
                self.move2(0,-1)
        else:
            if tmpY > 0:
                self.move2(-1, 1)
            elif tmpY < 0 :
                self.move2(-1, -1)
            else:
                self.move2(-1, 0)       
        
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### AJOUTS ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###

def setCoord(x_offset, y_offset, terrain, hauteur):
    for x in range( len( terrain[0] ) ):
        for y in range( len( terrain ) ):
            setTerrainAt( x+x_offset, y+y_offset, terrain[x][y] )
            setHeightAt( x+x_offset, y+y_offset, hauteur[x][y] )
            setObjectAt( x+x_offset, y+y_offset, -1 ) # add a virtual object: not displayed, but used to forbid agent(s) to come here.

def setCoord2(x_offset, y_offset, terrain, hauteur):# version accumulative
    for x in range( len( terrain[0] ) ):
        for y in range( len( terrain ) ):
            if terrain[x][y]!=0:
                setTerrainAt( x+x_offset, y+y_offset, terrain[x][y] )
                setHeightAt2( x+x_offset, y+y_offset, hauteur[x][y] )
                setObjectAt( x+x_offset, y+y_offset, 0 ) # add a virtual object: not displayed, but used to forbid agent(s) to come here.


### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
            #SHAPE
# add squarre shape
carre = [
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
]
carreHauteur = [
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
]

# L shape
L = [
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
]
LHauteur = [
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
]
# I Shape
I = [
    [ 1, 1, 1, 1, 1 ],
    [ 0, 1, 1, 1, 0 ],
    [ 0, 0, 1, 0, 0 ],
    [ 0, 1, 1, 1, 0 ],
    [ 1, 1, 1, 1, 1 ],
]
IHauteur = [
    [ 1, 1, 1, 1, 1 ],
    [ 0, 1, 1, 1, 0 ],
    [ 0, 0, 1, 0, 0 ],
    [ 0, 1, 1, 1, 0 ],
    [ 1, 1, 1, 1, 1 ],
]
#Zshape
Z = [
    [ 1, 1, 1, 1, 1 ],
    [ 0, 0, 1, 1, 0 ],
    [ 0, 1, 1, 0, 0 ],
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 1, 1, 1 ],
]
ZHauteur = [
    [ 1, 1, 1, 1, 1 ],
    [ 0, 0, 1, 1, 0 ],
    [ 0, 1, 1, 0, 0 ],
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 1, 1, 1 ],
]
#E-shape

E = [
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 0, 0 ],
    [ 1, 1, 1, 1, 0 ],
    [ 1, 1, 1, 0, 0 ],
    [ 1, 1, 1, 1, 1 ],
]
EHauteur = [
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 0, 0 ],
    [ 1, 1, 1, 1, 0 ],
    [ 1, 1, 1, 0, 0 ],
    [ 1, 1, 1, 1, 1 ],
]
# add another pyramid-shape building with a tree on top
building2TerrainMap = [
    [ 0, 1, 1, 1, 0 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 0, 1, 1, 1, 0 ]
]
building2HeightMap = [
    [ 0, 1, 1, 1, 0 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 0, 1, 1, 1, 0 ]
]

patternmap =[(carre,carreHauteur),(L,LHauteur),(I,IHauteur),(Z,ZHauteur),(E,EHauteur),(building2TerrainMap,building2HeightMap)]

rotation =[[[0,0,0,0,1],
            [0,0,0,1,0],
            [0,0,1,0,0],
            [0,1,0,0,0],
            [1,0,0,0,0],],
            [[1,0,0,0,0],
            [0,1,0,0,0],
            [0,0,1,0,0],
            [0,0,0,1,0],
            [0,0,0,0,1],]]

#MULTIPLIE DES MATRIX UNIQUEMENT POUR MATRICE CARRE
def multMatrix(M1,M2):
    result=[[0 for i in range(len(M2))] for j in range(len(M2))]
    for i in range(len(M1)):
        for j in range(len(M2[0])):
            for k in range(len(M2)):
                result[i][j] += M1[i][k] * M2[k][j]
    return result
###########################################################################

def randCollePattern(offsetX,offsetY, listpattern) :
    patternTerrain,patternHauteur=listpattern[randint(0,len(listpattern)-1)] #on prend l'element et on defait le couple

    #opelem gauss colone
    randrotC=rotation[randint(0,1)] 
    patternTerrain,patternHauteur=multMatrix(patternTerrain,randrotC),multMatrix(patternHauteur,randrotC)

    #opelem gauss ligne
    randrotL=rotation[randint(0,1)] 
    patternTerrain,patternHauteur=multMatrix(randrotL,patternTerrain),multMatrix(randrotL,patternHauteur)

    #on colle le pattern sur la map
    setCoord2(offsetX, offsetY,patternTerrain,patternHauteur)
    return

def initWorld():
    global xAgent, yAgent

    #on prend un pattern au hasard et on colle au milieux de la map
    X=(worldHeight//2-1)
    Y=(worldWidth//2-1)
    for i in range(worldHeight//3): #c'est ici qu'on regle de ratio de terre
        #on repete l'operation factoriel taille de la map pour avoir une terre pleine
        #ile en forme de carre
        [randCollePattern(  (X+randint((-i) ,(i)))%(worldHeight-(5+3))+3 ,(Y+randint((-i) ,(i)))%(worldWidth-(5+3))+3 , patternmap) for y in range(2*i)] 
        #ile en forme d'etoile
        #[randCollePattern(  (X+i*[1,-1,0][randint(0,2)]+randint((-3),(3)))%(worldHeight-(5+3))+3 ,(Y+i*[1,-1,0][randint(0,2)]+randint((-3),(3)))%(worldWidth-(5+3))+3 , patternmap) for y in range(i)] 

    x_offset = 4
    y_offset = 13
    for x in range( len( building2TerrainMap[0] ) ):
        for y in range( len( building2TerrainMap ) ):
            setTerrainAt( x+x_offset, y+y_offset, building2TerrainMap[y][x] )
            setHeightAt( x+x_offset, y+y_offset, building2HeightMap[y][x] )
            setObjectAt( x+x_offset, y+y_offset, -1 ) # add a virtual object: not displayed, but used to forbid agent(s) to come here.
    setObjectAt( x_offset+3, y_offset+4, 7 )

    for i in range(Poisson.minFish):
        agentsInformation['agents'].append(Poisson(fishId))
    for i in range(Ours.minBear):
        agentsInformation['agents'].append(Ours(bearId))

    nbTrees =  math.ceil(CONCENTRATION*pourcentageArbre ) 
    #print("ARBRE:",nbTrees)
    for i in range(nbTrees):
        x = randint(0,getWorldWidth()-1)
        y = randint(0,getWorldHeight()-1)
        while getTerrainAt(x,y) != 1 and getObjectAt(x,y, 1) != 1:
            x = randint(0,getWorldWidth()-1)
            y = randint(0,getWorldHeight()-1)
        setObjectAt(x,y,treeId)
        treeList.append((x, y))
    """
    nbBurningTrees = 15
    for i in range(nbBurningTrees):
        x = randint(0,getWorldWidth()-1)
        y = randint(0,getWorldHeight()-1)
        while getTerrainAt(x,y) != 1 and getObjectAt(x,y, 1) != 1:
            x = randint(0,getWorldWidth()-1)
            y = randint(0,getWorldHeight()-1)
        setObjectAt(x, y,burningTreeId)
    """

    nbHoney = math.ceil(CONCENTRATION*pourcentageMiel)
    for i in range(nbHoney):
        x = randint(0,getWorldWidth()-1)
        y = randint(0,getWorldHeight()-1)
        while getTerrainAt(x,y) != 1 and getObjectAt(x,y, 1) != 1:
            x = randint(0,getWorldWidth()-1)
            y = randint(0,getWorldHeight()-1)
        setObjectAt(x,y,honeyId)
        honeyPos.append((x, y))

    
    

##

def stepWorld( it = 0 ):
    global xAgent, yAgent, xViewOffset, yViewOffset

    pygame.draw.rect(screen, (0,0,0), (0, 0, screenWidth, screenHeight), 0) # overkill - can be optimized. (most sprites are already "naturally" overwritten)
    

    for y in range(getViewHeight()):
        for x in range(getViewWidth()):
            # assume: north-is-upper-right

            xTile = ( xViewOffset + x + getWorldWidth() ) % getWorldWidth()
            yTile = ( yViewOffset + y + getWorldHeight() ) % getWorldHeight()

            heightNoise = -8 #en pixel (permet de reajuster le niveau de l'eau)

            if addNoise % 3 == 1: # mode1
                if terrainMap[yTile][xTile]==0:
                    # v1.
                    heightNoise = math.sin((it)/23+yTile) * math.sin((it)/7+xTile) * heightMultiplier/10 + math.cos((it)/17+yTile+xTile) * math.cos((it)/31+yTile) * heightMultiplier
                    heightNoise = math.sin((it)/199) * heightNoise
            elif addNoise % 3 == 2:
                if terrainMap[yTile][xTile]==0:
                    # v2.
                    heightNoise = math.sin((it)/13+yTile*19) * math.cos((it)/17+xTile*41) * heightMultiplier
                    heightNoise = math.sin((it)/199) * heightNoise


            height = getHeightAt( xTile , yTile ) * heightMultiplier + heightNoise

            xScreen = xScreenOffset + x * tileTotalWidth / 2 - y * tileTotalWidth / 2
            yScreen = yScreenOffset + y * tileVisibleHeight / 2 + x * tileVisibleHeight / 2 - height

            

            screen.blit( tileType[ getTerrainAt( xTile , yTile ) ] , (xScreen, yScreen)) # display terrain

            for level in range(objectMapLevels):
                if getObjectAt( xTile , yTile , level)  > 0: # object on terrain?
                    screen.blit( objectType[ getObjectAt( xTile , yTile, level) ] , (xScreen, yScreen - heightMultiplier*(level+1) ))

            if getAgentAt( xTile, yTile ) != 0: # agent on terrain?
                screen.blit( agentType[ getAgentAt( xTile, yTile ) ] , (xScreen, yScreen - heightMultiplier ))

    return

def stepAgents(it = 0):
    # move agent
    if it % (maxFps/10) == 0:
        shuffle(agentsInformation['agents']) # shuffle agents in in-place (i.e. agents is modified)
        
        for a in agentsInformation['agents']:   
            if a.type == fishId and random() < 0.5:
                a.moveToMate()
            else:
                if a.type == bearId:
                    a.manger-=1
                    
                    if a.manger <= 0:
                        a.moveToNearestFood()
                        #continue
                    
                    if a.manger > 0:
                        a.move3()
                        continue
                    
                a.move()
            #if random() < 0.08:
            a.reproduce()
    return
### ### ### ### ### ### ### #### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### FIRE ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### #### ### ### ### ### ### ### ### ###

#firstFire = False 
#xFire, yFire = None, None

def noMoreObject(obj, level = 1):
    boolean = True 
    for i in range(getWorldWidth()):
        for j in range(getWorldHeight()):
            if getObjectAt(i, j, level) == obj:
                boolean = False
    return boolean

"""
def spreadFire(x, y):
    treeNeighbors = []
    for i in [-1, 0, 1]:
        for j in [-1, 0, 1]:
            if i == 0 and j == 0:
                continue
            if getObjectAt(x+i, y+j, 1) in {1, 5}:#arbre caca ou normal
                setObjectAt(x+i, y+j, burningTreeId)
                treeNeighbors.append((x+i, y+j))
    return treeNeighbors

def neighborsFire(x, y, rayon = 1):
    treeNeighbors = []
    for i in range(-rayon, rayon+1):
        for j in range(-rayon, rayon+1):
            if i == 0 and j == 0: #cas où on tombe sur notre case actuelle, on saute !
                continue
            xNeighbor = (x + i + getWorldWidth()) % getWorldWidth()
            yNeighbor = (y + j + getWorldHeight()) % getWorldHeight()
            treeNeighbors.append((xNeighbor, yNeighbor))
    return treeNeighbors 
"""

def startFire():
    """
    x = randint(0,getWorldWidth()-1)
    y = randint(0,getWorldHeight()-1)
    while getTerrainAt(x,y) != grassId and getObjectAt(x,y,1) != treeId:
        x = randint(0,getWorldWidth()-1)
        y = randint(0,getWorldHeight()-1)
    """
    if len(treeList) > 0:
        shuffle(treeList)
        x,y=treeList[0]
        setObjectAt(x,y,noObjectId)
        setObjectAt(x,y,burningTreeId)
        treeList.remove((x, y))
        burningTreeList.append((x, y))
        return x, y 

def startFire2(x, y):
    setObjectAt(x,y,noObjectId)
    setObjectAt(x,y,burningTreeId)
    treeList.remove((x, y))
    burningTreeList.append((x, y))
    return x, y 

def spreadFire(rayon = 2):
    moore = {i for i in range(-rayon,rayon+1)}
    copyTree = copy.deepcopy(treeList)
    copyBTree = copy.deepcopy(burningTreeList)

    newBurningTreeList = []
    for i1, i2 in copyBTree:
        for j1, j2 in copyTree:
            if j1-i1 in moore and j2-i2 in moore :
                x,y=startFire2(j1, j2)
                copyTree.remove((x,y))
                newBurningTreeList.append((x, y))
    #on remplace tous les arbre qui brule par des arbre eteint.
    for x,y in copyBTree:
        setObjectAt(x,y,burnedTreeId)

    burningTreeList.clear()
    return newBurningTreeList
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### COMPTEUR ### ### ### ### ### ### ### ##
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###

def MajScore(font,it):
    a=getSameKind(bearId)
    b=getSameKind(fishId)
    c=len(treeList)
    ScOurs = font.render(f"Nb Ours : {a} / {Ours.maxBear}", True, (255, 255, 255))
    screen.blit(ScOurs, (0, 0))
    ScFish = font.render(f"Nb Poisson : {b} / {Poisson.maxFish}", True, (255, 255, 255))
    screen.blit(ScFish, (0, 20))
    ScArbre= font.render(f"Nb Arbre : {c} / {NBArbre}", True, (255, 255, 255))
    screen.blit(ScArbre,(0,40))
    csvappend(filename,[[it, a,b,c]])

def Fin(font):
    affiche = font.render(f"Game Over", True, (255, 255, 255))
    screen.blit(affiche, (((screenWidth-6*37)/2), 2*37))

def Pause():
    pause=True
    
    while pause==True:
        for event in pygame.event.get():
            #quitte la simu quand on veut
            if event.type == QUIT:
                pygame.quit()
                sys.exit()
            if event.type == KEYUP:
                #idem
                if event.key == K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                #barra space: pour dépause
                if event.key == K_SPACE:
                    pause=False



### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###

timestamp = datetime.datetime.now().timestamp()

displayWelcomeMessage()

initWorld()
NBArbre=len(treeList)
font = pygame.font.SysFont(None, 25)
font2= pygame.font.SysFont(None, 60)
print ("initWorld:",datetime.datetime.now().timestamp()-timestamp,"second(s)")
timeStampStart = timeStamp = datetime.datetime.now().timestamp()

it = itStamp = 0

userExit = False
Affichage=False
while userExit == False:
    if it != 0 and it % 100 == 0 and verboseFps:
        print ("[fps] ", ( it - itStamp ) / ( datetime.datetime.now().timestamp()-timeStamp ) )
        timeStamp = datetime.datetime.now().timestamp()
        itStamp = it

    #screen.blit(pygame.font.render(str(currentFps), True, (255,255,255)), (screenWidth-100, screenHeight-50))

    stepWorld(it)

    if treeList==[] and burningTreeList ==[]:#condition de game over
        Fin(font2)
    else:
        stepAgents(it)

    #if getSameKind(fishId) == 0:
    #setFire()
    if random() < (len(shitList) + len(shitTreeList)) / (100*len(treeList)+1):
        startFire()
    if(it%150==0):
        burningTreeList =spreadFire()

    ####################Key COMMAND######################
    # continuous stroke
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT] and not ( keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] ) and xViewOffset > 0:
        xViewOffset  = (xViewOffset - 1 + getWorldWidth() ) % getWorldWidth()
        if verbose:
            print("View at (",xViewOffset ,",",yViewOffset,")")
    elif keys[pygame.K_RIGHT] and not ( keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] ) and xViewOffset + viewWidth < getWorldWidth():
        xViewOffset = (xViewOffset + 1 ) % getWorldWidth()
        if verbose:
            print("View at (",xViewOffset ,",",yViewOffset,")")
    elif keys[pygame.K_DOWN] and not ( keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] ) and (yViewOffset + viewHeight < getWorldHeight()):
        yViewOffset = (yViewOffset + 1 )
        if verbose:
            print("View at (",xViewOffset,",",yViewOffset,")")
    elif keys[pygame.K_UP] and not ( keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] ) and yViewOffset > 0:
        yViewOffset = (yViewOffset - 1 + getWorldHeight() ) % getWorldHeight()
        if verbose:
            print("View at (",xViewOffset,",",yViewOffset,")")

    # single stroke
    for event in pygame.event.get():
        #condition d'arret
        if event.type == QUIT:
            pygame.quit()
            sys.exit()
        #si on relache le bouton
        if event.type == KEYUP:
            #echap: pour sortir du jeux
            if event.key == K_ESCAPE:
                userExit = True
            #barra space: pour pause
            elif event.key == K_SPACE:
                Pause()
            #Shit+n: pour changer les vagues
            elif event.key == pygame.K_n and pygame.key.get_mods() & pygame.KMOD_SHIFT:
                addNoise +=1
                print ("noise is",addNoise%3==0)
            #shift+a: pour mettre l'affichage
            elif pygame.key.get_mods() & pygame.KMOD_SHIFT and event.key == pygame.K_a:
                Affichage=not Affichage
            #s: prend des screenshots
            elif event.key == pygame.K_s:
                pygame.image.save(screen, "capture"+str(it)+".png")
            #v: pour verbose (afficher les details)
            elif event.key == pygame.K_v:
                verbose = not(verbose)
                print ("verbose is",verbose)
            #f: affiche les fps (toutes les 100 iteration)
            elif event.key == pygame.K_f:
                verboseFps = not(verboseFps)
                print ("verbose FPS is",verboseFps)
            #fleche: les direction de la camera
            elif event.key == pygame.K_LEFT and pygame.key.get_mods() & pygame.KMOD_SHIFT and xViewOffset > 0:
                xViewOffset  = (xViewOffset - 1 + getWorldWidth() ) % getWorldWidth()
                if verbose:
                    print("View at (",xViewOffset ,",",yViewOffset,")")
            elif event.key == pygame.K_RIGHT and pygame.key.get_mods() & pygame.KMOD_SHIFT and xViewOffset + viewWidth < getWorldWidth() :
                xViewOffsevt = (xViewOffset + 1 ) % getWorldWidth()
                if verbose:
                    print("View at (",xViewOffset ,",",yViewOffset,")")
            elif event.key == pygame.K_DOWN and pygame.key.get_mods() & pygame.KMOD_SHIFT and yViewOffset + viewHeight < getWorldHeight():
                yViewOffset = (yViewOffset + 1 + getWorldHeight()) % getWorldHeight() 
                if verbose:
                    print("View at (",xViewOffset,",",yViewOffset,")")
            elif event.key == pygame.K_UP and pygame.key.get_mods() & pygame.KMOD_SHIFT and yViewOffset > 0 :
                yViewOffset = (yViewOffset - 1 + getWorldHeight() ) % getWorldHeight()
                if verbose:
                    print("View at (",xViewOffset,",",yViewOffset,")")
            #SHIFT+o: aggrandi le nombre de case mais pas de zoom et/ou dezoom
            elif event.key == pygame.K_o and not( pygame.key.get_mods() & pygame.KMOD_SHIFT ) :
                if viewWidth > 1:
                    viewWidth = viewWidth - 1
                    viewHeight = viewHeight - 1
                if verbose:
                    print ("View surface is (",viewWidth,",",viewHeight,")")
            #o: retreci le nombre de case du monde!
            elif event.key == pygame.K_o and pygame.key.get_mods() & pygame.KMOD_SHIFT:
                if viewWidth < worldWidth :
                    viewWidth = viewWidth + 1
                    viewHeight = viewHeight + 1
                if verbose:
                    print ("View surface is (",viewWidth,",",viewHeight,")")
    ##################FIN KEY COMMAND#########################################
    if Affichage :
        MajScore(font, it)
    pygame.display.flip()
    
    fpsClock.tick(maxFps) # recommended: 30 fps

    it += 1
    

fps = it / ( datetime.datetime.now().timestamp()-timeStampStart )
print ("[Quit] (", fps,"frames per second )")

pygame.quit()
sys.exit()# 
# Authors : Lili ZHENG and Emilie LIN
# 
# Based on: World of Isotiles from nicolas.bredeche(at)sorbonne-universite.fr
#
# Started: 2018-11-17
# purpose: basic code developped for teaching artificial life and ecological simulation at Sorbonne Univ. (SU)
# couse: L2, 2i013 Projet, "Vie Artificielle"
# licence: CC-BY-SA
#
# Credits for third party resources used in this project:
# - Assets: https://www.kenney.nl/ (great assets by Kenney Vleugels with *public domain license*)
#           https://craftpix.net/file-licenses/ 
#           <a href="https://fr.freepik.com/vecteurs-libre/ruche-abeille-style-dessin-anime-conception-illustration-brindille_36611128.htm#query=miel&position=13&from_view=search&track=sph">Image de logturnal</a> sur Freepik
# - https://www.uihere.com/free-cliparts/space-invaders-extreme-2-video-game-arcade-game-8-bit-space-invaders-3996521
#
# Random bookmarks:
# - scaling images: https://stackoverflow.com/questions/43196126/how-do-you-scale-a-design-resolution-to-other-resolutions-with-pygame
# - thoughts on grid worlds: http://www-cs-students.stanford.edu/~amitp/game-programming/grids/
# - key pressed? https://stackoverflow.com/questions/16044229/how-to-get-keyboard-input-in-pygame
# - basic example to display tiles: https://stackoverflow.com/questions/20629885/how-to-render-an-isometric-tile-based-world-in-python
# - pygame key codes: https://www.pygame.org/docs/ref/key.html
# - pygame capture key combination: https://stackoverflow.com/questions/24923078/python-keydown-combinations-ctrl-key-or-shift-key
# - methods to initialize a 2D array: https://stackoverflow.com/questions/2397141/how-to-initialize-a-two-dimensional-array-in-python
# - bug with SysFont - cf. https://www.reddit.com/r/pygame/comments/1fhq6d/pygamefontsysfont_causes_my_script_to_freeze_why/
#       myfont = pygame.font.SysFont(pygame.font.get_default_font(), 16)
#       myText = myfont.render("Hello, World", True, (0, 128, 0))
#       screen.blit(myText, (screenWidth/2 - text.get_width() / 2, screenHeight/2 - text.get_height() / 2))
#       ... will fail.

import sys
import datetime
from random import *
import math
import time
import copy
from Launcher import debut
import pygame
from pygame.locals import *
import csv
from cvsWriter import csvappend,csvwrite

filename = sys.argv[1] #le fichier entre en param 
#Creation entete du fichier et vide le fichier
csvwrite(filename, [["#it",'Ours', 'Poisson', 'Arbre']])

versionTag = "2023-03-19_3h03"

### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###

# display screen dimensions
screenWidth = 930 #930
screenHeight = 640 #640
size=1 #valeur compris entre 1,2
# world dimensions (ie. nb of cells in total)
worldWidth = 32*size
worldHeight = 32*size

# concentration de map pour un multiple de 32
# après avoir fait un echantillonage, on obtient une equation du type ax = y 
# avec x la taille de la map, a le coef directeur et y la concentration terre/map
CONCENTRATION = 1559/(32**2 * 2)*worldWidth*worldHeight
pourcentageArbre = 0.2
pourcentageMiel = pourcentageArbre * 0.015

# set surface of displayed tiles (ie. nb of cells that are rendered) -- must be superior to worldWidth and worldHeight
viewWidth = 32 #32
viewHeight = 32 #32

scaleMultiplier = 0.25 # re-scaling of loaded images

objectMapLevels = 8 # number of levels for the objectMap. This determines how many objects you can pile upon one another.

# set scope of displayed tiles
xViewOffset = 0
yViewOffset = 0

addNoise = 1

maxFps = 30 # set up maximum number of frames-per-second

verbose = False # display message in console on/off
verboseFps = False # display FPS every once in a while



### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###


pygame.init()

debut()

pygame.key.set_repeat(5,5)

fpsClock = pygame.time.Clock()

screen = pygame.display.set_mode((screenWidth, screenHeight), DOUBLEBUF)


pygame.display.set_caption('Echo-System')

###

# spritesheet-specific -- as stored on the disk ==> !!! here, assume 128x111 with 64 pixels upper-surface !!!
# Values will be updated *after* image loading and *before* display starts
tileTotalWidth = 111  # width of tile image
tileTotalHeight = 128 # height of tile image
tileVisibleHeight = 64 # height "visible" part of the image, i.e. top part without subterranean part

###
"""
Et on les lie à des variables identifiants 
On chargera les images objectType[arbreId] 
Tel que objectType : la selection d'image
Et arbreId : le choix de l'image
"""

def loadImage(filename):
    image = pygame.image.load(filename).convert_alpha()
    image = pygame.transform.scale(image, (int(tileTotalWidth*scaleMultiplier), int(tileTotalHeight*scaleMultiplier)))
    return image

tileType = [
    loadImage('assets/basic111x128/platformerTile_05.png'), #water
    loadImage('assets/basic111x128/voxelTile_55.png'), # grass
    loadImage('assets/basic111x128/platformerTile_33.png'), # brick
    loadImage('assets/basic111x128/abstractTile_12.png'), # blue grass (?)
    loadImage('assets/basic111x128/abstractTile_09.png'), # grey brock
    loadImage('assets/basic111x128/platformerTile_04.png') #sand
]

objectType = [
    None, # default -- never drawn 0
    loadImage('assets/basic111x128/tree_small_NW_ret.png'), # normal tree 1
    loadImage('assets/basic111x128/blockHuge_N_ret.png'), # construction block 2
    loadImage('assets/other/fire.png'), # burning tree / fire 3
    loadImage('assets/other/honey.png'), #honey 4
    loadImage('assets/basic111x128/cacarbre1.png'),#cacarbre 5
    loadImage('assets/basic111x128/tronc.png'), #tronc 6
    loadImage('assets/basic111x128/tree_V.png'), #ARBRE DE LA VIE WSH 7
    loadImage('assets/basic111x128/caca.png') #cacaemote 8
]

agentType = [
    None, # default -- never drawn
    loadImage('assets/basic111x128/invader_ret.png'), # invader
    loadImage('assets/craftpix/Icons_04.png'), #fish
    loadImage('assets/other/ours.png'), #ours
    loadImage('assets/other/ourson.png') #ourson haribo
]

noObjectId = noAgentId = 0
waterId = 0
grassId = 1
treeId = 1
burningTreeId = 3
burnedTreeId = 6
honeyId = 4
invaderId = 1
fishId = 2
bearId = 3
blockId = 2
cacaId = 8
cacaArbreId = 5


###

# re-scale reference image size -- must be done *after* loading sprites
tileTotalWidth = tileTotalWidth * scaleMultiplier  # width of tile image, as stored in memory
tileTotalHeight = tileTotalHeight * scaleMultiplier # height of tile image, as stored in memory
tileVisibleHeight = tileVisibleHeight * scaleMultiplier # height "visible" part of the image, as stored in memory

heightMultiplier = tileTotalHeight/2 # should be less than (or equal to) tileTotalHeight

###

terrainMap = [x[:] for x in [[0] * worldWidth] * worldHeight]
heightMap  = [x[:] for x in [[0] * worldWidth] * worldHeight]
objectMap = [ [ [ 0 for i in range(worldWidth) ] for j in range(worldHeight) ] for k in range(objectMapLevels) ]
agentMap   = [x[:] for x in [[0] * worldWidth] * worldHeight]

###

# set initial position for display on screen
xScreenOffset = screenWidth/2 - tileTotalWidth/2
yScreenOffset = 3*tileTotalHeight # border. Could be 0.

###

# collection of agents 
agentsInformation = {
    'agents' : [],
    'fish_pheromones' : [x[:] for x in [[0] * worldWidth] * worldHeight],
    'salinite' : 0
}


honeyPos = []
treeList = []
burningTreeList = []
shitList = []
shitTreeList = []

### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###


def displayWelcomeMessage():

    print ("")
    print ("=-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-=")
    print ("=-=         Echo-System                         =-=")
    print ("=-=         LU2IN013                            =-=") 
    print ("=-=                                             =-=") 
    print ("=-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-=")
    print (">> v.",versionTag)
    print ("")

    print ("Screen resolution : (",screenWidth,",",screenHeight,")")
    print ("World surface     : (",worldWidth,",",worldHeight,")")
    print ("View surface      : (",viewWidth,",",viewHeight,")")
    print ("Verbose all       :",verbose)
    print ("Verbose fps       :",verboseFps)
    print ("Maximum fps       :",maxFps)
    print ("")

    print ("# Hotkeys:")
    print ("\tcursor keys : move around (use shift for tile-by-tile move)")
    print ("\tv           : verbose mode")
    print ("\tf           : display frames-per-second")
    print ("\to           : decrease view surface")
    print ("\tO           : increase view surface")
    print ("\tESC         : quit")
    print ("\tN           : change wave mode")
    print ("")

    return

def getWorldWidth():
    return worldWidth

def getWorldHeight():
    return worldHeight

def getViewWidth():
    return viewWidth

def getViewHeight():
    return viewHeight

def getTerrainAt(x,y):
    return terrainMap[y][x]

def setTerrainAt(x,y,type):
    terrainMap[y][x] = type

def getHeightAt(x,y):
    return heightMap[y][x]

def setHeightAt(x,y,height):
    heightMap[y][x] = height

def setHeightAt2(x,y,height): #version accumulative
    if heightMap[y][x]<height:
        heightMap[y][x] = height

def getObjectAt(x,y,level=0):
    if level < objectMapLevels:
        return objectMap[level][y][x]
    else:
        print ("[ERROR] getObjectMap(.) -- Cannot return object. Level does not exist.")
        return 0

def setObjectAt(x,y,type,level=0): # negative values are possible: invisible but tangible objects (ie. no display, collision)
    if level < objectMapLevels:
        objectMap[level][y][x] = type
    else:
        print ("[ERROR] setObjectMap(.) -- Cannot set object. Level does not exist.")
        return 0

def getAgentAt(x,y):
    return agentMap[y][x]

def setAgentAt(x,y,type):
    agentMap[y][x] = type

def getFishPheromones(x, y):
    return agentsInformation['fish_pheromones'][x][y]

def setFishPheromonesAt(x, y, ph):
    agentsInformation['fish_pheromones'][x][y] += ph 

def getMooreNeighborhood(x, y):
    neighborhood = {}
    for i in [-1, 0, 1]:
        for j in [-1, 0, 1]:
            if i != 0 and j != 0:
                neighborhood.update({getFishPheromones(i, j) : (x + i, y + j)})
    return neighborhood

def getInstanceAt(x, y):
    for i in agentsInformation['agents']:
        if i.x == x and i.y == y:
            return i
    
    return None



def getDistance(x1, y1, x2, y2):
    return math.sqrt((y2-y1)**2 + (x2-x1)**2)

def getSameKind(kind):
    population = 0
    for i in agentsInformation['agents']:
        if i.type == kind:
            population += 1
    return population

### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### Agents
###
###

class BasicAgent:
    ident = 0
    def __init__(self,imageId, x = None, y = None, energy = 10):
        self.type = imageId
        BasicAgent.ident = BasicAgent.ident + 1
        self.id = BasicAgent.ident
        self.dirX = [-1, 0, +1][randint(0,2)]
        self.dirY = [-1, 0, +1][randint(0,2)] 
        self.reset()
        if x is not None and y is not None:
            self.move2(x, y)
        self.energy = energy
        return

    def reset(self):
        self.x = randint(0,getWorldWidth()-1)
        self.y = randint(0,getWorldWidth()-1)
        while getTerrainAt(self.x,self.y) != 0 or getObjectAt(self.x,self.y) != 0 or getAgentAt(self.x,self.y) != 0:
            self.x = randint(0,getWorldWidth()-1)
            self.y = randint(0,getWorldHeight()-1)
        setAgentAt(self.x,self.y,self.type)
        return

    def move(self):
        pass 

    def move2(self,xNew,yNew):
        success = False
        if getObjectAt( (self.x+xNew+worldWidth)%worldWidth , (self.y+yNew+worldHeight)%worldHeight ) == 0 and getAgentAt(self.x,self.y) != 0: 
            setAgentAt( self.x, self.y, noAgentId)
            self.x = ( self.x + xNew + worldWidth ) % worldWidth
            self.y = ( self.y + yNew + worldHeight ) % worldHeight
            setAgentAt( self.x, self.y, self.type)
            success = True
        if verbose == True:
            if success == False and verbose:
                print ("agent of type ",str(self.type)," cannot move.")
            else:
                print ("agent of type ",str(self.type)," moved to (",self.x,",",self.y,")")
        return

    def getPosition(self):
        return (self.x,self.y)
    
    def getDirection(self):
        return (self.dirX, self.dirY)

    def getType(self):
        return self.type

    def reproduce(self):  
        for i in agentsInformation['agents']:
            for p in [-1, 0, 1]:
                for q in [-1, 0, 1]:
                    if i != self and i.type == self.type:
                        if (self.x + p, self.y + q) == (i.x, i.y):
                            #if self.energy > 0:
                            return (self.x + p, self.y + q)
        return (None, None)
    
    def killAgent(self):
        setAgentAt(self.x,self.y,noAgentId)
        agentsInformation['agents'].remove(self)
        del self
        return 

    def loseEnergy(self):
        self.energy -= CONCENTRATION*getSameKind(self.type)
    
    def setEnergy(self, x):
        self.energy = self.energy + x

 ######################   
    def setCheatCodeEnergy(self, min, energyBoost):
        if getSameKind(self.type) == min:
            for i in agentsInformation['agents']:
                if i.type == self.type:
                    i.energy += energyBoost 
            #agentsInformation['fish_pheromones'] = [x[:] for x in [[0] * worldWidth] * worldHeight]
        return 
 #######################

class Poisson(BasicAgent):
    fishEnergy = 30
    maxFish = round(CONCENTRATION*pourcentageArbre)//(3*size)
    minFish = round(CONCENTRATION*0.008)
    pReprodFish = 0.0005
    def __init__(self, imageId = 2, x = None, y = None):
        BasicAgent.__init__(self, imageId, x, y, Poisson.fishEnergy)

    def move(self):
        xNew = self.x
        yNew = self.y
        attempt = 5
        if random() < 0.5:
            xNew = ( self.x + [-1,+1][randint(0,1)] + getWorldWidth() ) % getWorldWidth()
            while getTerrainAt(xNew,self.y) == 1:
                xNew = ( self.x + [-1,+1][randint(0,1)] + getWorldWidth() ) % getWorldWidth()
                attempt = attempt - 1
                if attempt > 0:
                    return 
            
        else:
            yNew = ( self.y + [-1,+1][randint(0,1)] + getWorldHeight() ) % getWorldHeight()
            while (getTerrainAt(self.x,yNew) == 1):
                yNew = ( self.y + [-1,+1][randint(0,1)] + getWorldHeight() ) % getWorldHeight()
                attempt = attempt - 1
                if attempt > 0:
                    return
        
        if getObjectAt(xNew,yNew) in {waterId, cacaId} and getAgentAt(xNew,yNew) != fishId and getAgentAt(xNew, yNew) == noAgentId: #don't collide with object and an instance of same kind
            setAgentAt(self.x,self.y,noAgentId)
            self.x = xNew
            self.y = yNew
            setAgentAt(self.x,self.y,self.type)
            setFishPheromonesAt(self.x, self.y, 1)
            #self.eatCaca()
            #self.loseEnergy()
        if verbose == True:
            print ("agent of type ",str(self.type),"located at (",self.x,",",self.y,")")
        return

    def moveToMate(self):
        buffer = getMooreNeighborhood(self.x, self.y)
        max_pheromones = max(buffer.keys())
        xNew, yNew = buffer[max_pheromones]
        xNew = (xNew + getWorldWidth()) % getWorldWidth()
        yNew = (yNew + getWorldHeight()) % getWorldHeight()

        if getObjectAt(xNew,yNew) in {waterId, cacaId} and getTerrainAt(xNew,yNew) != 1 and getAgentAt(xNew, yNew) == noAgentId: # dont move if collide with object or is on land
            setAgentAt(self.x,self.y,noAgentId)
            self.x = xNew
            self.y = yNew
            setAgentAt(self.x,self.y,self.type)
            setFishPheromonesAt(self.x, self.y, 1)
            self.setCheatCodeEnergy(Poisson.minFish,Poisson.fishEnergy)
        if verbose == True:
            print ("agent of type ",str(self.type),"located at (",self.x,",",self.y,")")
        return


    """
    def moveToMate(self):
        buffer = getMooreNeighborhood(self.x, self.y)
        max_pheromones = max(buffer.keys())
        xNew, yNew = buffer[max_pheromones]
        disparait=True

        if (xNew>getWorldWidth() or xNew<0 or yNew>getWorldHeight() or yNew<0) and random() < (0.5):#ajouter a la proba le nombre de phero dans la map diviser 1000
            disparait=False

        xNew = (xNew + getWorldWidth()) % getWorldWidth()
        yNew = (yNew + getWorldHeight()) % getWorldHeight()
        if not disparait :
            if getObjectAt(xNew,yNew) == 0 and getTerrainAt(xNew,yNew) != 1 and getAgentAt(xNew,yNew) != fishId: # bouge si pas d'objet, ni de terre, ni d'autres agents
                setAgentAt(self.x,self.y,noAgentId)
                self.x = xNew
                self.y = yNew
                setAgentAt(self.x,self.y,self.type)
                setFishPheromonesAt(self.x, self.y, 1)
                self.loseEnergy()
            if verbose == True:
                print ("agent of type ",str(self.type),"located at (",self.x,",",self.y,")")
        else :
            pass
            #self.killAgent()
        return
    """

    def reproduce(self):  
        xNew, yNew = BasicAgent.reproduce(self)
        if (xNew is not None and yNew is not None and Poisson.maxFish > getSameKind(self.type)) or getSameKind(self.type) < Poisson.minFish and random() < Poisson.pReprodFish:
            newFish = Poisson(fishId)
            agentsInformation['agents'].append(newFish)
            self.energy = self.energy - 2
            if verbose == True:
                print ("agent of type ",str(self.type),"reproduced at (",self.x,",",self.y,")")
        return
    
    def eatCaca(self):
        if (self.x, self.y) in shitList:
            shitList.remove((self.x, self.y))
            setObjectAt(self.x, self.y, noObjectId)
            if verbose == True:
                print ("agent of type ",str(self.type),"ate at (",self.x,",",self.y,")")


class Ours(BasicAgent):
    maxBear = round(0.015*CONCENTRATION) 
    minBear = 5
    bearEnergy = 15
    pReprodBear = 0.5
    def __init__(self, imageId = 3, x = None, y = None):
        self.manger = -1
        super().__init__(imageId, x, y, Ours.bearEnergy)
        super().move2(getWorldWidth() // 2, getWorldHeight() // 2)
    
    def move(self):
        if getAgentAt(self.x, self.y) == fishId:
            self.eatFish()
        elif getObjectAt(self.x, self.y) == honeyId:
            self.eatHoney()

        xNew = self.x
        yNew = self.y
        if random() < 0.5:
            xNew = ( self.x + [-1,+1][randint(0,1)] + getWorldWidth() ) % getWorldWidth()
        else:
            yNew = ( self.y + [-1,+1][randint(0,1)] + getWorldHeight() ) % getWorldHeight()
        #can move anywhere
        setAgentAt(self.x,self.y,noAgentId)
        self.x = xNew
        self.y = yNew
        setAgentAt(self.x,self.y,self.type)
        self.loseEnergy()
        
        """
        if self.manger <= -1:
            if getAgentAt(self.x, self.y) == fishId:
                self.eatFish()
            elif getObjectAt(self.x, self.y) == honeyId:
                self.eatHoney()
        """
        if self.manger == 0:
            if getObjectAt(self.x, self.y) in {treeId,burnedTreeId}:
                setObjectAt(self.x, self.y, cacaArbreId)
                shitTreeList.append((self.x, self.y))
            else:
                setObjectAt(self.x, self.y, cacaId)
                shitList.append((self.x, self.y))
            if verbose == True:
                print ("agent of type ",str(self.type),"took a shit at (",self.x,",",self.y,")")
        if verbose == True:
            print ("agent of type ",str(self.type),"located at (",self.x,",",self.y,")")
        return
        
    
    def move2(self, xNew, yNew):
        if getAgentAt(self.x, self.y) == fishId:
            self.eatFish()
        elif getObjectAt(self.x, self.y) == honeyId:
            self.eatHoney()
        success = False
  
        setAgentAt( self.x, self.y, noAgentId)
        self.x = ( self.x + xNew + worldWidth ) % worldWidth
        self.y = ( self.y + yNew + worldHeight ) % worldHeight
        setAgentAt( self.x, self.y, self.type)
        success = True

        """
        if self.manger <= -1:
            if getAgentAt(self.x, self.y) == fishId:
                self.eatFish()
            elif getObjectAt(self.x, self.y) == honeyId:
                self.eatHoney()
        """
        if self.manger == 0:
            if getObjectAt(self.x, self.y) in {treeId,burnedTreeId}:
                setObjectAt(self.x, self.y, cacaArbreId)
                shitTreeList.append((self.x, self.y))
            else:
                setObjectAt(self.x, self.y, cacaId)
                shitList.append((self.x, self.y)) 
            if verbose == True:
                print ("agent of type ",str(self.type),"took a shit at (",self.x,",",self.y,")")
        if verbose == True:
            if success == False and verbose:
                print ("agent of type ",str(self.type)," cannot move.")
            else:
                print ("agent of type ",str(self.type)," moved to (",self.x,",",self.y,")")
        return
    
    
    def move3(self):
        
        if getAgentAt(self.x, self.y) == fishId:
            self.eatFish()
        elif getObjectAt(self.x, self.y) == honeyId:
            self.eatHoney()

        xNew = self.x
        yNew = self.y
        if random() < 0.5:
            self.dirX = [-1, 0, +1][randint(0,2)]
        else:
            self.dirY = [-1, 0, +1][randint(0,2)]
        xNew = ( self.x + self.dirX + getWorldWidth() ) % getWorldWidth()
        yNew = ( self.y + self.dirY + getWorldHeight() ) % getWorldHeight()
        #can move anywhere
        setAgentAt(self.x,self.y,noAgentId)
        self.x = xNew
        self.y = yNew
        setAgentAt(self.x,self.y,self.type)
        self.loseEnergy()
        
        """
        if self.manger <= -1:
            if getAgentAt(self.x, self.y) == fishId:
                self.eatFish()
            elif getObjectAt(self.x, self.y) == honeyId:
                self.eatHoney()
        """
        if self.manger == 0:
            if getObjectAt(self.x, self.y) in {treeId,burnedTreeId}:
                setObjectAt(self.x, self.y, cacaArbreId)
                shitTreeList.append((self.x, self.y))
            else:
                setObjectAt(self.x, self.y, cacaId)
                shitList.append((self.x, self.y))
            if verbose == True:
                print ("agent of type ",str(self.type),"took a shit at (",self.x,",",self.y,")")
        if verbose == True:
            print ("agent of type ",str(self.type),"located at (",self.x,",",self.y,")")
        return

    def reproduce(self):  
        xNew, yNew = BasicAgent.reproduce(self)
        if xNew is not None and yNew is not None and Ours.maxBear > getSameKind(self.type)or getSameKind(self.type) < Ours.minBear and random() < Ours.pReprodBear:
            newBear = Ours(bearId, xNew, yNew)
            agentsInformation['agents'].append(newBear)
            if verbose == True:
                print ("agent of type ",str(self.type),"reproduced at (",self.x,",",self.y,")")
        return
    
    def eatFish(self):
        for p in [-1, 0, 1]:
            for q in [-1, 0, 1]:
                if getAgentAt((self.x + p + getWorldWidth())%getWorldWidth(), (self.y + q + getWorldHeight())%getWorldHeight()) == fishId:
                    prey = getInstanceAt((self.x + p + getWorldWidth())%getWorldWidth(), (self.y + q + getWorldHeight())%getWorldHeight())
                    if prey is not None:
                        prey.killAgent()
                        self.setEnergy(1)
                        if self.manger < 0:
                            self.manger = 10
                        if verbose == True:
                            print ("agent of type ",str(self.type),"ate a fish at (",self.x,",",self.y,")")

    
    def eatHoney(self):
        for p in [-1, 0, 1]:
            for q in [-1, 0, 1]:
                if getObjectAt((self.x + p + getWorldWidth())%getWorldWidth(), (self.y + q + getWorldHeight())%getWorldHeight()) == honeyId:
                        self.energy += math.ceil(CONCENTRATION*pourcentageMiel)
                        if self.manger < 0:
                            self.manger = 10
                        if verbose == True:
                            print ("agent of type ",str(self.type),"ate honey at (",self.x,",",self.y,")")
    
    def getEnergy(self):
        print("Energie : ", self.energy)
        return
    
    def nearestFood(self):
        honeyX, honeyY = honeyPos[0]
        dist1 = getDistance(honeyX, honeyY, self.x, self.y)
        for i in honeyPos:
            posX, posY = i 
            dist1 = getDistance(honeyX, honeyY, self.x, self.y)
            dist2 = getDistance(posX, posY, self.x, self.y)
            if dist2 < dist1:
                honeyX, honeyY = posX, posY 
        

        fishX, fishY = 0, 0
        dist1 = getDistance(fishX, fishY, self.x, self.y)
        for i in agentsInformation['agents']:
            if i.type == fishId:
                dist1 = getDistance(fishX, fishY, self.x, self.y)
                dist2 = getDistance(i.x, i.y, self.x, self.y)
                if dist2 < dist1:
                    fishX, fishY = i.x, i.y 
        
        return min((honeyX, honeyY), (fishX, fishY))
    
    def moveToNearestFood(self):
        X, Y = self.nearestFood()
        tmpX = X 
        tmpY = Y  
        if tmpX > 0:
            if tmpY > 0:
                self.move2(1, 1)
            elif tmpY < 0 :
                self.move2(1, - 1)
            else:
                self.move2(1, 0 )
        elif tmpX == 0:
            if tmpY > 0:
                self.move2(0, 1)
            else:
                self.move2(0,-1)
        else:
            if tmpY > 0:
                self.move2(-1, 1)
            elif tmpY < 0 :
                self.move2(-1, -1)
            else:
                self.move2(-1, 0)       
        
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### AJOUTS ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###

def setCoord(x_offset, y_offset, terrain, hauteur):
    for x in range( len( terrain[0] ) ):
        for y in range( len( terrain ) ):
            setTerrainAt( x+x_offset, y+y_offset, terrain[x][y] )
            setHeightAt( x+x_offset, y+y_offset, hauteur[x][y] )
            setObjectAt( x+x_offset, y+y_offset, -1 ) # add a virtual object: not displayed, but used to forbid agent(s) to come here.

def setCoord2(x_offset, y_offset, terrain, hauteur):# version accumulative
    for x in range( len( terrain[0] ) ):
        for y in range( len( terrain ) ):
            if terrain[x][y]!=0:
                setTerrainAt( x+x_offset, y+y_offset, terrain[x][y] )
                setHeightAt2( x+x_offset, y+y_offset, hauteur[x][y] )
                setObjectAt( x+x_offset, y+y_offset, 0 ) # add a virtual object: not displayed, but used to forbid agent(s) to come here.


### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
            #SHAPE
# add squarre shape
carre = [
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
]
carreHauteur = [
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
]

# L shape
L = [
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
]
LHauteur = [
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
]
# I Shape
I = [
    [ 1, 1, 1, 1, 1 ],
    [ 0, 1, 1, 1, 0 ],
    [ 0, 0, 1, 0, 0 ],
    [ 0, 1, 1, 1, 0 ],
    [ 1, 1, 1, 1, 1 ],
]
IHauteur = [
    [ 1, 1, 1, 1, 1 ],
    [ 0, 1, 1, 1, 0 ],
    [ 0, 0, 1, 0, 0 ],
    [ 0, 1, 1, 1, 0 ],
    [ 1, 1, 1, 1, 1 ],
]
#Zshape
Z = [
    [ 1, 1, 1, 1, 1 ],
    [ 0, 0, 1, 1, 0 ],
    [ 0, 1, 1, 0, 0 ],
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 1, 1, 1 ],
]
ZHauteur = [
    [ 1, 1, 1, 1, 1 ],
    [ 0, 0, 1, 1, 0 ],
    [ 0, 1, 1, 0, 0 ],
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 1, 1, 1 ],
]
#E-shape

E = [
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 0, 0 ],
    [ 1, 1, 1, 1, 0 ],
    [ 1, 1, 1, 0, 0 ],
    [ 1, 1, 1, 1, 1 ],
]
EHauteur = [
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 0, 0 ],
    [ 1, 1, 1, 1, 0 ],
    [ 1, 1, 1, 0, 0 ],
    [ 1, 1, 1, 1, 1 ],
]
# add another pyramid-shape building with a tree on top
building2TerrainMap = [
    [ 0, 1, 1, 1, 0 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 0, 1, 1, 1, 0 ]
]
building2HeightMap = [
    [ 0, 1, 1, 1, 0 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 0, 1, 1, 1, 0 ]
]

patternmap =[(carre,carreHauteur),(L,LHauteur),(I,IHauteur),(Z,ZHauteur),(E,EHauteur),(building2TerrainMap,building2HeightMap)]

rotation =[[[0,0,0,0,1],
            [0,0,0,1,0],
            [0,0,1,0,0],
            [0,1,0,0,0],
            [1,0,0,0,0],],
            [[1,0,0,0,0],
            [0,1,0,0,0],
            [0,0,1,0,0],
            [0,0,0,1,0],
            [0,0,0,0,1],]]

#MULTIPLIE DES MATRIX UNIQUEMENT POUR MATRICE CARRE
def multMatrix(M1,M2):
    result=[[0 for i in range(len(M2))] for j in range(len(M2))]
    for i in range(len(M1)):
        for j in range(len(M2[0])):
            for k in range(len(M2)):
                result[i][j] += M1[i][k] * M2[k][j]
    return result
###########################################################################

def randCollePattern(offsetX,offsetY, listpattern) :
    patternTerrain,patternHauteur=listpattern[randint(0,len(listpattern)-1)] #on prend l'element et on defait le couple

    #opelem gauss colone
    randrotC=rotation[randint(0,1)] 
    patternTerrain,patternHauteur=multMatrix(patternTerrain,randrotC),multMatrix(patternHauteur,randrotC)

    #opelem gauss ligne
    randrotL=rotation[randint(0,1)] 
    patternTerrain,patternHauteur=multMatrix(randrotL,patternTerrain),multMatrix(randrotL,patternHauteur)

    #on colle le pattern sur la map
    setCoord2(offsetX, offsetY,patternTerrain,patternHauteur)
    return

def initWorld():
    global xAgent, yAgent

    #on prend un pattern au hasard et on colle au milieux de la map
    X=(worldHeight//2-1)
    Y=(worldWidth//2-1)
    for i in range(worldHeight//3): #c'est ici qu'on regle de ratio de terre
        #on repete l'operation factoriel taille de la map pour avoir une terre pleine
        #ile en forme de carre
        [randCollePattern(  (X+randint((-i) ,(i)))%(worldHeight-(5+3))+3 ,(Y+randint((-i) ,(i)))%(worldWidth-(5+3))+3 , patternmap) for y in range(2*i)] 
        #ile en forme d'etoile
        #[randCollePattern(  (X+i*[1,-1,0][randint(0,2)]+randint((-3),(3)))%(worldHeight-(5+3))+3 ,(Y+i*[1,-1,0][randint(0,2)]+randint((-3),(3)))%(worldWidth-(5+3))+3 , patternmap) for y in range(i)] 

    x_offset = 4
    y_offset = 13
    for x in range( len( building2TerrainMap[0] ) ):
        for y in range( len( building2TerrainMap ) ):
            setTerrainAt( x+x_offset, y+y_offset, building2TerrainMap[y][x] )
            setHeightAt( x+x_offset, y+y_offset, building2HeightMap[y][x] )
            setObjectAt( x+x_offset, y+y_offset, -1 ) # add a virtual object: not displayed, but used to forbid agent(s) to come here.
    setObjectAt( x_offset+3, y_offset+4, 7 )

    for i in range(Poisson.minFish):
        agentsInformation['agents'].append(Poisson(fishId))
    for i in range(Ours.minBear):
        agentsInformation['agents'].append(Ours(bearId))

    nbTrees =  math.ceil(CONCENTRATION*pourcentageArbre ) 
    #print("ARBRE:",nbTrees)
    for i in range(nbTrees):
        x = randint(0,getWorldWidth()-1)
        y = randint(0,getWorldHeight()-1)
        while getTerrainAt(x,y) != 1 and getObjectAt(x,y, 1) != 1:
            x = randint(0,getWorldWidth()-1)
            y = randint(0,getWorldHeight()-1)
        setObjectAt(x,y,treeId)
        treeList.append((x, y))
    """
    nbBurningTrees = 15
    for i in range(nbBurningTrees):
        x = randint(0,getWorldWidth()-1)
        y = randint(0,getWorldHeight()-1)
        while getTerrainAt(x,y) != 1 and getObjectAt(x,y, 1) != 1:
            x = randint(0,getWorldWidth()-1)
            y = randint(0,getWorldHeight()-1)
        setObjectAt(x, y,burningTreeId)
    """

    nbHoney = math.ceil(CONCENTRATION*pourcentageMiel)
    for i in range(nbHoney):
        x = randint(0,getWorldWidth()-1)
        y = randint(0,getWorldHeight()-1)
        while getTerrainAt(x,y) != 1 and getObjectAt(x,y, 1) != 1:
            x = randint(0,getWorldWidth()-1)
            y = randint(0,getWorldHeight()-1)
        setObjectAt(x,y,honeyId)
        honeyPos.append((x, y))

    
    

##

def stepWorld( it = 0 ):
    global xAgent, yAgent, xViewOffset, yViewOffset

    pygame.draw.rect(screen, (0,0,0), (0, 0, screenWidth, screenHeight), 0) # overkill - can be optimized. (most sprites are already "naturally" overwritten)
    

    for y in range(getViewHeight()):
        for x in range(getViewWidth()):
            # assume: north-is-upper-right

            xTile = ( xViewOffset + x + getWorldWidth() ) % getWorldWidth()
            yTile = ( yViewOffset + y + getWorldHeight() ) % getWorldHeight()

            heightNoise = -8 #en pixel (permet de reajuster le niveau de l'eau)

            if addNoise % 3 == 1: # mode1
                if terrainMap[yTile][xTile]==0:
                    # v1.
                    heightNoise = math.sin((it)/23+yTile) * math.sin((it)/7+xTile) * heightMultiplier/10 + math.cos((it)/17+yTile+xTile) * math.cos((it)/31+yTile) * heightMultiplier
                    heightNoise = math.sin((it)/199) * heightNoise
            elif addNoise % 3 == 2:
                if terrainMap[yTile][xTile]==0:
                    # v2.
                    heightNoise = math.sin((it)/13+yTile*19) * math.cos((it)/17+xTile*41) * heightMultiplier
                    heightNoise = math.sin((it)/199) * heightNoise


            height = getHeightAt( xTile , yTile ) * heightMultiplier + heightNoise

            xScreen = xScreenOffset + x * tileTotalWidth / 2 - y * tileTotalWidth / 2
            yScreen = yScreenOffset + y * tileVisibleHeight / 2 + x * tileVisibleHeight / 2 - height

            

            screen.blit( tileType[ getTerrainAt( xTile , yTile ) ] , (xScreen, yScreen)) # display terrain

            for level in range(objectMapLevels):
                if getObjectAt( xTile , yTile , level)  > 0: # object on terrain?
                    screen.blit( objectType[ getObjectAt( xTile , yTile, level) ] , (xScreen, yScreen - heightMultiplier*(level+1) ))

            if getAgentAt( xTile, yTile ) != 0: # agent on terrain?
                screen.blit( agentType[ getAgentAt( xTile, yTile ) ] , (xScreen, yScreen - heightMultiplier ))

    return

def stepAgents(it = 0):
    # move agent
    if it % (maxFps/10) == 0:
        shuffle(agentsInformation['agents']) # shuffle agents in in-place (i.e. agents is modified)
        
        for a in agentsInformation['agents']:   
            if a.type == fishId and random() < 0.5:
                a.moveToMate()
            else:
                if a.type == bearId:
                    a.manger-=1
                    
                    if a.manger <= 0:
                        a.moveToNearestFood()
                        #continue
                    
                    if a.manger > 0:
                        a.move3()
                        continue
                    
                a.move()
            #if random() < 0.08:
            a.reproduce()
    return
### ### ### ### ### ### ### #### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### FIRE ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### #### ### ### ### ### ### ### ### ###

#firstFire = False 
#xFire, yFire = None, None

def noMoreObject(obj, level = 1):
    boolean = True 
    for i in range(getWorldWidth()):
        for j in range(getWorldHeight()):
            if getObjectAt(i, j, level) == obj:
                boolean = False
    return boolean

"""
def spreadFire(x, y):
    treeNeighbors = []
    for i in [-1, 0, 1]:
        for j in [-1, 0, 1]:
            if i == 0 and j == 0:
                continue
            if getObjectAt(x+i, y+j, 1) in {1, 5}:#arbre caca ou normal
                setObjectAt(x+i, y+j, burningTreeId)
                treeNeighbors.append((x+i, y+j))
    return treeNeighbors

def neighborsFire(x, y, rayon = 1):
    treeNeighbors = []
    for i in range(-rayon, rayon+1):
        for j in range(-rayon, rayon+1):
            if i == 0 and j == 0: #cas où on tombe sur notre case actuelle, on saute !
                continue
            xNeighbor = (x + i + getWorldWidth()) % getWorldWidth()
            yNeighbor = (y + j + getWorldHeight()) % getWorldHeight()
            treeNeighbors.append((xNeighbor, yNeighbor))
    return treeNeighbors 
"""

def startFire():
    """
    x = randint(0,getWorldWidth()-1)
    y = randint(0,getWorldHeight()-1)
    while getTerrainAt(x,y) != grassId and getObjectAt(x,y,1) != treeId:
        x = randint(0,getWorldWidth()-1)
        y = randint(0,getWorldHeight()-1)
    """
    if len(treeList) > 0:
        shuffle(treeList)
        x,y=treeList[0]
        setObjectAt(x,y,noObjectId)
        setObjectAt(x,y,burningTreeId)
        treeList.remove((x, y))
        burningTreeList.append((x, y))
        return x, y 

def startFire2(x, y):
    setObjectAt(x,y,noObjectId)
    setObjectAt(x,y,burningTreeId)
    treeList.remove((x, y))
    burningTreeList.append((x, y))
    return x, y 

def spreadFire(rayon = 2):
    moore = {i for i in range(-rayon,rayon+1)}
    copyTree = copy.deepcopy(treeList)
    copyBTree = copy.deepcopy(burningTreeList)

    newBurningTreeList = []
    for i1, i2 in copyBTree:
        for j1, j2 in copyTree:
            if j1-i1 in moore and j2-i2 in moore :
                x,y=startFire2(j1, j2)
                copyTree.remove((x,y))
                newBurningTreeList.append((x, y))
    #on remplace tous les arbre qui brule par des arbre eteint.
    for x,y in copyBTree:
        setObjectAt(x,y,burnedTreeId)

    burningTreeList.clear()
    return newBurningTreeList
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### COMPTEUR ### ### ### ### ### ### ### ##
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###

def MajScore(font,it):
    a=getSameKind(bearId)
    b=getSameKind(fishId)
    c=len(treeList)
    ScOurs = font.render(f"Nb Ours : {a} / {Ours.maxBear}", True, (255, 255, 255))
    screen.blit(ScOurs, (0, 0))
    ScFish = font.render(f"Nb Poisson : {b} / {Poisson.maxFish}", True, (255, 255, 255))
    screen.blit(ScFish, (0, 20))
    ScArbre= font.render(f"Nb Arbre : {c} / {NBArbre}", True, (255, 255, 255))
    screen.blit(ScArbre,(0,40))
    csvappend(filename,[[it, a,b,c]])

def Fin(font):
    affiche = font.render(f"Game Over", True, (255, 255, 255))
    screen.blit(affiche, (((screenWidth-6*37)/2), 2*37))

def Pause():
    pause=True
    
    while pause==True:
        for event in pygame.event.get():
            #quitte la simu quand on veut
            if event.type == QUIT:
                pygame.quit()
                sys.exit()
            if event.type == KEYUP:
                #idem
                if event.key == K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                #barra space: pour dépause
                if event.key == K_SPACE:
                    pause=False



### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###

timestamp = datetime.datetime.now().timestamp()

displayWelcomeMessage()

initWorld()
NBArbre=len(treeList)
font = pygame.font.SysFont(None, 25)
font2= pygame.font.SysFont(None, 60)
print ("initWorld:",datetime.datetime.now().timestamp()-timestamp,"second(s)")
timeStampStart = timeStamp = datetime.datetime.now().timestamp()

it = itStamp = 0

userExit = False
Affichage=False
while userExit == False:
    if it != 0 and it % 100 == 0 and verboseFps:
        print ("[fps] ", ( it - itStamp ) / ( datetime.datetime.now().timestamp()-timeStamp ) )
        timeStamp = datetime.datetime.now().timestamp()
        itStamp = it

    #screen.blit(pygame.font.render(str(currentFps), True, (255,255,255)), (screenWidth-100, screenHeight-50))

    stepWorld(it)

    if treeList==[] and burningTreeList ==[]:#condition de game over
        Fin(font2)
    else:
        stepAgents(it)

    #if getSameKind(fishId) == 0:
    #setFire()
    if random() < (len(shitList) + len(shitTreeList)) / (100*len(treeList)+1):
        startFire()
    if(it%150==0):
        burningTreeList =spreadFire()

    ####################Key COMMAND######################
    # continuous stroke
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT] and not ( keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] ) and xViewOffset > 0:
        xViewOffset  = (xViewOffset - 1 + getWorldWidth() ) % getWorldWidth()
        if verbose:
            print("View at (",xViewOffset ,",",yViewOffset,")")
    elif keys[pygame.K_RIGHT] and not ( keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] ) and xViewOffset + viewWidth < getWorldWidth():
        xViewOffset = (xViewOffset + 1 ) % getWorldWidth()
        if verbose:
            print("View at (",xViewOffset ,",",yViewOffset,")")
    elif keys[pygame.K_DOWN] and not ( keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] ) and (yViewOffset + viewHeight < getWorldHeight()):
        yViewOffset = (yViewOffset + 1 )
        if verbose:
            print("View at (",xViewOffset,",",yViewOffset,")")
    elif keys[pygame.K_UP] and not ( keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] ) and yViewOffset > 0:
        yViewOffset = (yViewOffset - 1 + getWorldHeight() ) % getWorldHeight()
        if verbose:
            print("View at (",xViewOffset,",",yViewOffset,")")

    # single stroke
    for event in pygame.event.get():
        #condition d'arret
        if event.type == QUIT:
            pygame.quit()
            sys.exit()
        #si on relache le bouton
        if event.type == KEYUP:
            #echap: pour sortir du jeux
            if event.key == K_ESCAPE:
                userExit = True
            #barra space: pour pause
            elif event.key == K_SPACE:
                Pause()
            #Shit+n: pour changer les vagues
            elif event.key == pygame.K_n and pygame.key.get_mods() & pygame.KMOD_SHIFT:
                addNoise +=1
                print ("noise is",addNoise%3==0)
            #shift+a: pour mettre l'affichage
            elif pygame.key.get_mods() & pygame.KMOD_SHIFT and event.key == pygame.K_a:
                Affichage=not Affichage
            #s: prend des screenshots
            elif event.key == pygame.K_s:
                pygame.image.save(screen, "capture"+str(it)+".png")
            #v: pour verbose (afficher les details)
            elif event.key == pygame.K_v:
                verbose = not(verbose)
                print ("verbose is",verbose)
            #f: affiche les fps (toutes les 100 iteration)
            elif event.key == pygame.K_f:
                verboseFps = not(verboseFps)
                print ("verbose FPS is",verboseFps)
            #fleche: les direction de la camera
            elif event.key == pygame.K_LEFT and pygame.key.get_mods() & pygame.KMOD_SHIFT and xViewOffset > 0:
                xViewOffset  = (xViewOffset - 1 + getWorldWidth() ) % getWorldWidth()
                if verbose:
                    print("View at (",xViewOffset ,",",yViewOffset,")")
            elif event.key == pygame.K_RIGHT and pygame.key.get_mods() & pygame.KMOD_SHIFT and xViewOffset + viewWidth < getWorldWidth() :
                xViewOffsevt = (xViewOffset + 1 ) % getWorldWidth()
                if verbose:
                    print("View at (",xViewOffset ,",",yViewOffset,")")
            elif event.key == pygame.K_DOWN and pygame.key.get_mods() & pygame.KMOD_SHIFT and yViewOffset + viewHeight < getWorldHeight():
                yViewOffset = (yViewOffset + 1 + getWorldHeight()) % getWorldHeight() 
                if verbose:
                    print("View at (",xViewOffset,",",yViewOffset,")")
            elif event.key == pygame.K_UP and pygame.key.get_mods() & pygame.KMOD_SHIFT and yViewOffset > 0 :
                yViewOffset = (yViewOffset - 1 + getWorldHeight() ) % getWorldHeight()
                if verbose:
                    print("View at (",xViewOffset,",",yViewOffset,")")
            #SHIFT+o: aggrandi le nombre de case mais pas de zoom et/ou dezoom
            elif event.key == pygame.K_o and not( pygame.key.get_mods() & pygame.KMOD_SHIFT ) :
                if viewWidth > 1:
                    viewWidth = viewWidth - 1
                    viewHeight = viewHeight - 1
                if verbose:
                    print ("View surface is (",viewWidth,",",viewHeight,")")
            #o: retreci le nombre de case du monde!
            elif event.key == pygame.K_o and pygame.key.get_mods() & pygame.KMOD_SHIFT:
                if viewWidth < worldWidth :
                    viewWidth = viewWidth + 1
                    viewHeight = viewHeight + 1
                if verbose:
                    print ("View surface is (",viewWidth,",",viewHeight,")")
    ##################FIN KEY COMMAND#########################################
    if Affichage :
        MajScore(font, it)
    pygame.display.flip()
    
    fpsClock.tick(maxFps) # recommended: 30 fps

    it += 1
    

fps = it / ( datetime.datetime.now().timestamp()-timeStampStart )
print ("[Quit] (", fps,"frames per second )")

pygame.quit()
sys.exit()# 
# Authors : Lili ZHENG and Emilie LIN
# 
# Based on: World of Isotiles from nicolas.bredeche(at)sorbonne-universite.fr
#
# Started: 2018-11-17
# purpose: basic code developped for teaching artificial life and ecological simulation at Sorbonne Univ. (SU)
# couse: L2, 2i013 Projet, "Vie Artificielle"
# licence: CC-BY-SA
#
# Credits for third party resources used in this project:
# - Assets: https://www.kenney.nl/ (great assets by Kenney Vleugels with *public domain license*)
#           https://craftpix.net/file-licenses/ 
#           <a href="https://fr.freepik.com/vecteurs-libre/ruche-abeille-style-dessin-anime-conception-illustration-brindille_36611128.htm#query=miel&position=13&from_view=search&track=sph">Image de logturnal</a> sur Freepik
# - https://www.uihere.com/free-cliparts/space-invaders-extreme-2-video-game-arcade-game-8-bit-space-invaders-3996521
#
# Random bookmarks:
# - scaling images: https://stackoverflow.com/questions/43196126/how-do-you-scale-a-design-resolution-to-other-resolutions-with-pygame
# - thoughts on grid worlds: http://www-cs-students.stanford.edu/~amitp/game-programming/grids/
# - key pressed? https://stackoverflow.com/questions/16044229/how-to-get-keyboard-input-in-pygame
# - basic example to display tiles: https://stackoverflow.com/questions/20629885/how-to-render-an-isometric-tile-based-world-in-python
# - pygame key codes: https://www.pygame.org/docs/ref/key.html
# - pygame capture key combination: https://stackoverflow.com/questions/24923078/python-keydown-combinations-ctrl-key-or-shift-key
# - methods to initialize a 2D array: https://stackoverflow.com/questions/2397141/how-to-initialize-a-two-dimensional-array-in-python
# - bug with SysFont - cf. https://www.reddit.com/r/pygame/comments/1fhq6d/pygamefontsysfont_causes_my_script_to_freeze_why/
#       myfont = pygame.font.SysFont(pygame.font.get_default_font(), 16)
#       myText = myfont.render("Hello, World", True, (0, 128, 0))
#       screen.blit(myText, (screenWidth/2 - text.get_width() / 2, screenHeight/2 - text.get_height() / 2))
#       ... will fail.

import sys
import datetime
from random import *
import math
import time
import copy
from Launcher import debut
import pygame
from pygame.locals import *
import csv
from cvsWriter import csvappend,csvwrite

filename = sys.argv[1] #le fichier entre en param 
#Creation entete du fichier et vide le fichier
csvwrite(filename, [["#it",'Ours', 'Poisson', 'Arbre']])

versionTag = "2023-03-19_3h03"

### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###

# display screen dimensions
screenWidth = 930 #930
screenHeight = 640 #640
size=1 #valeur compris entre 1,2
# world dimensions (ie. nb of cells in total)
worldWidth = 32*size
worldHeight = 32*size

# concentration de map pour un multiple de 32
# après avoir fait un echantillonage, on obtient une equation du type ax = y 
# avec x la taille de la map, a le coef directeur et y la concentration terre/map
CONCENTRATION = 1559/(32**2 * 2)*worldWidth*worldHeight
pourcentageArbre = 0.2
pourcentageMiel = pourcentageArbre * 0.015

# set surface of displayed tiles (ie. nb of cells that are rendered) -- must be superior to worldWidth and worldHeight
viewWidth = 32 #32
viewHeight = 32 #32

scaleMultiplier = 0.25 # re-scaling of loaded images

objectMapLevels = 8 # number of levels for the objectMap. This determines how many objects you can pile upon one another.

# set scope of displayed tiles
xViewOffset = 0
yViewOffset = 0

addNoise = 1

maxFps = 30 # set up maximum number of frames-per-second

verbose = False # display message in console on/off
verboseFps = False # display FPS every once in a while



### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###


pygame.init()

debut()

pygame.key.set_repeat(5,5)

fpsClock = pygame.time.Clock()

screen = pygame.display.set_mode((screenWidth, screenHeight), DOUBLEBUF)


pygame.display.set_caption('Echo-System')

###

# spritesheet-specific -- as stored on the disk ==> !!! here, assume 128x111 with 64 pixels upper-surface !!!
# Values will be updated *after* image loading and *before* display starts
tileTotalWidth = 111  # width of tile image
tileTotalHeight = 128 # height of tile image
tileVisibleHeight = 64 # height "visible" part of the image, i.e. top part without subterranean part

###
"""
Et on les lie à des variables identifiants 
On chargera les images objectType[arbreId] 
Tel que objectType : la selection d'image
Et arbreId : le choix de l'image
"""

def loadImage(filename):
    image = pygame.image.load(filename).convert_alpha()
    image = pygame.transform.scale(image, (int(tileTotalWidth*scaleMultiplier), int(tileTotalHeight*scaleMultiplier)))
    return image

tileType = [
    loadImage('assets/basic111x128/platformerTile_05.png'), #water
    loadImage('assets/basic111x128/voxelTile_55.png'), # grass
    loadImage('assets/basic111x128/platformerTile_33.png'), # brick
    loadImage('assets/basic111x128/abstractTile_12.png'), # blue grass (?)
    loadImage('assets/basic111x128/abstractTile_09.png'), # grey brock
    loadImage('assets/basic111x128/platformerTile_04.png') #sand
]

objectType = [
    None, # default -- never drawn 0
    loadImage('assets/basic111x128/tree_small_NW_ret.png'), # normal tree 1
    loadImage('assets/basic111x128/blockHuge_N_ret.png'), # construction block 2
    loadImage('assets/other/fire.png'), # burning tree / fire 3
    loadImage('assets/other/honey.png'), #honey 4
    loadImage('assets/basic111x128/cacarbre1.png'),#cacarbre 5
    loadImage('assets/basic111x128/tronc.png'), #tronc 6
    loadImage('assets/basic111x128/tree_V.png'), #ARBRE DE LA VIE WSH 7
    loadImage('assets/basic111x128/caca.png') #cacaemote 8
]

agentType = [
    None, # default -- never drawn
    loadImage('assets/basic111x128/invader_ret.png'), # invader
    loadImage('assets/craftpix/Icons_04.png'), #fish
    loadImage('assets/other/ours.png'), #ours
    loadImage('assets/other/ourson.png') #ourson haribo
]

noObjectId = noAgentId = 0
waterId = 0
grassId = 1
treeId = 1
burningTreeId = 3
burnedTreeId = 6
honeyId = 4
invaderId = 1
fishId = 2
bearId = 3
blockId = 2
cacaId = 8
cacaArbreId = 5


###

# re-scale reference image size -- must be done *after* loading sprites
tileTotalWidth = tileTotalWidth * scaleMultiplier  # width of tile image, as stored in memory
tileTotalHeight = tileTotalHeight * scaleMultiplier # height of tile image, as stored in memory
tileVisibleHeight = tileVisibleHeight * scaleMultiplier # height "visible" part of the image, as stored in memory

heightMultiplier = tileTotalHeight/2 # should be less than (or equal to) tileTotalHeight

###

terrainMap = [x[:] for x in [[0] * worldWidth] * worldHeight]
heightMap  = [x[:] for x in [[0] * worldWidth] * worldHeight]
objectMap = [ [ [ 0 for i in range(worldWidth) ] for j in range(worldHeight) ] for k in range(objectMapLevels) ]
agentMap   = [x[:] for x in [[0] * worldWidth] * worldHeight]

###

# set initial position for display on screen
xScreenOffset = screenWidth/2 - tileTotalWidth/2
yScreenOffset = 3*tileTotalHeight # border. Could be 0.

###

# collection of agents 
agentsInformation = {
    'agents' : [],
    'fish_pheromones' : [x[:] for x in [[0] * worldWidth] * worldHeight],
    'salinite' : 0
}


honeyPos = []
treeList = []
burningTreeList = []
shitList = []
shitTreeList = []

### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###


def displayWelcomeMessage():

    print ("")
    print ("=-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-=")
    print ("=-=         Echo-System                         =-=")
    print ("=-=         LU2IN013                            =-=") 
    print ("=-=                                             =-=") 
    print ("=-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-=")
    print (">> v.",versionTag)
    print ("")

    print ("Screen resolution : (",screenWidth,",",screenHeight,")")
    print ("World surface     : (",worldWidth,",",worldHeight,")")
    print ("View surface      : (",viewWidth,",",viewHeight,")")
    print ("Verbose all       :",verbose)
    print ("Verbose fps       :",verboseFps)
    print ("Maximum fps       :",maxFps)
    print ("")

    print ("# Hotkeys:")
    print ("\tcursor keys : move around (use shift for tile-by-tile move)")
    print ("\tv           : verbose mode")
    print ("\tf           : display frames-per-second")
    print ("\to           : decrease view surface")
    print ("\tO           : increase view surface")
    print ("\tESC         : quit")
    print ("\tN           : change wave mode")
    print ("")

    return

def getWorldWidth():
    return worldWidth

def getWorldHeight():
    return worldHeight

def getViewWidth():
    return viewWidth

def getViewHeight():
    return viewHeight

def getTerrainAt(x,y):
    return terrainMap[y][x]

def setTerrainAt(x,y,type):
    terrainMap[y][x] = type

def getHeightAt(x,y):
    return heightMap[y][x]

def setHeightAt(x,y,height):
    heightMap[y][x] = height

def setHeightAt2(x,y,height): #version accumulative
    if heightMap[y][x]<height:
        heightMap[y][x] = height

def getObjectAt(x,y,level=0):
    if level < objectMapLevels:
        return objectMap[level][y][x]
    else:
        print ("[ERROR] getObjectMap(.) -- Cannot return object. Level does not exist.")
        return 0

def setObjectAt(x,y,type,level=0): # negative values are possible: invisible but tangible objects (ie. no display, collision)
    if level < objectMapLevels:
        objectMap[level][y][x] = type
    else:
        print ("[ERROR] setObjectMap(.) -- Cannot set object. Level does not exist.")
        return 0

def getAgentAt(x,y):
    return agentMap[y][x]

def setAgentAt(x,y,type):
    agentMap[y][x] = type

def getFishPheromones(x, y):
    return agentsInformation['fish_pheromones'][x][y]

def setFishPheromonesAt(x, y, ph):
    agentsInformation['fish_pheromones'][x][y] += ph 

def getMooreNeighborhood(x, y):
    neighborhood = {}
    for i in [-1, 0, 1]:
        for j in [-1, 0, 1]:
            if i != 0 and j != 0:
                neighborhood.update({getFishPheromones(i, j) : (x + i, y + j)})
    return neighborhood

def getInstanceAt(x, y):
    for i in agentsInformation['agents']:
        if i.x == x and i.y == y:
            return i
    
    return None



def getDistance(x1, y1, x2, y2):
    return math.sqrt((y2-y1)**2 + (x2-x1)**2)

def getSameKind(kind):
    population = 0
    for i in agentsInformation['agents']:
        if i.type == kind:
            population += 1
    return population

### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### Agents
###
###

class BasicAgent:
    ident = 0
    def __init__(self,imageId, x = None, y = None, energy = 10):
        self.type = imageId
        BasicAgent.ident = BasicAgent.ident + 1
        self.id = BasicAgent.ident
        self.dirX = [-1, 0, +1][randint(0,2)]
        self.dirY = [-1, 0, +1][randint(0,2)] 
        self.reset()
        if x is not None and y is not None:
            self.move2(x, y)
        self.energy = energy
        return

    def reset(self):
        self.x = randint(0,getWorldWidth()-1)
        self.y = randint(0,getWorldWidth()-1)
        while getTerrainAt(self.x,self.y) != 0 or getObjectAt(self.x,self.y) != 0 or getAgentAt(self.x,self.y) != 0:
            self.x = randint(0,getWorldWidth()-1)
            self.y = randint(0,getWorldHeight()-1)
        setAgentAt(self.x,self.y,self.type)
        return

    def move(self):
        pass 

    def move2(self,xNew,yNew):
        success = False
        if getObjectAt( (self.x+xNew+worldWidth)%worldWidth , (self.y+yNew+worldHeight)%worldHeight ) == 0 and getAgentAt(self.x,self.y) != 0: 
            setAgentAt( self.x, self.y, noAgentId)
            self.x = ( self.x + xNew + worldWidth ) % worldWidth
            self.y = ( self.y + yNew + worldHeight ) % worldHeight
            setAgentAt( self.x, self.y, self.type)
            success = True
        if verbose == True:
            if success == False and verbose:
                print ("agent of type ",str(self.type)," cannot move.")
            else:
                print ("agent of type ",str(self.type)," moved to (",self.x,",",self.y,")")
        return

    def getPosition(self):
        return (self.x,self.y)
    
    def getDirection(self):
        return (self.dirX, self.dirY)

    def getType(self):
        return self.type

    def reproduce(self):  
        for i in agentsInformation['agents']:
            for p in [-1, 0, 1]:
                for q in [-1, 0, 1]:
                    if i != self and i.type == self.type:
                        if (self.x + p, self.y + q) == (i.x, i.y):
                            #if self.energy > 0:
                            return (self.x + p, self.y + q)
        return (None, None)
    
    def killAgent(self):
        setAgentAt(self.x,self.y,noAgentId)
        agentsInformation['agents'].remove(self)
        del self
        return 

    def loseEnergy(self):
        self.energy -= CONCENTRATION*getSameKind(self.type)
    
    def setEnergy(self, x):
        self.energy = self.energy + x

 ######################   
    def setCheatCodeEnergy(self, min, energyBoost):
        if getSameKind(self.type) == min:
            for i in agentsInformation['agents']:
                if i.type == self.type:
                    i.energy += energyBoost 
            #agentsInformation['fish_pheromones'] = [x[:] for x in [[0] * worldWidth] * worldHeight]
        return 
 #######################

class Poisson(BasicAgent):
    fishEnergy = 30
    maxFish = round(CONCENTRATION*pourcentageArbre)//(3*size)
    minFish = round(CONCENTRATION*0.008)
    pReprodFish = 0.0005
    def __init__(self, imageId = 2, x = None, y = None):
        BasicAgent.__init__(self, imageId, x, y, Poisson.fishEnergy)

    def move(self):
        xNew = self.x
        yNew = self.y
        attempt = 5
        if random() < 0.5:
            xNew = ( self.x + [-1,+1][randint(0,1)] + getWorldWidth() ) % getWorldWidth()
            while getTerrainAt(xNew,self.y) == 1:
                xNew = ( self.x + [-1,+1][randint(0,1)] + getWorldWidth() ) % getWorldWidth()
                attempt = attempt - 1
                if attempt > 0:
                    return 
            
        else:
            yNew = ( self.y + [-1,+1][randint(0,1)] + getWorldHeight() ) % getWorldHeight()
            while (getTerrainAt(self.x,yNew) == 1):
                yNew = ( self.y + [-1,+1][randint(0,1)] + getWorldHeight() ) % getWorldHeight()
                attempt = attempt - 1
                if attempt > 0:
                    return
        
        if getObjectAt(xNew,yNew) in {waterId, cacaId} and getAgentAt(xNew,yNew) != fishId and getAgentAt(xNew, yNew) == noAgentId: #don't collide with object and an instance of same kind
            setAgentAt(self.x,self.y,noAgentId)
            self.x = xNew
            self.y = yNew
            setAgentAt(self.x,self.y,self.type)
            setFishPheromonesAt(self.x, self.y, 1)
            #self.eatCaca()
            #self.loseEnergy()
        if verbose == True:
            print ("agent of type ",str(self.type),"located at (",self.x,",",self.y,")")
        return

    def moveToMate(self):
        buffer = getMooreNeighborhood(self.x, self.y)
        max_pheromones = max(buffer.keys())
        xNew, yNew = buffer[max_pheromones]
        xNew = (xNew + getWorldWidth()) % getWorldWidth()
        yNew = (yNew + getWorldHeight()) % getWorldHeight()

        if getObjectAt(xNew,yNew) in {waterId, cacaId} and getTerrainAt(xNew,yNew) != 1 and getAgentAt(xNew, yNew) == noAgentId: # dont move if collide with object or is on land
            setAgentAt(self.x,self.y,noAgentId)
            self.x = xNew
            self.y = yNew
            setAgentAt(self.x,self.y,self.type)
            setFishPheromonesAt(self.x, self.y, 1)
            self.setCheatCodeEnergy(Poisson.minFish,Poisson.fishEnergy)
        if verbose == True:
            print ("agent of type ",str(self.type),"located at (",self.x,",",self.y,")")
        return


    """
    def moveToMate(self):
        buffer = getMooreNeighborhood(self.x, self.y)
        max_pheromones = max(buffer.keys())
        xNew, yNew = buffer[max_pheromones]
        disparait=True

        if (xNew>getWorldWidth() or xNew<0 or yNew>getWorldHeight() or yNew<0) and random() < (0.5):#ajouter a la proba le nombre de phero dans la map diviser 1000
            disparait=False

        xNew = (xNew + getWorldWidth()) % getWorldWidth()
        yNew = (yNew + getWorldHeight()) % getWorldHeight()
        if not disparait :
            if getObjectAt(xNew,yNew) == 0 and getTerrainAt(xNew,yNew) != 1 and getAgentAt(xNew,yNew) != fishId: # bouge si pas d'objet, ni de terre, ni d'autres agents
                setAgentAt(self.x,self.y,noAgentId)
                self.x = xNew
                self.y = yNew
                setAgentAt(self.x,self.y,self.type)
                setFishPheromonesAt(self.x, self.y, 1)
                self.loseEnergy()
            if verbose == True:
                print ("agent of type ",str(self.type),"located at (",self.x,",",self.y,")")
        else :
            pass
            #self.killAgent()
        return
    """

    def reproduce(self):  
        xNew, yNew = BasicAgent.reproduce(self)
        if (xNew is not None and yNew is not None and Poisson.maxFish > getSameKind(self.type)) or getSameKind(self.type) < Poisson.minFish and random() < Poisson.pReprodFish:
            newFish = Poisson(fishId)
            agentsInformation['agents'].append(newFish)
            self.energy = self.energy - 2
            if verbose == True:
                print ("agent of type ",str(self.type),"reproduced at (",self.x,",",self.y,")")
        return
    
    def eatCaca(self):
        if (self.x, self.y) in shitList:
            shitList.remove((self.x, self.y))
            setObjectAt(self.x, self.y, noObjectId)
            if verbose == True:
                print ("agent of type ",str(self.type),"ate at (",self.x,",",self.y,")")


class Ours(BasicAgent):
    maxBear = round(0.015*CONCENTRATION) 
    minBear = 5
    bearEnergy = 15
    pReprodBear = 0.5
    def __init__(self, imageId = 3, x = None, y = None):
        self.manger = -1
        super().__init__(imageId, x, y, Ours.bearEnergy)
        super().move2(getWorldWidth() // 2, getWorldHeight() // 2)
    
    def move(self):
        if getAgentAt(self.x, self.y) == fishId:
            self.eatFish()
        elif getObjectAt(self.x, self.y) == honeyId:
            self.eatHoney()

        xNew = self.x
        yNew = self.y
        if random() < 0.5:
            xNew = ( self.x + [-1,+1][randint(0,1)] + getWorldWidth() ) % getWorldWidth()
        else:
            yNew = ( self.y + [-1,+1][randint(0,1)] + getWorldHeight() ) % getWorldHeight()
        #can move anywhere
        setAgentAt(self.x,self.y,noAgentId)
        self.x = xNew
        self.y = yNew
        setAgentAt(self.x,self.y,self.type)
        self.loseEnergy()
        
        """
        if self.manger <= -1:
            if getAgentAt(self.x, self.y) == fishId:
                self.eatFish()
            elif getObjectAt(self.x, self.y) == honeyId:
                self.eatHoney()
        """
        if self.manger == 0:
            if getObjectAt(self.x, self.y) in {treeId,burnedTreeId}:
                setObjectAt(self.x, self.y, cacaArbreId)
                shitTreeList.append((self.x, self.y))
            else:
                setObjectAt(self.x, self.y, cacaId)
                shitList.append((self.x, self.y))
            if verbose == True:
                print ("agent of type ",str(self.type),"took a shit at (",self.x,",",self.y,")")
        if verbose == True:
            print ("agent of type ",str(self.type),"located at (",self.x,",",self.y,")")
        return
        
    
    def move2(self, xNew, yNew):
        if getAgentAt(self.x, self.y) == fishId:
            self.eatFish()
        elif getObjectAt(self.x, self.y) == honeyId:
            self.eatHoney()
        success = False
  
        setAgentAt( self.x, self.y, noAgentId)
        self.x = ( self.x + xNew + worldWidth ) % worldWidth
        self.y = ( self.y + yNew + worldHeight ) % worldHeight
        setAgentAt( self.x, self.y, self.type)
        success = True

        """
        if self.manger <= -1:
            if getAgentAt(self.x, self.y) == fishId:
                self.eatFish()
            elif getObjectAt(self.x, self.y) == honeyId:
                self.eatHoney()
        """
        if self.manger == 0:
            if getObjectAt(self.x, self.y) in {treeId,burnedTreeId}:
                setObjectAt(self.x, self.y, cacaArbreId)
                shitTreeList.append((self.x, self.y))
            else:
                setObjectAt(self.x, self.y, cacaId)
                shitList.append((self.x, self.y)) 
            if verbose == True:
                print ("agent of type ",str(self.type),"took a shit at (",self.x,",",self.y,")")
        if verbose == True:
            if success == False and verbose:
                print ("agent of type ",str(self.type)," cannot move.")
            else:
                print ("agent of type ",str(self.type)," moved to (",self.x,",",self.y,")")
        return
    
    
    def move3(self):
        
        if getAgentAt(self.x, self.y) == fishId:
            self.eatFish()
        elif getObjectAt(self.x, self.y) == honeyId:
            self.eatHoney()

        xNew = self.x
        yNew = self.y
        if random() < 0.5:
            self.dirX = [-1, 0, +1][randint(0,2)]
        else:
            self.dirY = [-1, 0, +1][randint(0,2)]
        xNew = ( self.x + self.dirX + getWorldWidth() ) % getWorldWidth()
        yNew = ( self.y + self.dirY + getWorldHeight() ) % getWorldHeight()
        #can move anywhere
        setAgentAt(self.x,self.y,noAgentId)
        self.x = xNew
        self.y = yNew
        setAgentAt(self.x,self.y,self.type)
        self.loseEnergy()
        
        """
        if self.manger <= -1:
            if getAgentAt(self.x, self.y) == fishId:
                self.eatFish()
            elif getObjectAt(self.x, self.y) == honeyId:
                self.eatHoney()
        """
        if self.manger == 0:
            if getObjectAt(self.x, self.y) in {treeId,burnedTreeId}:
                setObjectAt(self.x, self.y, cacaArbreId)
                shitTreeList.append((self.x, self.y))
            else:
                setObjectAt(self.x, self.y, cacaId)
                shitList.append((self.x, self.y))
            if verbose == True:
                print ("agent of type ",str(self.type),"took a shit at (",self.x,",",self.y,")")
        if verbose == True:
            print ("agent of type ",str(self.type),"located at (",self.x,",",self.y,")")
        return

    def reproduce(self):  
        xNew, yNew = BasicAgent.reproduce(self)
        if xNew is not None and yNew is not None and Ours.maxBear > getSameKind(self.type)or getSameKind(self.type) < Ours.minBear and random() < Ours.pReprodBear:
            newBear = Ours(bearId, xNew, yNew)
            agentsInformation['agents'].append(newBear)
            if verbose == True:
                print ("agent of type ",str(self.type),"reproduced at (",self.x,",",self.y,")")
        return
    
    def eatFish(self):
        for p in [-1, 0, 1]:
            for q in [-1, 0, 1]:
                if getAgentAt((self.x + p + getWorldWidth())%getWorldWidth(), (self.y + q + getWorldHeight())%getWorldHeight()) == fishId:
                    prey = getInstanceAt((self.x + p + getWorldWidth())%getWorldWidth(), (self.y + q + getWorldHeight())%getWorldHeight())
                    if prey is not None:
                        prey.killAgent()
                        self.setEnergy(1)
                        if self.manger < 0:
                            self.manger = 10
                        if verbose == True:
                            print ("agent of type ",str(self.type),"ate a fish at (",self.x,",",self.y,")")

    
    def eatHoney(self):
        for p in [-1, 0, 1]:
            for q in [-1, 0, 1]:
                if getObjectAt((self.x + p + getWorldWidth())%getWorldWidth(), (self.y + q + getWorldHeight())%getWorldHeight()) == honeyId:
                        self.energy += math.ceil(CONCENTRATION*pourcentageMiel)
                        if self.manger < 0:
                            self.manger = 10
                        if verbose == True:
                            print ("agent of type ",str(self.type),"ate honey at (",self.x,",",self.y,")")
    
    def getEnergy(self):
        print("Energie : ", self.energy)
        return
    
    def nearestFood(self):
        honeyX, honeyY = honeyPos[0]
        dist1 = getDistance(honeyX, honeyY, self.x, self.y)
        for i in honeyPos:
            posX, posY = i 
            dist1 = getDistance(honeyX, honeyY, self.x, self.y)
            dist2 = getDistance(posX, posY, self.x, self.y)
            if dist2 < dist1:
                honeyX, honeyY = posX, posY 
        

        fishX, fishY = 0, 0
        dist1 = getDistance(fishX, fishY, self.x, self.y)
        for i in agentsInformation['agents']:
            if i.type == fishId:
                dist1 = getDistance(fishX, fishY, self.x, self.y)
                dist2 = getDistance(i.x, i.y, self.x, self.y)
                if dist2 < dist1:
                    fishX, fishY = i.x, i.y 
        
        return min((honeyX, honeyY), (fishX, fishY))
    
    def moveToNearestFood(self):
        X, Y = self.nearestFood()
        tmpX = X 
        tmpY = Y  
        if tmpX > 0:
            if tmpY > 0:
                self.move2(1, 1)
            elif tmpY < 0 :
                self.move2(1, - 1)
            else:
                self.move2(1, 0 )
        elif tmpX == 0:
            if tmpY > 0:
                self.move2(0, 1)
            else:
                self.move2(0,-1)
        else:
            if tmpY > 0:
                self.move2(-1, 1)
            elif tmpY < 0 :
                self.move2(-1, -1)
            else:
                self.move2(-1, 0)       
        
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### AJOUTS ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###

def setCoord(x_offset, y_offset, terrain, hauteur):
    for x in range( len( terrain[0] ) ):
        for y in range( len( terrain ) ):
            setTerrainAt( x+x_offset, y+y_offset, terrain[x][y] )
            setHeightAt( x+x_offset, y+y_offset, hauteur[x][y] )
            setObjectAt( x+x_offset, y+y_offset, -1 ) # add a virtual object: not displayed, but used to forbid agent(s) to come here.

def setCoord2(x_offset, y_offset, terrain, hauteur):# version accumulative
    for x in range( len( terrain[0] ) ):
        for y in range( len( terrain ) ):
            if terrain[x][y]!=0:
                setTerrainAt( x+x_offset, y+y_offset, terrain[x][y] )
                setHeightAt2( x+x_offset, y+y_offset, hauteur[x][y] )
                setObjectAt( x+x_offset, y+y_offset, 0 ) # add a virtual object: not displayed, but used to forbid agent(s) to come here.


### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
            #SHAPE
# add squarre shape
carre = [
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
]
carreHauteur = [
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
]

# L shape
L = [
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
]
LHauteur = [
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
]
# I Shape
I = [
    [ 1, 1, 1, 1, 1 ],
    [ 0, 1, 1, 1, 0 ],
    [ 0, 0, 1, 0, 0 ],
    [ 0, 1, 1, 1, 0 ],
    [ 1, 1, 1, 1, 1 ],
]
IHauteur = [
    [ 1, 1, 1, 1, 1 ],
    [ 0, 1, 1, 1, 0 ],
    [ 0, 0, 1, 0, 0 ],
    [ 0, 1, 1, 1, 0 ],
    [ 1, 1, 1, 1, 1 ],
]
#Zshape
Z = [
    [ 1, 1, 1, 1, 1 ],
    [ 0, 0, 1, 1, 0 ],
    [ 0, 1, 1, 0, 0 ],
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 1, 1, 1 ],
]
ZHauteur = [
    [ 1, 1, 1, 1, 1 ],
    [ 0, 0, 1, 1, 0 ],
    [ 0, 1, 1, 0, 0 ],
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 1, 1, 1 ],
]
#E-shape

E = [
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 0, 0 ],
    [ 1, 1, 1, 1, 0 ],
    [ 1, 1, 1, 0, 0 ],
    [ 1, 1, 1, 1, 1 ],
]
EHauteur = [
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 0, 0 ],
    [ 1, 1, 1, 1, 0 ],
    [ 1, 1, 1, 0, 0 ],
    [ 1, 1, 1, 1, 1 ],
]
# add another pyramid-shape building with a tree on top
building2TerrainMap = [
    [ 0, 1, 1, 1, 0 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 0, 1, 1, 1, 0 ]
]
building2HeightMap = [
    [ 0, 1, 1, 1, 0 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 0, 1, 1, 1, 0 ]
]

patternmap =[(carre,carreHauteur),(L,LHauteur),(I,IHauteur),(Z,ZHauteur),(E,EHauteur),(building2TerrainMap,building2HeightMap)]

rotation =[[[0,0,0,0,1],
            [0,0,0,1,0],
            [0,0,1,0,0],
            [0,1,0,0,0],
            [1,0,0,0,0],],
            [[1,0,0,0,0],
            [0,1,0,0,0],
            [0,0,1,0,0],
            [0,0,0,1,0],
            [0,0,0,0,1],]]

#MULTIPLIE DES MATRIX UNIQUEMENT POUR MATRICE CARRE
def multMatrix(M1,M2):
    result=[[0 for i in range(len(M2))] for j in range(len(M2))]
    for i in range(len(M1)):
        for j in range(len(M2[0])):
            for k in range(len(M2)):
                result[i][j] += M1[i][k] * M2[k][j]
    return result
###########################################################################

def randCollePattern(offsetX,offsetY, listpattern) :
    patternTerrain,patternHauteur=listpattern[randint(0,len(listpattern)-1)] #on prend l'element et on defait le couple

    #opelem gauss colone
    randrotC=rotation[randint(0,1)] 
    patternTerrain,patternHauteur=multMatrix(patternTerrain,randrotC),multMatrix(patternHauteur,randrotC)

    #opelem gauss ligne
    randrotL=rotation[randint(0,1)] 
    patternTerrain,patternHauteur=multMatrix(randrotL,patternTerrain),multMatrix(randrotL,patternHauteur)

    #on colle le pattern sur la map
    setCoord2(offsetX, offsetY,patternTerrain,patternHauteur)
    return

def initWorld():
    global xAgent, yAgent

    #on prend un pattern au hasard et on colle au milieux de la map
    X=(worldHeight//2-1)
    Y=(worldWidth//2-1)
    for i in range(worldHeight//3): #c'est ici qu'on regle de ratio de terre
        #on repete l'operation factoriel taille de la map pour avoir une terre pleine
        #ile en forme de carre
        [randCollePattern(  (X+randint((-i) ,(i)))%(worldHeight-(5+3))+3 ,(Y+randint((-i) ,(i)))%(worldWidth-(5+3))+3 , patternmap) for y in range(2*i)] 
        #ile en forme d'etoile
        #[randCollePattern(  (X+i*[1,-1,0][randint(0,2)]+randint((-3),(3)))%(worldHeight-(5+3))+3 ,(Y+i*[1,-1,0][randint(0,2)]+randint((-3),(3)))%(worldWidth-(5+3))+3 , patternmap) for y in range(i)] 

    x_offset = 4
    y_offset = 13
    for x in range( len( building2TerrainMap[0] ) ):
        for y in range( len( building2TerrainMap ) ):
            setTerrainAt( x+x_offset, y+y_offset, building2TerrainMap[y][x] )
            setHeightAt( x+x_offset, y+y_offset, building2HeightMap[y][x] )
            setObjectAt( x+x_offset, y+y_offset, -1 ) # add a virtual object: not displayed, but used to forbid agent(s) to come here.
    setObjectAt( x_offset+3, y_offset+4, 7 )

    for i in range(Poisson.minFish):
        agentsInformation['agents'].append(Poisson(fishId))
    for i in range(Ours.minBear):
        agentsInformation['agents'].append(Ours(bearId))

    nbTrees =  math.ceil(CONCENTRATION*pourcentageArbre ) 
    #print("ARBRE:",nbTrees)
    for i in range(nbTrees):
        x = randint(0,getWorldWidth()-1)
        y = randint(0,getWorldHeight()-1)
        while getTerrainAt(x,y) != 1 and getObjectAt(x,y, 1) != 1:
            x = randint(0,getWorldWidth()-1)
            y = randint(0,getWorldHeight()-1)
        setObjectAt(x,y,treeId)
        treeList.append((x, y))
    """
    nbBurningTrees = 15
    for i in range(nbBurningTrees):
        x = randint(0,getWorldWidth()-1)
        y = randint(0,getWorldHeight()-1)
        while getTerrainAt(x,y) != 1 and getObjectAt(x,y, 1) != 1:
            x = randint(0,getWorldWidth()-1)
            y = randint(0,getWorldHeight()-1)
        setObjectAt(x, y,burningTreeId)
    """

    nbHoney = math.ceil(CONCENTRATION*pourcentageMiel)
    for i in range(nbHoney):
        x = randint(0,getWorldWidth()-1)
        y = randint(0,getWorldHeight()-1)
        while getTerrainAt(x,y) != 1 and getObjectAt(x,y, 1) != 1:
            x = randint(0,getWorldWidth()-1)
            y = randint(0,getWorldHeight()-1)
        setObjectAt(x,y,honeyId)
        honeyPos.append((x, y))

    
    

##

def stepWorld( it = 0 ):
    global xAgent, yAgent, xViewOffset, yViewOffset

    pygame.draw.rect(screen, (0,0,0), (0, 0, screenWidth, screenHeight), 0) # overkill - can be optimized. (most sprites are already "naturally" overwritten)
    

    for y in range(getViewHeight()):
        for x in range(getViewWidth()):
            # assume: north-is-upper-right

            xTile = ( xViewOffset + x + getWorldWidth() ) % getWorldWidth()
            yTile = ( yViewOffset + y + getWorldHeight() ) % getWorldHeight()

            heightNoise = -8 #en pixel (permet de reajuster le niveau de l'eau)

            if addNoise % 3 == 1: # mode1
                if terrainMap[yTile][xTile]==0:
                    # v1.
                    heightNoise = math.sin((it)/23+yTile) * math.sin((it)/7+xTile) * heightMultiplier/10 + math.cos((it)/17+yTile+xTile) * math.cos((it)/31+yTile) * heightMultiplier
                    heightNoise = math.sin((it)/199) * heightNoise
            elif addNoise % 3 == 2:
                if terrainMap[yTile][xTile]==0:
                    # v2.
                    heightNoise = math.sin((it)/13+yTile*19) * math.cos((it)/17+xTile*41) * heightMultiplier
                    heightNoise = math.sin((it)/199) * heightNoise


            height = getHeightAt( xTile , yTile ) * heightMultiplier + heightNoise

            xScreen = xScreenOffset + x * tileTotalWidth / 2 - y * tileTotalWidth / 2
            yScreen = yScreenOffset + y * tileVisibleHeight / 2 + x * tileVisibleHeight / 2 - height

            

            screen.blit( tileType[ getTerrainAt( xTile , yTile ) ] , (xScreen, yScreen)) # display terrain

            for level in range(objectMapLevels):
                if getObjectAt( xTile , yTile , level)  > 0: # object on terrain?
                    screen.blit( objectType[ getObjectAt( xTile , yTile, level) ] , (xScreen, yScreen - heightMultiplier*(level+1) ))

            if getAgentAt( xTile, yTile ) != 0: # agent on terrain?
                screen.blit( agentType[ getAgentAt( xTile, yTile ) ] , (xScreen, yScreen - heightMultiplier ))

    return

def stepAgents(it = 0):
    # move agent
    if it % (maxFps/10) == 0:
        shuffle(agentsInformation['agents']) # shuffle agents in in-place (i.e. agents is modified)
        
        for a in agentsInformation['agents']:   
            if a.type == fishId and random() < 0.5:
                a.moveToMate()
            else:
                if a.type == bearId:
                    a.manger-=1
                    
                    if a.manger <= 0:
                        a.moveToNearestFood()
                        #continue
                    
                    if a.manger > 0:
                        a.move3()
                        continue
                    
                a.move()
            #if random() < 0.08:
            a.reproduce()
    return
### ### ### ### ### ### ### #### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### FIRE ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### #### ### ### ### ### ### ### ### ###

#firstFire = False 
#xFire, yFire = None, None

def noMoreObject(obj, level = 1):
    boolean = True 
    for i in range(getWorldWidth()):
        for j in range(getWorldHeight()):
            if getObjectAt(i, j, level) == obj:
                boolean = False
    return boolean

"""
def spreadFire(x, y):
    treeNeighbors = []
    for i in [-1, 0, 1]:
        for j in [-1, 0, 1]:
            if i == 0 and j == 0:
                continue
            if getObjectAt(x+i, y+j, 1) in {1, 5}:#arbre caca ou normal
                setObjectAt(x+i, y+j, burningTreeId)
                treeNeighbors.append((x+i, y+j))
    return treeNeighbors

def neighborsFire(x, y, rayon = 1):
    treeNeighbors = []
    for i in range(-rayon, rayon+1):
        for j in range(-rayon, rayon+1):
            if i == 0 and j == 0: #cas où on tombe sur notre case actuelle, on saute !
                continue
            xNeighbor = (x + i + getWorldWidth()) % getWorldWidth()
            yNeighbor = (y + j + getWorldHeight()) % getWorldHeight()
            treeNeighbors.append((xNeighbor, yNeighbor))
    return treeNeighbors 
"""

def startFire():
    """
    x = randint(0,getWorldWidth()-1)
    y = randint(0,getWorldHeight()-1)
    while getTerrainAt(x,y) != grassId and getObjectAt(x,y,1) != treeId:
        x = randint(0,getWorldWidth()-1)
        y = randint(0,getWorldHeight()-1)
    """
    if len(treeList) > 0:
        shuffle(treeList)
        x,y=treeList[0]
        setObjectAt(x,y,noObjectId)
        setObjectAt(x,y,burningTreeId)
        treeList.remove((x, y))
        burningTreeList.append((x, y))
        return x, y 

def startFire2(x, y):
    setObjectAt(x,y,noObjectId)
    setObjectAt(x,y,burningTreeId)
    treeList.remove((x, y))
    burningTreeList.append((x, y))
    return x, y 

def spreadFire(rayon = 2):
    moore = {i for i in range(-rayon,rayon+1)}
    copyTree = copy.deepcopy(treeList)
    copyBTree = copy.deepcopy(burningTreeList)

    newBurningTreeList = []
    for i1, i2 in copyBTree:
        for j1, j2 in copyTree:
            if j1-i1 in moore and j2-i2 in moore :
                x,y=startFire2(j1, j2)
                copyTree.remove((x,y))
                newBurningTreeList.append((x, y))
    #on remplace tous les arbre qui brule par des arbre eteint.
    for x,y in copyBTree:
        setObjectAt(x,y,burnedTreeId)

    burningTreeList.clear()
    return newBurningTreeList
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### COMPTEUR ### ### ### ### ### ### ### ##
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###

def MajScore(font,it):
    a=getSameKind(bearId)
    b=getSameKind(fishId)
    c=len(treeList)
    ScOurs = font.render(f"Nb Ours : {a} / {Ours.maxBear}", True, (255, 255, 255))
    screen.blit(ScOurs, (0, 0))
    ScFish = font.render(f"Nb Poisson : {b} / {Poisson.maxFish}", True, (255, 255, 255))
    screen.blit(ScFish, (0, 20))
    ScArbre= font.render(f"Nb Arbre : {c} / {NBArbre}", True, (255, 255, 255))
    screen.blit(ScArbre,(0,40))
    csvappend(filename,[[it, a,b,c]])

def Fin(font):
    affiche = font.render(f"Game Over", True, (255, 255, 255))
    screen.blit(affiche, (((screenWidth-6*37)/2), 2*37))

def Pause():
    pause=True
    
    while pause==True:
        for event in pygame.event.get():
            #quitte la simu quand on veut
            if event.type == QUIT:
                pygame.quit()
                sys.exit()
            if event.type == KEYUP:
                #idem
                if event.key == K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                #barra space: pour dépause
                if event.key == K_SPACE:
                    pause=False



### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###

timestamp = datetime.datetime.now().timestamp()

displayWelcomeMessage()

initWorld()
NBArbre=len(treeList)
font = pygame.font.SysFont(None, 25)
font2= pygame.font.SysFont(None, 60)
print ("initWorld:",datetime.datetime.now().timestamp()-timestamp,"second(s)")
timeStampStart = timeStamp = datetime.datetime.now().timestamp()

it = itStamp = 0

userExit = False
Affichage=False
while userExit == False:
    if it != 0 and it % 100 == 0 and verboseFps:
        print ("[fps] ", ( it - itStamp ) / ( datetime.datetime.now().timestamp()-timeStamp ) )
        timeStamp = datetime.datetime.now().timestamp()
        itStamp = it

    #screen.blit(pygame.font.render(str(currentFps), True, (255,255,255)), (screenWidth-100, screenHeight-50))

    stepWorld(it)

    if treeList==[] and burningTreeList ==[]:#condition de game over
        Fin(font2)
    else:
        stepAgents(it)

    #if getSameKind(fishId) == 0:
    #setFire()
    if random() < (len(shitList) + len(shitTreeList)) / (100*len(treeList)+1):
        startFire()
    if(it%150==0):
        burningTreeList =spreadFire()

    ####################Key COMMAND######################
    # continuous stroke
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT] and not ( keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] ) and xViewOffset > 0:
        xViewOffset  = (xViewOffset - 1 + getWorldWidth() ) % getWorldWidth()
        if verbose:
            print("View at (",xViewOffset ,",",yViewOffset,")")
    elif keys[pygame.K_RIGHT] and not ( keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] ) and xViewOffset + viewWidth < getWorldWidth():
        xViewOffset = (xViewOffset + 1 ) % getWorldWidth()
        if verbose:
            print("View at (",xViewOffset ,",",yViewOffset,")")
    elif keys[pygame.K_DOWN] and not ( keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] ) and (yViewOffset + viewHeight < getWorldHeight()):
        yViewOffset = (yViewOffset + 1 )
        if verbose:
            print("View at (",xViewOffset,",",yViewOffset,")")
    elif keys[pygame.K_UP] and not ( keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] ) and yViewOffset > 0:
        yViewOffset = (yViewOffset - 1 + getWorldHeight() ) % getWorldHeight()
        if verbose:
            print("View at (",xViewOffset,",",yViewOffset,")")

    # single stroke
    for event in pygame.event.get():
        #condition d'arret
        if event.type == QUIT:
            pygame.quit()
            sys.exit()
        #si on relache le bouton
        if event.type == KEYUP:
            #echap: pour sortir du jeux
            if event.key == K_ESCAPE:
                userExit = True
            #barra space: pour pause
            elif event.key == K_SPACE:
                Pause()
            #Shit+n: pour changer les vagues
            elif event.key == pygame.K_n and pygame.key.get_mods() & pygame.KMOD_SHIFT:
                addNoise +=1
                print ("noise is",addNoise%3==0)
            #shift+a: pour mettre l'affichage
            elif pygame.key.get_mods() & pygame.KMOD_SHIFT and event.key == pygame.K_a:
                Affichage=not Affichage
            #s: prend des screenshots
            elif event.key == pygame.K_s:
                pygame.image.save(screen, "capture"+str(it)+".png")
            #v: pour verbose (afficher les details)
            elif event.key == pygame.K_v:
                verbose = not(verbose)
                print ("verbose is",verbose)
            #f: affiche les fps (toutes les 100 iteration)
            elif event.key == pygame.K_f:
                verboseFps = not(verboseFps)
                print ("verbose FPS is",verboseFps)
            #fleche: les direction de la camera
            elif event.key == pygame.K_LEFT and pygame.key.get_mods() & pygame.KMOD_SHIFT and xViewOffset > 0:
                xViewOffset  = (xViewOffset - 1 + getWorldWidth() ) % getWorldWidth()
                if verbose:
                    print("View at (",xViewOffset ,",",yViewOffset,")")
            elif event.key == pygame.K_RIGHT and pygame.key.get_mods() & pygame.KMOD_SHIFT and xViewOffset + viewWidth < getWorldWidth() :
                xViewOffsevt = (xViewOffset + 1 ) % getWorldWidth()
                if verbose:
                    print("View at (",xViewOffset ,",",yViewOffset,")")
            elif event.key == pygame.K_DOWN and pygame.key.get_mods() & pygame.KMOD_SHIFT and yViewOffset + viewHeight < getWorldHeight():
                yViewOffset = (yViewOffset + 1 + getWorldHeight()) % getWorldHeight() 
                if verbose:
                    print("View at (",xViewOffset,",",yViewOffset,")")
            elif event.key == pygame.K_UP and pygame.key.get_mods() & pygame.KMOD_SHIFT and yViewOffset > 0 :
                yViewOffset = (yViewOffset - 1 + getWorldHeight() ) % getWorldHeight()
                if verbose:
                    print("View at (",xViewOffset,",",yViewOffset,")")
            #SHIFT+o: aggrandi le nombre de case mais pas de zoom et/ou dezoom
            elif event.key == pygame.K_o and not( pygame.key.get_mods() & pygame.KMOD_SHIFT ) :
                if viewWidth > 1:
                    viewWidth = viewWidth - 1
                    viewHeight = viewHeight - 1
                if verbose:
                    print ("View surface is (",viewWidth,",",viewHeight,")")
            #o: retreci le nombre de case du monde!
            elif event.key == pygame.K_o and pygame.key.get_mods() & pygame.KMOD_SHIFT:
                if viewWidth < worldWidth :
                    viewWidth = viewWidth + 1
                    viewHeight = viewHeight + 1
                if verbose:
                    print ("View surface is (",viewWidth,",",viewHeight,")")
    ##################FIN KEY COMMAND#########################################
    if Affichage :
        MajScore(font, it)
    pygame.display.flip()
    
    fpsClock.tick(maxFps) # recommended: 30 fps

    it += 1
    

fps = it / ( datetime.datetime.now().timestamp()-timeStampStart )
print ("[Quit] (", fps,"frames per second )")

pygame.quit()
sys.exit()# 
# Authors : Lili ZHENG and Emilie LIN
# 
# Based on: World of Isotiles from nicolas.bredeche(at)sorbonne-universite.fr
#
# Started: 2018-11-17
# purpose: basic code developped for teaching artificial life and ecological simulation at Sorbonne Univ. (SU)
# couse: L2, 2i013 Projet, "Vie Artificielle"
# licence: CC-BY-SA
#
# Credits for third party resources used in this project:
# - Assets: https://www.kenney.nl/ (great assets by Kenney Vleugels with *public domain license*)
#           https://craftpix.net/file-licenses/ 
#           <a href="https://fr.freepik.com/vecteurs-libre/ruche-abeille-style-dessin-anime-conception-illustration-brindille_36611128.htm#query=miel&position=13&from_view=search&track=sph">Image de logturnal</a> sur Freepik
# - https://www.uihere.com/free-cliparts/space-invaders-extreme-2-video-game-arcade-game-8-bit-space-invaders-3996521
#
# Random bookmarks:
# - scaling images: https://stackoverflow.com/questions/43196126/how-do-you-scale-a-design-resolution-to-other-resolutions-with-pygame
# - thoughts on grid worlds: http://www-cs-students.stanford.edu/~amitp/game-programming/grids/
# - key pressed? https://stackoverflow.com/questions/16044229/how-to-get-keyboard-input-in-pygame
# - basic example to display tiles: https://stackoverflow.com/questions/20629885/how-to-render-an-isometric-tile-based-world-in-python
# - pygame key codes: https://www.pygame.org/docs/ref/key.html
# - pygame capture key combination: https://stackoverflow.com/questions/24923078/python-keydown-combinations-ctrl-key-or-shift-key
# - methods to initialize a 2D array: https://stackoverflow.com/questions/2397141/how-to-initialize-a-two-dimensional-array-in-python
# - bug with SysFont - cf. https://www.reddit.com/r/pygame/comments/1fhq6d/pygamefontsysfont_causes_my_script_to_freeze_why/
#       myfont = pygame.font.SysFont(pygame.font.get_default_font(), 16)
#       myText = myfont.render("Hello, World", True, (0, 128, 0))
#       screen.blit(myText, (screenWidth/2 - text.get_width() / 2, screenHeight/2 - text.get_height() / 2))
#       ... will fail.

import sys
import datetime
from random import *
import math
import time
import copy
from Launcher import debut
import pygame
from pygame.locals import *
import csv
from cvsWriter import csvappend,csvwrite

filename = sys.argv[1] #le fichier entre en param 
#Creation entete du fichier et vide le fichier
csvwrite(filename, [["#it",'Ours', 'Poisson', 'Arbre']])

versionTag = "2023-03-19_3h03"

### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###

# display screen dimensions
screenWidth = 930 #930
screenHeight = 640 #640
size=1 #valeur compris entre 1,2
# world dimensions (ie. nb of cells in total)
worldWidth = 32*size
worldHeight = 32*size

# concentration de map pour un multiple de 32
# après avoir fait un echantillonage, on obtient une equation du type ax = y 
# avec x la taille de la map, a le coef directeur et y la concentration terre/map
CONCENTRATION = 1559/(32**2 * 2)*worldWidth*worldHeight
pourcentageArbre = 0.2
pourcentageMiel = pourcentageArbre * 0.015

# set surface of displayed tiles (ie. nb of cells that are rendered) -- must be superior to worldWidth and worldHeight
viewWidth = 32 #32
viewHeight = 32 #32

scaleMultiplier = 0.25 # re-scaling of loaded images

objectMapLevels = 8 # number of levels for the objectMap. This determines how many objects you can pile upon one another.

# set scope of displayed tiles
xViewOffset = 0
yViewOffset = 0

addNoise = 1

maxFps = 30 # set up maximum number of frames-per-second

verbose = False # display message in console on/off
verboseFps = False # display FPS every once in a while



### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###


pygame.init()

debut()

pygame.key.set_repeat(5,5)

fpsClock = pygame.time.Clock()

screen = pygame.display.set_mode((screenWidth, screenHeight), DOUBLEBUF)


pygame.display.set_caption('Echo-System')

###

# spritesheet-specific -- as stored on the disk ==> !!! here, assume 128x111 with 64 pixels upper-surface !!!
# Values will be updated *after* image loading and *before* display starts
tileTotalWidth = 111  # width of tile image
tileTotalHeight = 128 # height of tile image
tileVisibleHeight = 64 # height "visible" part of the image, i.e. top part without subterranean part

###
"""
Et on les lie à des variables identifiants 
On chargera les images objectType[arbreId] 
Tel que objectType : la selection d'image
Et arbreId : le choix de l'image
"""

def loadImage(filename):
    image = pygame.image.load(filename).convert_alpha()
    image = pygame.transform.scale(image, (int(tileTotalWidth*scaleMultiplier), int(tileTotalHeight*scaleMultiplier)))
    return image

tileType = [
    loadImage('assets/basic111x128/platformerTile_05.png'), #water
    loadImage('assets/basic111x128/voxelTile_55.png'), # grass
    loadImage('assets/basic111x128/platformerTile_33.png'), # brick
    loadImage('assets/basic111x128/abstractTile_12.png'), # blue grass (?)
    loadImage('assets/basic111x128/abstractTile_09.png'), # grey brock
    loadImage('assets/basic111x128/platformerTile_04.png') #sand
]

objectType = [
    None, # default -- never drawn 0
    loadImage('assets/basic111x128/tree_small_NW_ret.png'), # normal tree 1
    loadImage('assets/basic111x128/blockHuge_N_ret.png'), # construction block 2
    loadImage('assets/other/fire.png'), # burning tree / fire 3
    loadImage('assets/other/honey.png'), #honey 4
    loadImage('assets/basic111x128/cacarbre1.png'),#cacarbre 5
    loadImage('assets/basic111x128/tronc.png'), #tronc 6
    loadImage('assets/basic111x128/tree_V.png'), #ARBRE DE LA VIE WSH 7
    loadImage('assets/basic111x128/caca.png') #cacaemote 8
]

agentType = [
    None, # default -- never drawn
    loadImage('assets/basic111x128/invader_ret.png'), # invader
    loadImage('assets/craftpix/Icons_04.png'), #fish
    loadImage('assets/other/ours.png'), #ours
    loadImage('assets/other/ourson.png') #ourson haribo
]

noObjectId = noAgentId = 0
waterId = 0
grassId = 1
treeId = 1
burningTreeId = 3
burnedTreeId = 6
honeyId = 4
invaderId = 1
fishId = 2
bearId = 3
blockId = 2
cacaId = 8
cacaArbreId = 5


###

# re-scale reference image size -- must be done *after* loading sprites
tileTotalWidth = tileTotalWidth * scaleMultiplier  # width of tile image, as stored in memory
tileTotalHeight = tileTotalHeight * scaleMultiplier # height of tile image, as stored in memory
tileVisibleHeight = tileVisibleHeight * scaleMultiplier # height "visible" part of the image, as stored in memory

heightMultiplier = tileTotalHeight/2 # should be less than (or equal to) tileTotalHeight

###

terrainMap = [x[:] for x in [[0] * worldWidth] * worldHeight]
heightMap  = [x[:] for x in [[0] * worldWidth] * worldHeight]
objectMap = [ [ [ 0 for i in range(worldWidth) ] for j in range(worldHeight) ] for k in range(objectMapLevels) ]
agentMap   = [x[:] for x in [[0] * worldWidth] * worldHeight]

###

# set initial position for display on screen
xScreenOffset = screenWidth/2 - tileTotalWidth/2
yScreenOffset = 3*tileTotalHeight # border. Could be 0.

###

# collection of agents 
agentsInformation = {
    'agents' : [],
    'fish_pheromones' : [x[:] for x in [[0] * worldWidth] * worldHeight],
    'salinite' : 0
}


honeyPos = []
treeList = []
burningTreeList = []
shitList = []
shitTreeList = []

### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###


def displayWelcomeMessage():

    print ("")
    print ("=-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-=")
    print ("=-=         Echo-System                         =-=")
    print ("=-=         LU2IN013                            =-=") 
    print ("=-=                                             =-=") 
    print ("=-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-=")
    print (">> v.",versionTag)
    print ("")

    print ("Screen resolution : (",screenWidth,",",screenHeight,")")
    print ("World surface     : (",worldWidth,",",worldHeight,")")
    print ("View surface      : (",viewWidth,",",viewHeight,")")
    print ("Verbose all       :",verbose)
    print ("Verbose fps       :",verboseFps)
    print ("Maximum fps       :",maxFps)
    print ("")

    print ("# Hotkeys:")
    print ("\tcursor keys : move around (use shift for tile-by-tile move)")
    print ("\tv           : verbose mode")
    print ("\tf           : display frames-per-second")
    print ("\to           : decrease view surface")
    print ("\tO           : increase view surface")
    print ("\tESC         : quit")
    print ("\tN           : change wave mode")
    print ("")

    return

def getWorldWidth():
    return worldWidth

def getWorldHeight():
    return worldHeight

def getViewWidth():
    return viewWidth

def getViewHeight():
    return viewHeight

def getTerrainAt(x,y):
    return terrainMap[y][x]

def setTerrainAt(x,y,type):
    terrainMap[y][x] = type

def getHeightAt(x,y):
    return heightMap[y][x]

def setHeightAt(x,y,height):
    heightMap[y][x] = height

def setHeightAt2(x,y,height): #version accumulative
    if heightMap[y][x]<height:
        heightMap[y][x] = height

def getObjectAt(x,y,level=0):
    if level < objectMapLevels:
        return objectMap[level][y][x]
    else:
        print ("[ERROR] getObjectMap(.) -- Cannot return object. Level does not exist.")
        return 0

def setObjectAt(x,y,type,level=0): # negative values are possible: invisible but tangible objects (ie. no display, collision)
    if level < objectMapLevels:
        objectMap[level][y][x] = type
    else:
        print ("[ERROR] setObjectMap(.) -- Cannot set object. Level does not exist.")
        return 0

def getAgentAt(x,y):
    return agentMap[y][x]

def setAgentAt(x,y,type):
    agentMap[y][x] = type

def getFishPheromones(x, y):
    return agentsInformation['fish_pheromones'][x][y]

def setFishPheromonesAt(x, y, ph):
    agentsInformation['fish_pheromones'][x][y] += ph 

def getMooreNeighborhood(x, y):
    neighborhood = {}
    for i in [-1, 0, 1]:
        for j in [-1, 0, 1]:
            if i != 0 and j != 0:
                neighborhood.update({getFishPheromones(i, j) : (x + i, y + j)})
    return neighborhood

def getInstanceAt(x, y):
    for i in agentsInformation['agents']:
        if i.x == x and i.y == y:
            return i
    
    return None



def getDistance(x1, y1, x2, y2):
    return math.sqrt((y2-y1)**2 + (x2-x1)**2)

def getSameKind(kind):
    population = 0
    for i in agentsInformation['agents']:
        if i.type == kind:
            population += 1
    return population

### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### Agents
###
###

class BasicAgent:
    ident = 0
    def __init__(self,imageId, x = None, y = None, energy = 10):
        self.type = imageId
        BasicAgent.ident = BasicAgent.ident + 1
        self.id = BasicAgent.ident
        self.dirX = [-1, 0, +1][randint(0,2)]
        self.dirY = [-1, 0, +1][randint(0,2)] 
        self.reset()
        if x is not None and y is not None:
            self.move2(x, y)
        self.energy = energy
        return

    def reset(self):
        self.x = randint(0,getWorldWidth()-1)
        self.y = randint(0,getWorldWidth()-1)
        while getTerrainAt(self.x,self.y) != 0 or getObjectAt(self.x,self.y) != 0 or getAgentAt(self.x,self.y) != 0:
            self.x = randint(0,getWorldWidth()-1)
            self.y = randint(0,getWorldHeight()-1)
        setAgentAt(self.x,self.y,self.type)
        return

    def move(self):
        pass 

    def move2(self,xNew,yNew):
        success = False
        if getObjectAt( (self.x+xNew+worldWidth)%worldWidth , (self.y+yNew+worldHeight)%worldHeight ) == 0 and getAgentAt(self.x,self.y) != 0: 
            setAgentAt( self.x, self.y, noAgentId)
            self.x = ( self.x + xNew + worldWidth ) % worldWidth
            self.y = ( self.y + yNew + worldHeight ) % worldHeight
            setAgentAt( self.x, self.y, self.type)
            success = True
        if verbose == True:
            if success == False and verbose:
                print ("agent of type ",str(self.type)," cannot move.")
            else:
                print ("agent of type ",str(self.type)," moved to (",self.x,",",self.y,")")
        return

    def getPosition(self):
        return (self.x,self.y)
    
    def getDirection(self):
        return (self.dirX, self.dirY)

    def getType(self):
        return self.type

    def reproduce(self):  
        for i in agentsInformation['agents']:
            for p in [-1, 0, 1]:
                for q in [-1, 0, 1]:
                    if i != self and i.type == self.type:
                        if (self.x + p, self.y + q) == (i.x, i.y):
                            #if self.energy > 0:
                            return (self.x + p, self.y + q)
        return (None, None)
    
    def killAgent(self):
        setAgentAt(self.x,self.y,noAgentId)
        agentsInformation['agents'].remove(self)
        del self
        return 

    def loseEnergy(self):
        self.energy -= CONCENTRATION*getSameKind(self.type)
    
    def setEnergy(self, x):
        self.energy = self.energy + x

 ######################   
    def setCheatCodeEnergy(self, min, energyBoost):
        if getSameKind(self.type) == min:
            for i in agentsInformation['agents']:
                if i.type == self.type:
                    i.energy += energyBoost 
            #agentsInformation['fish_pheromones'] = [x[:] for x in [[0] * worldWidth] * worldHeight]
        return 
 #######################

class Poisson(BasicAgent):
    fishEnergy = 30
    maxFish = round(CONCENTRATION*pourcentageArbre)//(3*size)
    minFish = round(CONCENTRATION*0.008)
    pReprodFish = 0.0005
    def __init__(self, imageId = 2, x = None, y = None):
        BasicAgent.__init__(self, imageId, x, y, Poisson.fishEnergy)

    def move(self):
        xNew = self.x
        yNew = self.y
        attempt = 5
        if random() < 0.5:
            xNew = ( self.x + [-1,+1][randint(0,1)] + getWorldWidth() ) % getWorldWidth()
            while getTerrainAt(xNew,self.y) == 1:
                xNew = ( self.x + [-1,+1][randint(0,1)] + getWorldWidth() ) % getWorldWidth()
                attempt = attempt - 1
                if attempt > 0:
                    return 
            
        else:
            yNew = ( self.y + [-1,+1][randint(0,1)] + getWorldHeight() ) % getWorldHeight()
            while (getTerrainAt(self.x,yNew) == 1):
                yNew = ( self.y + [-1,+1][randint(0,1)] + getWorldHeight() ) % getWorldHeight()
                attempt = attempt - 1
                if attempt > 0:
                    return
        
        if getObjectAt(xNew,yNew) in {waterId, cacaId} and getAgentAt(xNew,yNew) != fishId and getAgentAt(xNew, yNew) == noAgentId: #don't collide with object and an instance of same kind
            setAgentAt(self.x,self.y,noAgentId)
            self.x = xNew
            self.y = yNew
            setAgentAt(self.x,self.y,self.type)
            setFishPheromonesAt(self.x, self.y, 1)
            #self.eatCaca()
            #self.loseEnergy()
        if verbose == True:
            print ("agent of type ",str(self.type),"located at (",self.x,",",self.y,")")
        return

    def moveToMate(self):
        buffer = getMooreNeighborhood(self.x, self.y)
        max_pheromones = max(buffer.keys())
        xNew, yNew = buffer[max_pheromones]
        xNew = (xNew + getWorldWidth()) % getWorldWidth()
        yNew = (yNew + getWorldHeight()) % getWorldHeight()

        if getObjectAt(xNew,yNew) in {waterId, cacaId} and getTerrainAt(xNew,yNew) != 1 and getAgentAt(xNew, yNew) == noAgentId: # dont move if collide with object or is on land
            setAgentAt(self.x,self.y,noAgentId)
            self.x = xNew
            self.y = yNew
            setAgentAt(self.x,self.y,self.type)
            setFishPheromonesAt(self.x, self.y, 1)
            self.setCheatCodeEnergy(Poisson.minFish,Poisson.fishEnergy)
        if verbose == True:
            print ("agent of type ",str(self.type),"located at (",self.x,",",self.y,")")
        return


    """
    def moveToMate(self):
        buffer = getMooreNeighborhood(self.x, self.y)
        max_pheromones = max(buffer.keys())
        xNew, yNew = buffer[max_pheromones]
        disparait=True

        if (xNew>getWorldWidth() or xNew<0 or yNew>getWorldHeight() or yNew<0) and random() < (0.5):#ajouter a la proba le nombre de phero dans la map diviser 1000
            disparait=False

        xNew = (xNew + getWorldWidth()) % getWorldWidth()
        yNew = (yNew + getWorldHeight()) % getWorldHeight()
        if not disparait :
            if getObjectAt(xNew,yNew) == 0 and getTerrainAt(xNew,yNew) != 1 and getAgentAt(xNew,yNew) != fishId: # bouge si pas d'objet, ni de terre, ni d'autres agents
                setAgentAt(self.x,self.y,noAgentId)
                self.x = xNew
                self.y = yNew
                setAgentAt(self.x,self.y,self.type)
                setFishPheromonesAt(self.x, self.y, 1)
                self.loseEnergy()
            if verbose == True:
                print ("agent of type ",str(self.type),"located at (",self.x,",",self.y,")")
        else :
            pass
            #self.killAgent()
        return
    """

    def reproduce(self):  
        xNew, yNew = BasicAgent.reproduce(self)
        if (xNew is not None and yNew is not None and Poisson.maxFish > getSameKind(self.type)) or getSameKind(self.type) < Poisson.minFish and random() < Poisson.pReprodFish:
            newFish = Poisson(fishId)
            agentsInformation['agents'].append(newFish)
            self.energy = self.energy - 2
            if verbose == True:
                print ("agent of type ",str(self.type),"reproduced at (",self.x,",",self.y,")")
        return
    
    def eatCaca(self):
        if (self.x, self.y) in shitList:
            shitList.remove((self.x, self.y))
            setObjectAt(self.x, self.y, noObjectId)
            if verbose == True:
                print ("agent of type ",str(self.type),"ate at (",self.x,",",self.y,")")


class Ours(BasicAgent):
    maxBear = round(0.015*CONCENTRATION) 
    minBear = 5
    bearEnergy = 15
    pReprodBear = 0.5
    def __init__(self, imageId = 3, x = None, y = None):
        self.manger = -1
        super().__init__(imageId, x, y, Ours.bearEnergy)
        super().move2(getWorldWidth() // 2, getWorldHeight() // 2)
    
    def move(self):
        if getAgentAt(self.x, self.y) == fishId:
            self.eatFish()
        elif getObjectAt(self.x, self.y) == honeyId:
            self.eatHoney()

        xNew = self.x
        yNew = self.y
        if random() < 0.5:
            xNew = ( self.x + [-1,+1][randint(0,1)] + getWorldWidth() ) % getWorldWidth()
        else:
            yNew = ( self.y + [-1,+1][randint(0,1)] + getWorldHeight() ) % getWorldHeight()
        #can move anywhere
        setAgentAt(self.x,self.y,noAgentId)
        self.x = xNew
        self.y = yNew
        setAgentAt(self.x,self.y,self.type)
        self.loseEnergy()
        
        """
        if self.manger <= -1:
            if getAgentAt(self.x, self.y) == fishId:
                self.eatFish()
            elif getObjectAt(self.x, self.y) == honeyId:
                self.eatHoney()
        """
        if self.manger == 0:
            if getObjectAt(self.x, self.y) in {treeId,burnedTreeId}:
                setObjectAt(self.x, self.y, cacaArbreId)
                shitTreeList.append((self.x, self.y))
            else:
                setObjectAt(self.x, self.y, cacaId)
                shitList.append((self.x, self.y))
            if verbose == True:
                print ("agent of type ",str(self.type),"took a shit at (",self.x,",",self.y,")")
        if verbose == True:
            print ("agent of type ",str(self.type),"located at (",self.x,",",self.y,")")
        return
        
    
    def move2(self, xNew, yNew):
        if getAgentAt(self.x, self.y) == fishId:
            self.eatFish()
        elif getObjectAt(self.x, self.y) == honeyId:
            self.eatHoney()
        success = False
  
        setAgentAt( self.x, self.y, noAgentId)
        self.x = ( self.x + xNew + worldWidth ) % worldWidth
        self.y = ( self.y + yNew + worldHeight ) % worldHeight
        setAgentAt( self.x, self.y, self.type)
        success = True

        """
        if self.manger <= -1:
            if getAgentAt(self.x, self.y) == fishId:
                self.eatFish()
            elif getObjectAt(self.x, self.y) == honeyId:
                self.eatHoney()
        """
        if self.manger == 0:
            if getObjectAt(self.x, self.y) in {treeId,burnedTreeId}:
                setObjectAt(self.x, self.y, cacaArbreId)
                shitTreeList.append((self.x, self.y))
            else:
                setObjectAt(self.x, self.y, cacaId)
                shitList.append((self.x, self.y)) 
            if verbose == True:
                print ("agent of type ",str(self.type),"took a shit at (",self.x,",",self.y,")")
        if verbose == True:
            if success == False and verbose:
                print ("agent of type ",str(self.type)," cannot move.")
            else:
                print ("agent of type ",str(self.type)," moved to (",self.x,",",self.y,")")
        return
    
    
    def move3(self):
        
        if getAgentAt(self.x, self.y) == fishId:
            self.eatFish()
        elif getObjectAt(self.x, self.y) == honeyId:
            self.eatHoney()

        xNew = self.x
        yNew = self.y
        if random() < 0.5:
            self.dirX = [-1, 0, +1][randint(0,2)]
        else:
            self.dirY = [-1, 0, +1][randint(0,2)]
        xNew = ( self.x + self.dirX + getWorldWidth() ) % getWorldWidth()
        yNew = ( self.y + self.dirY + getWorldHeight() ) % getWorldHeight()
        #can move anywhere
        setAgentAt(self.x,self.y,noAgentId)
        self.x = xNew
        self.y = yNew
        setAgentAt(self.x,self.y,self.type)
        self.loseEnergy()
        
        """
        if self.manger <= -1:
            if getAgentAt(self.x, self.y) == fishId:
                self.eatFish()
            elif getObjectAt(self.x, self.y) == honeyId:
                self.eatHoney()
        """
        if self.manger == 0:
            if getObjectAt(self.x, self.y) in {treeId,burnedTreeId}:
                setObjectAt(self.x, self.y, cacaArbreId)
                shitTreeList.append((self.x, self.y))
            else:
                setObjectAt(self.x, self.y, cacaId)
                shitList.append((self.x, self.y))
            if verbose == True:
                print ("agent of type ",str(self.type),"took a shit at (",self.x,",",self.y,")")
        if verbose == True:
            print ("agent of type ",str(self.type),"located at (",self.x,",",self.y,")")
        return

    def reproduce(self):  
        xNew, yNew = BasicAgent.reproduce(self)
        if xNew is not None and yNew is not None and Ours.maxBear > getSameKind(self.type)or getSameKind(self.type) < Ours.minBear and random() < Ours.pReprodBear:
            newBear = Ours(bearId, xNew, yNew)
            agentsInformation['agents'].append(newBear)
            if verbose == True:
                print ("agent of type ",str(self.type),"reproduced at (",self.x,",",self.y,")")
        return
    
    def eatFish(self):
        for p in [-1, 0, 1]:
            for q in [-1, 0, 1]:
                if getAgentAt((self.x + p + getWorldWidth())%getWorldWidth(), (self.y + q + getWorldHeight())%getWorldHeight()) == fishId:
                    prey = getInstanceAt((self.x + p + getWorldWidth())%getWorldWidth(), (self.y + q + getWorldHeight())%getWorldHeight())
                    if prey is not None:
                        prey.killAgent()
                        self.setEnergy(1)
                        if self.manger < 0:
                            self.manger = 10
                        if verbose == True:
                            print ("agent of type ",str(self.type),"ate a fish at (",self.x,",",self.y,")")

    
    def eatHoney(self):
        for p in [-1, 0, 1]:
            for q in [-1, 0, 1]:
                if getObjectAt((self.x + p + getWorldWidth())%getWorldWidth(), (self.y + q + getWorldHeight())%getWorldHeight()) == honeyId:
                        self.energy += math.ceil(CONCENTRATION*pourcentageMiel)
                        if self.manger < 0:
                            self.manger = 10
                        if verbose == True:
                            print ("agent of type ",str(self.type),"ate honey at (",self.x,",",self.y,")")
    
    def getEnergy(self):
        print("Energie : ", self.energy)
        return
    
    def nearestFood(self):
        honeyX, honeyY = honeyPos[0]
        dist1 = getDistance(honeyX, honeyY, self.x, self.y)
        for i in honeyPos:
            posX, posY = i 
            dist1 = getDistance(honeyX, honeyY, self.x, self.y)
            dist2 = getDistance(posX, posY, self.x, self.y)
            if dist2 < dist1:
                honeyX, honeyY = posX, posY 
        

        fishX, fishY = 0, 0
        dist1 = getDistance(fishX, fishY, self.x, self.y)
        for i in agentsInformation['agents']:
            if i.type == fishId:
                dist1 = getDistance(fishX, fishY, self.x, self.y)
                dist2 = getDistance(i.x, i.y, self.x, self.y)
                if dist2 < dist1:
                    fishX, fishY = i.x, i.y 
        
        return min((honeyX, honeyY), (fishX, fishY))
    
    def moveToNearestFood(self):
        X, Y = self.nearestFood()
        tmpX = X 
        tmpY = Y  
        if tmpX > 0:
            if tmpY > 0:
                self.move2(1, 1)
            elif tmpY < 0 :
                self.move2(1, - 1)
            else:
                self.move2(1, 0 )
        elif tmpX == 0:
            if tmpY > 0:
                self.move2(0, 1)
            else:
                self.move2(0,-1)
        else:
            if tmpY > 0:
                self.move2(-1, 1)
            elif tmpY < 0 :
                self.move2(-1, -1)
            else:
                self.move2(-1, 0)       
        
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### AJOUTS ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###

def setCoord(x_offset, y_offset, terrain, hauteur):
    for x in range( len( terrain[0] ) ):
        for y in range( len( terrain ) ):
            setTerrainAt( x+x_offset, y+y_offset, terrain[x][y] )
            setHeightAt( x+x_offset, y+y_offset, hauteur[x][y] )
            setObjectAt( x+x_offset, y+y_offset, -1 ) # add a virtual object: not displayed, but used to forbid agent(s) to come here.

def setCoord2(x_offset, y_offset, terrain, hauteur):# version accumulative
    for x in range( len( terrain[0] ) ):
        for y in range( len( terrain ) ):
            if terrain[x][y]!=0:
                setTerrainAt( x+x_offset, y+y_offset, terrain[x][y] )
                setHeightAt2( x+x_offset, y+y_offset, hauteur[x][y] )
                setObjectAt( x+x_offset, y+y_offset, 0 ) # add a virtual object: not displayed, but used to forbid agent(s) to come here.


### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
            #SHAPE
# add squarre shape
carre = [
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
]
carreHauteur = [
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
]

# L shape
L = [
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
]
LHauteur = [
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
]
# I Shape
I = [
    [ 1, 1, 1, 1, 1 ],
    [ 0, 1, 1, 1, 0 ],
    [ 0, 0, 1, 0, 0 ],
    [ 0, 1, 1, 1, 0 ],
    [ 1, 1, 1, 1, 1 ],
]
IHauteur = [
    [ 1, 1, 1, 1, 1 ],
    [ 0, 1, 1, 1, 0 ],
    [ 0, 0, 1, 0, 0 ],
    [ 0, 1, 1, 1, 0 ],
    [ 1, 1, 1, 1, 1 ],
]
#Zshape
Z = [
    [ 1, 1, 1, 1, 1 ],
    [ 0, 0, 1, 1, 0 ],
    [ 0, 1, 1, 0, 0 ],
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 1, 1, 1 ],
]
ZHauteur = [
    [ 1, 1, 1, 1, 1 ],
    [ 0, 0, 1, 1, 0 ],
    [ 0, 1, 1, 0, 0 ],
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 1, 1, 1 ],
]
#E-shape

E = [
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 0, 0 ],
    [ 1, 1, 1, 1, 0 ],
    [ 1, 1, 1, 0, 0 ],
    [ 1, 1, 1, 1, 1 ],
]
EHauteur = [
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 0, 0 ],
    [ 1, 1, 1, 1, 0 ],
    [ 1, 1, 1, 0, 0 ],
    [ 1, 1, 1, 1, 1 ],
]
# add another pyramid-shape building with a tree on top
building2TerrainMap = [
    [ 0, 1, 1, 1, 0 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 0, 1, 1, 1, 0 ]
]
building2HeightMap = [
    [ 0, 1, 1, 1, 0 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 0, 1, 1, 1, 0 ]
]

patternmap =[(carre,carreHauteur),(L,LHauteur),(I,IHauteur),(Z,ZHauteur),(E,EHauteur),(building2TerrainMap,building2HeightMap)]

rotation =[[[0,0,0,0,1],
            [0,0,0,1,0],
            [0,0,1,0,0],
            [0,1,0,0,0],
            [1,0,0,0,0],],
            [[1,0,0,0,0],
            [0,1,0,0,0],
            [0,0,1,0,0],
            [0,0,0,1,0],
            [0,0,0,0,1],]]

#MULTIPLIE DES MATRIX UNIQUEMENT POUR MATRICE CARRE
def multMatrix(M1,M2):
    result=[[0 for i in range(len(M2))] for j in range(len(M2))]
    for i in range(len(M1)):
        for j in range(len(M2[0])):
            for k in range(len(M2)):
                result[i][j] += M1[i][k] * M2[k][j]
    return result
###########################################################################

def randCollePattern(offsetX,offsetY, listpattern) :
    patternTerrain,patternHauteur=listpattern[randint(0,len(listpattern)-1)] #on prend l'element et on defait le couple

    #opelem gauss colone
    randrotC=rotation[randint(0,1)] 
    patternTerrain,patternHauteur=multMatrix(patternTerrain,randrotC),multMatrix(patternHauteur,randrotC)

    #opelem gauss ligne
    randrotL=rotation[randint(0,1)] 
    patternTerrain,patternHauteur=multMatrix(randrotL,patternTerrain),multMatrix(randrotL,patternHauteur)

    #on colle le pattern sur la map
    setCoord2(offsetX, offsetY,patternTerrain,patternHauteur)
    return

def initWorld():
    global xAgent, yAgent

    #on prend un pattern au hasard et on colle au milieux de la map
    X=(worldHeight//2-1)
    Y=(worldWidth//2-1)
    for i in range(worldHeight//3): #c'est ici qu'on regle de ratio de terre
        #on repete l'operation factoriel taille de la map pour avoir une terre pleine
        #ile en forme de carre
        [randCollePattern(  (X+randint((-i) ,(i)))%(worldHeight-(5+3))+3 ,(Y+randint((-i) ,(i)))%(worldWidth-(5+3))+3 , patternmap) for y in range(2*i)] 
        #ile en forme d'etoile
        #[randCollePattern(  (X+i*[1,-1,0][randint(0,2)]+randint((-3),(3)))%(worldHeight-(5+3))+3 ,(Y+i*[1,-1,0][randint(0,2)]+randint((-3),(3)))%(worldWidth-(5+3))+3 , patternmap) for y in range(i)] 

    x_offset = 4
    y_offset = 13
    for x in range( len( building2TerrainMap[0] ) ):
        for y in range( len( building2TerrainMap ) ):
            setTerrainAt( x+x_offset, y+y_offset, building2TerrainMap[y][x] )
            setHeightAt( x+x_offset, y+y_offset, building2HeightMap[y][x] )
            setObjectAt( x+x_offset, y+y_offset, -1 ) # add a virtual object: not displayed, but used to forbid agent(s) to come here.
    setObjectAt( x_offset+3, y_offset+4, 7 )

    for i in range(Poisson.minFish):
        agentsInformation['agents'].append(Poisson(fishId))
    for i in range(Ours.minBear):
        agentsInformation['agents'].append(Ours(bearId))

    nbTrees =  math.ceil(CONCENTRATION*pourcentageArbre ) 
    #print("ARBRE:",nbTrees)
    for i in range(nbTrees):
        x = randint(0,getWorldWidth()-1)
        y = randint(0,getWorldHeight()-1)
        while getTerrainAt(x,y) != 1 and getObjectAt(x,y, 1) != 1:
            x = randint(0,getWorldWidth()-1)
            y = randint(0,getWorldHeight()-1)
        setObjectAt(x,y,treeId)
        treeList.append((x, y))
    """
    nbBurningTrees = 15
    for i in range(nbBurningTrees):
        x = randint(0,getWorldWidth()-1)
        y = randint(0,getWorldHeight()-1)
        while getTerrainAt(x,y) != 1 and getObjectAt(x,y, 1) != 1:
            x = randint(0,getWorldWidth()-1)
            y = randint(0,getWorldHeight()-1)
        setObjectAt(x, y,burningTreeId)
    """

    nbHoney = math.ceil(CONCENTRATION*pourcentageMiel)
    for i in range(nbHoney):
        x = randint(0,getWorldWidth()-1)
        y = randint(0,getWorldHeight()-1)
        while getTerrainAt(x,y) != 1 and getObjectAt(x,y, 1) != 1:
            x = randint(0,getWorldWidth()-1)
            y = randint(0,getWorldHeight()-1)
        setObjectAt(x,y,honeyId)
        honeyPos.append((x, y))

    
    

##

def stepWorld( it = 0 ):
    global xAgent, yAgent, xViewOffset, yViewOffset

    pygame.draw.rect(screen, (0,0,0), (0, 0, screenWidth, screenHeight), 0) # overkill - can be optimized. (most sprites are already "naturally" overwritten)
    

    for y in range(getViewHeight()):
        for x in range(getViewWidth()):
            # assume: north-is-upper-right

            xTile = ( xViewOffset + x + getWorldWidth() ) % getWorldWidth()
            yTile = ( yViewOffset + y + getWorldHeight() ) % getWorldHeight()

            heightNoise = -8 #en pixel (permet de reajuster le niveau de l'eau)

            if addNoise % 3 == 1: # mode1
                if terrainMap[yTile][xTile]==0:
                    # v1.
                    heightNoise = math.sin((it)/23+yTile) * math.sin((it)/7+xTile) * heightMultiplier/10 + math.cos((it)/17+yTile+xTile) * math.cos((it)/31+yTile) * heightMultiplier
                    heightNoise = math.sin((it)/199) * heightNoise
            elif addNoise % 3 == 2:
                if terrainMap[yTile][xTile]==0:
                    # v2.
                    heightNoise = math.sin((it)/13+yTile*19) * math.cos((it)/17+xTile*41) * heightMultiplier
                    heightNoise = math.sin((it)/199) * heightNoise


            height = getHeightAt( xTile , yTile ) * heightMultiplier + heightNoise

            xScreen = xScreenOffset + x * tileTotalWidth / 2 - y * tileTotalWidth / 2
            yScreen = yScreenOffset + y * tileVisibleHeight / 2 + x * tileVisibleHeight / 2 - height

            

            screen.blit( tileType[ getTerrainAt( xTile , yTile ) ] , (xScreen, yScreen)) # display terrain

            for level in range(objectMapLevels):
                if getObjectAt( xTile , yTile , level)  > 0: # object on terrain?
                    screen.blit( objectType[ getObjectAt( xTile , yTile, level) ] , (xScreen, yScreen - heightMultiplier*(level+1) ))

            if getAgentAt( xTile, yTile ) != 0: # agent on terrain?
                screen.blit( agentType[ getAgentAt( xTile, yTile ) ] , (xScreen, yScreen - heightMultiplier ))

    return

def stepAgents(it = 0):
    # move agent
    if it % (maxFps/10) == 0:
        shuffle(agentsInformation['agents']) # shuffle agents in in-place (i.e. agents is modified)
        
        for a in agentsInformation['agents']:   
            if a.type == fishId and random() < 0.5:
                a.moveToMate()
            else:
                if a.type == bearId:
                    a.manger-=1
                    
                    if a.manger <= 0:
                        a.moveToNearestFood()
                        #continue
                    
                    if a.manger > 0:
                        a.move3()
                        continue
                    
                a.move()
            #if random() < 0.08:
            a.reproduce()
    return
### ### ### ### ### ### ### #### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### FIRE ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### #### ### ### ### ### ### ### ### ###

#firstFire = False 
#xFire, yFire = None, None

def noMoreObject(obj, level = 1):
    boolean = True 
    for i in range(getWorldWidth()):
        for j in range(getWorldHeight()):
            if getObjectAt(i, j, level) == obj:
                boolean = False
    return boolean

"""
def spreadFire(x, y):
    treeNeighbors = []
    for i in [-1, 0, 1]:
        for j in [-1, 0, 1]:
            if i == 0 and j == 0:
                continue
            if getObjectAt(x+i, y+j, 1) in {1, 5}:#arbre caca ou normal
                setObjectAt(x+i, y+j, burningTreeId)
                treeNeighbors.append((x+i, y+j))
    return treeNeighbors

def neighborsFire(x, y, rayon = 1):
    treeNeighbors = []
    for i in range(-rayon, rayon+1):
        for j in range(-rayon, rayon+1):
            if i == 0 and j == 0: #cas où on tombe sur notre case actuelle, on saute !
                continue
            xNeighbor = (x + i + getWorldWidth()) % getWorldWidth()
            yNeighbor = (y + j + getWorldHeight()) % getWorldHeight()
            treeNeighbors.append((xNeighbor, yNeighbor))
    return treeNeighbors 
"""

def startFire():
    """
    x = randint(0,getWorldWidth()-1)
    y = randint(0,getWorldHeight()-1)
    while getTerrainAt(x,y) != grassId and getObjectAt(x,y,1) != treeId:
        x = randint(0,getWorldWidth()-1)
        y = randint(0,getWorldHeight()-1)
    """
    if len(treeList) > 0:
        shuffle(treeList)
        x,y=treeList[0]
        setObjectAt(x,y,noObjectId)
        setObjectAt(x,y,burningTreeId)
        treeList.remove((x, y))
        burningTreeList.append((x, y))
        return x, y 

def startFire2(x, y):
    setObjectAt(x,y,noObjectId)
    setObjectAt(x,y,burningTreeId)
    treeList.remove((x, y))
    burningTreeList.append((x, y))
    return x, y 

def spreadFire(rayon = 2):
    moore = {i for i in range(-rayon,rayon+1)}
    copyTree = copy.deepcopy(treeList)
    copyBTree = copy.deepcopy(burningTreeList)

    newBurningTreeList = []
    for i1, i2 in copyBTree:
        for j1, j2 in copyTree:
            if j1-i1 in moore and j2-i2 in moore :
                x,y=startFire2(j1, j2)
                copyTree.remove((x,y))
                newBurningTreeList.append((x, y))
    #on remplace tous les arbre qui brule par des arbre eteint.
    for x,y in copyBTree:
        setObjectAt(x,y,burnedTreeId)

    burningTreeList.clear()
    return newBurningTreeList
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### COMPTEUR ### ### ### ### ### ### ### ##
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###

def MajScore(font,it):
    a=getSameKind(bearId)
    b=getSameKind(fishId)
    c=len(treeList)
    ScOurs = font.render(f"Nb Ours : {a} / {Ours.maxBear}", True, (255, 255, 255))
    screen.blit(ScOurs, (0, 0))
    ScFish = font.render(f"Nb Poisson : {b} / {Poisson.maxFish}", True, (255, 255, 255))
    screen.blit(ScFish, (0, 20))
    ScArbre= font.render(f"Nb Arbre : {c} / {NBArbre}", True, (255, 255, 255))
    screen.blit(ScArbre,(0,40))
    csvappend(filename,[[it, a,b,c]])

def Fin(font):
    affiche = font.render(f"Game Over", True, (255, 255, 255))
    screen.blit(affiche, (((screenWidth-6*37)/2), 2*37))

def Pause():
    pause=True
    
    while pause==True:
        for event in pygame.event.get():
            #quitte la simu quand on veut
            if event.type == QUIT:
                pygame.quit()
                sys.exit()
            if event.type == KEYUP:
                #idem
                if event.key == K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                #barra space: pour dépause
                if event.key == K_SPACE:
                    pause=False



### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###

timestamp = datetime.datetime.now().timestamp()

displayWelcomeMessage()

initWorld()
NBArbre=len(treeList)
font = pygame.font.SysFont(None, 25)
font2= pygame.font.SysFont(None, 60)
print ("initWorld:",datetime.datetime.now().timestamp()-timestamp,"second(s)")
timeStampStart = timeStamp = datetime.datetime.now().timestamp()

it = itStamp = 0

userExit = False
Affichage=False
while userExit == False:
    if it != 0 and it % 100 == 0 and verboseFps:
        print ("[fps] ", ( it - itStamp ) / ( datetime.datetime.now().timestamp()-timeStamp ) )
        timeStamp = datetime.datetime.now().timestamp()
        itStamp = it

    #screen.blit(pygame.font.render(str(currentFps), True, (255,255,255)), (screenWidth-100, screenHeight-50))

    stepWorld(it)

    if treeList==[] and burningTreeList ==[]:#condition de game over
        Fin(font2)
    else:
        stepAgents(it)

    #if getSameKind(fishId) == 0:
    #setFire()
    if random() < (len(shitList) + len(shitTreeList)) / (100*len(treeList)+1):
        startFire()
    if(it%150==0):
        burningTreeList =spreadFire()

    ####################Key COMMAND######################
    # continuous stroke
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT] and not ( keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] ) and xViewOffset > 0:
        xViewOffset  = (xViewOffset - 1 + getWorldWidth() ) % getWorldWidth()
        if verbose:
            print("View at (",xViewOffset ,",",yViewOffset,")")
    elif keys[pygame.K_RIGHT] and not ( keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] ) and xViewOffset + viewWidth < getWorldWidth():
        xViewOffset = (xViewOffset + 1 ) % getWorldWidth()
        if verbose:
            print("View at (",xViewOffset ,",",yViewOffset,")")
    elif keys[pygame.K_DOWN] and not ( keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] ) and (yViewOffset + viewHeight < getWorldHeight()):
        yViewOffset = (yViewOffset + 1 )
        if verbose:
            print("View at (",xViewOffset,",",yViewOffset,")")
    elif keys[pygame.K_UP] and not ( keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] ) and yViewOffset > 0:
        yViewOffset = (yViewOffset - 1 + getWorldHeight() ) % getWorldHeight()
        if verbose:
            print("View at (",xViewOffset,",",yViewOffset,")")

    # single stroke
    for event in pygame.event.get():
        #condition d'arret
        if event.type == QUIT:
            pygame.quit()
            sys.exit()
        #si on relache le bouton
        if event.type == KEYUP:
            #echap: pour sortir du jeux
            if event.key == K_ESCAPE:
                userExit = True
            #barra space: pour pause
            elif event.key == K_SPACE:
                Pause()
            #Shit+n: pour changer les vagues
            elif event.key == pygame.K_n and pygame.key.get_mods() & pygame.KMOD_SHIFT:
                addNoise +=1
                print ("noise is",addNoise%3==0)
            #shift+a: pour mettre l'affichage
            elif pygame.key.get_mods() & pygame.KMOD_SHIFT and event.key == pygame.K_a:
                Affichage=not Affichage
            #s: prend des screenshots
            elif event.key == pygame.K_s:
                pygame.image.save(screen, "capture"+str(it)+".png")
            #v: pour verbose (afficher les details)
            elif event.key == pygame.K_v:
                verbose = not(verbose)
                print ("verbose is",verbose)
            #f: affiche les fps (toutes les 100 iteration)
            elif event.key == pygame.K_f:
                verboseFps = not(verboseFps)
                print ("verbose FPS is",verboseFps)
            #fleche: les direction de la camera
            elif event.key == pygame.K_LEFT and pygame.key.get_mods() & pygame.KMOD_SHIFT and xViewOffset > 0:
                xViewOffset  = (xViewOffset - 1 + getWorldWidth() ) % getWorldWidth()
                if verbose:
                    print("View at (",xViewOffset ,",",yViewOffset,")")
            elif event.key == pygame.K_RIGHT and pygame.key.get_mods() & pygame.KMOD_SHIFT and xViewOffset + viewWidth < getWorldWidth() :
                xViewOffsevt = (xViewOffset + 1 ) % getWorldWidth()
                if verbose:
                    print("View at (",xViewOffset ,",",yViewOffset,")")
            elif event.key == pygame.K_DOWN and pygame.key.get_mods() & pygame.KMOD_SHIFT and yViewOffset + viewHeight < getWorldHeight():
                yViewOffset = (yViewOffset + 1 + getWorldHeight()) % getWorldHeight() 
                if verbose:
                    print("View at (",xViewOffset,",",yViewOffset,")")
            elif event.key == pygame.K_UP and pygame.key.get_mods() & pygame.KMOD_SHIFT and yViewOffset > 0 :
                yViewOffset = (yViewOffset - 1 + getWorldHeight() ) % getWorldHeight()
                if verbose:
                    print("View at (",xViewOffset,",",yViewOffset,")")
            #SHIFT+o: aggrandi le nombre de case mais pas de zoom et/ou dezoom
            elif event.key == pygame.K_o and not( pygame.key.get_mods() & pygame.KMOD_SHIFT ) :
                if viewWidth > 1:
                    viewWidth = viewWidth - 1
                    viewHeight = viewHeight - 1
                if verbose:
                    print ("View surface is (",viewWidth,",",viewHeight,")")
            #o: retreci le nombre de case du monde!
            elif event.key == pygame.K_o and pygame.key.get_mods() & pygame.KMOD_SHIFT:
                if viewWidth < worldWidth :
                    viewWidth = viewWidth + 1
                    viewHeight = viewHeight + 1
                if verbose:
                    print ("View surface is (",viewWidth,",",viewHeight,")")
    ##################FIN KEY COMMAND#########################################
    if Affichage :
        MajScore(font, it)
    pygame.display.flip()
    
    fpsClock.tick(maxFps) # recommended: 30 fps

    it += 1
    

fps = it / ( datetime.datetime.now().timestamp()-timeStampStart )
print ("[Quit] (", fps,"frames per second )")

pygame.quit()
sys.exit()# 
# Authors : Lili ZHENG and Emilie LIN
# 
# Based on: World of Isotiles from nicolas.bredeche(at)sorbonne-universite.fr
#
# Started: 2018-11-17
# purpose: basic code developped for teaching artificial life and ecological simulation at Sorbonne Univ. (SU)
# couse: L2, 2i013 Projet, "Vie Artificielle"
# licence: CC-BY-SA
#
# Credits for third party resources used in this project:
# - Assets: https://www.kenney.nl/ (great assets by Kenney Vleugels with *public domain license*)
#           https://craftpix.net/file-licenses/ 
#           <a href="https://fr.freepik.com/vecteurs-libre/ruche-abeille-style-dessin-anime-conception-illustration-brindille_36611128.htm#query=miel&position=13&from_view=search&track=sph">Image de logturnal</a> sur Freepik
# - https://www.uihere.com/free-cliparts/space-invaders-extreme-2-video-game-arcade-game-8-bit-space-invaders-3996521
#
# Random bookmarks:
# - scaling images: https://stackoverflow.com/questions/43196126/how-do-you-scale-a-design-resolution-to-other-resolutions-with-pygame
# - thoughts on grid worlds: http://www-cs-students.stanford.edu/~amitp/game-programming/grids/
# - key pressed? https://stackoverflow.com/questions/16044229/how-to-get-keyboard-input-in-pygame
# - basic example to display tiles: https://stackoverflow.com/questions/20629885/how-to-render-an-isometric-tile-based-world-in-python
# - pygame key codes: https://www.pygame.org/docs/ref/key.html
# - pygame capture key combination: https://stackoverflow.com/questions/24923078/python-keydown-combinations-ctrl-key-or-shift-key
# - methods to initialize a 2D array: https://stackoverflow.com/questions/2397141/how-to-initialize-a-two-dimensional-array-in-python
# - bug with SysFont - cf. https://www.reddit.com/r/pygame/comments/1fhq6d/pygamefontsysfont_causes_my_script_to_freeze_why/
#       myfont = pygame.font.SysFont(pygame.font.get_default_font(), 16)
#       myText = myfont.render("Hello, World", True, (0, 128, 0))
#       screen.blit(myText, (screenWidth/2 - text.get_width() / 2, screenHeight/2 - text.get_height() / 2))
#       ... will fail.

import sys
import datetime
from random import *
import math
import time
import copy
from Launcher import debut
import pygame
from pygame.locals import *
import csv
from cvsWriter import csvappend,csvwrite

filename = sys.argv[1] #le fichier entre en param 
#Creation entete du fichier et vide le fichier
csvwrite(filename, [["#it",'Ours', 'Poisson', 'Arbre']])

versionTag = "2023-03-19_3h03"

### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###

# display screen dimensions
screenWidth = 930 #930
screenHeight = 640 #640
size=1 #valeur compris entre 1,2
# world dimensions (ie. nb of cells in total)
worldWidth = 32*size
worldHeight = 32*size

# concentration de map pour un multiple de 32
# après avoir fait un echantillonage, on obtient une equation du type ax = y 
# avec x la taille de la map, a le coef directeur et y la concentration terre/map
CONCENTRATION = 1559/(32**2 * 2)*worldWidth*worldHeight
pourcentageArbre = 0.2
pourcentageMiel = pourcentageArbre * 0.015

# set surface of displayed tiles (ie. nb of cells that are rendered) -- must be superior to worldWidth and worldHeight
viewWidth = 32 #32
viewHeight = 32 #32

scaleMultiplier = 0.25 # re-scaling of loaded images

objectMapLevels = 8 # number of levels for the objectMap. This determines how many objects you can pile upon one another.

# set scope of displayed tiles
xViewOffset = 0
yViewOffset = 0

addNoise = 1

maxFps = 30 # set up maximum number of frames-per-second

verbose = False # display message in console on/off
verboseFps = False # display FPS every once in a while



### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###


pygame.init()

debut()

pygame.key.set_repeat(5,5)

fpsClock = pygame.time.Clock()

screen = pygame.display.set_mode((screenWidth, screenHeight), DOUBLEBUF)


pygame.display.set_caption('Echo-System')

###

# spritesheet-specific -- as stored on the disk ==> !!! here, assume 128x111 with 64 pixels upper-surface !!!
# Values will be updated *after* image loading and *before* display starts
tileTotalWidth = 111  # width of tile image
tileTotalHeight = 128 # height of tile image
tileVisibleHeight = 64 # height "visible" part of the image, i.e. top part without subterranean part

###
"""
Et on les lie à des variables identifiants 
On chargera les images objectType[arbreId] 
Tel que objectType : la selection d'image
Et arbreId : le choix de l'image
"""

def loadImage(filename):
    image = pygame.image.load(filename).convert_alpha()
    image = pygame.transform.scale(image, (int(tileTotalWidth*scaleMultiplier), int(tileTotalHeight*scaleMultiplier)))
    return image

tileType = [
    loadImage('assets/basic111x128/platformerTile_05.png'), #water
    loadImage('assets/basic111x128/voxelTile_55.png'), # grass
    loadImage('assets/basic111x128/platformerTile_33.png'), # brick
    loadImage('assets/basic111x128/abstractTile_12.png'), # blue grass (?)
    loadImage('assets/basic111x128/abstractTile_09.png'), # grey brock
    loadImage('assets/basic111x128/platformerTile_04.png') #sand
]

objectType = [
    None, # default -- never drawn 0
    loadImage('assets/basic111x128/tree_small_NW_ret.png'), # normal tree 1
    loadImage('assets/basic111x128/blockHuge_N_ret.png'), # construction block 2
    loadImage('assets/other/fire.png'), # burning tree / fire 3
    loadImage('assets/other/honey.png'), #honey 4
    loadImage('assets/basic111x128/cacarbre1.png'),#cacarbre 5
    loadImage('assets/basic111x128/tronc.png'), #tronc 6
    loadImage('assets/basic111x128/tree_V.png'), #ARBRE DE LA VIE WSH 7
    loadImage('assets/basic111x128/caca.png') #cacaemote 8
]

agentType = [
    None, # default -- never drawn
    loadImage('assets/basic111x128/invader_ret.png'), # invader
    loadImage('assets/craftpix/Icons_04.png'), #fish
    loadImage('assets/other/ours.png'), #ours
    loadImage('assets/other/ourson.png') #ourson haribo
]

noObjectId = noAgentId = 0
waterId = 0
grassId = 1
treeId = 1
burningTreeId = 3
burnedTreeId = 6
honeyId = 4
invaderId = 1
fishId = 2
bearId = 3
blockId = 2
cacaId = 8
cacaArbreId = 5


###

# re-scale reference image size -- must be done *after* loading sprites
tileTotalWidth = tileTotalWidth * scaleMultiplier  # width of tile image, as stored in memory
tileTotalHeight = tileTotalHeight * scaleMultiplier # height of tile image, as stored in memory
tileVisibleHeight = tileVisibleHeight * scaleMultiplier # height "visible" part of the image, as stored in memory

heightMultiplier = tileTotalHeight/2 # should be less than (or equal to) tileTotalHeight

###

terrainMap = [x[:] for x in [[0] * worldWidth] * worldHeight]
heightMap  = [x[:] for x in [[0] * worldWidth] * worldHeight]
objectMap = [ [ [ 0 for i in range(worldWidth) ] for j in range(worldHeight) ] for k in range(objectMapLevels) ]
agentMap   = [x[:] for x in [[0] * worldWidth] * worldHeight]

###

# set initial position for display on screen
xScreenOffset = screenWidth/2 - tileTotalWidth/2
yScreenOffset = 3*tileTotalHeight # border. Could be 0.

###

# collection of agents 
agentsInformation = {
    'agents' : [],
    'fish_pheromones' : [x[:] for x in [[0] * worldWidth] * worldHeight],
    'salinite' : 0
}


honeyPos = []
treeList = []
burningTreeList = []
shitList = []
shitTreeList = []

### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###


def displayWelcomeMessage():

    print ("")
    print ("=-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-=")
    print ("=-=         Echo-System                         =-=")
    print ("=-=         LU2IN013                            =-=") 
    print ("=-=                                             =-=") 
    print ("=-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-=")
    print (">> v.",versionTag)
    print ("")

    print ("Screen resolution : (",screenWidth,",",screenHeight,")")
    print ("World surface     : (",worldWidth,",",worldHeight,")")
    print ("View surface      : (",viewWidth,",",viewHeight,")")
    print ("Verbose all       :",verbose)
    print ("Verbose fps       :",verboseFps)
    print ("Maximum fps       :",maxFps)
    print ("")

    print ("# Hotkeys:")
    print ("\tcursor keys : move around (use shift for tile-by-tile move)")
    print ("\tv           : verbose mode")
    print ("\tf           : display frames-per-second")
    print ("\to           : decrease view surface")
    print ("\tO           : increase view surface")
    print ("\tESC         : quit")
    print ("\tN           : change wave mode")
    print ("")

    return

def getWorldWidth():
    return worldWidth

def getWorldHeight():
    return worldHeight

def getViewWidth():
    return viewWidth

def getViewHeight():
    return viewHeight

def getTerrainAt(x,y):
    return terrainMap[y][x]

def setTerrainAt(x,y,type):
    terrainMap[y][x] = type

def getHeightAt(x,y):
    return heightMap[y][x]

def setHeightAt(x,y,height):
    heightMap[y][x] = height

def setHeightAt2(x,y,height): #version accumulative
    if heightMap[y][x]<height:
        heightMap[y][x] = height

def getObjectAt(x,y,level=0):
    if level < objectMapLevels:
        return objectMap[level][y][x]
    else:
        print ("[ERROR] getObjectMap(.) -- Cannot return object. Level does not exist.")
        return 0

def setObjectAt(x,y,type,level=0): # negative values are possible: invisible but tangible objects (ie. no display, collision)
    if level < objectMapLevels:
        objectMap[level][y][x] = type
    else:
        print ("[ERROR] setObjectMap(.) -- Cannot set object. Level does not exist.")
        return 0

def getAgentAt(x,y):
    return agentMap[y][x]

def setAgentAt(x,y,type):
    agentMap[y][x] = type

def getFishPheromones(x, y):
    return agentsInformation['fish_pheromones'][x][y]

def setFishPheromonesAt(x, y, ph):
    agentsInformation['fish_pheromones'][x][y] += ph 

def getMooreNeighborhood(x, y):
    neighborhood = {}
    for i in [-1, 0, 1]:
        for j in [-1, 0, 1]:
            if i != 0 and j != 0:
                neighborhood.update({getFishPheromones(i, j) : (x + i, y + j)})
    return neighborhood

def getInstanceAt(x, y):
    for i in agentsInformation['agents']:
        if i.x == x and i.y == y:
            return i
    
    return None



def getDistance(x1, y1, x2, y2):
    return math.sqrt((y2-y1)**2 + (x2-x1)**2)

def getSameKind(kind):
    population = 0
    for i in agentsInformation['agents']:
        if i.type == kind:
            population += 1
    return population

### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### Agents
###
###

class BasicAgent:
    ident = 0
    def __init__(self,imageId, x = None, y = None, energy = 10):
        self.type = imageId
        BasicAgent.ident = BasicAgent.ident + 1
        self.id = BasicAgent.ident
        self.dirX = [-1, 0, +1][randint(0,2)]
        self.dirY = [-1, 0, +1][randint(0,2)] 
        self.reset()
        if x is not None and y is not None:
            self.move2(x, y)
        self.energy = energy
        return

    def reset(self):
        self.x = randint(0,getWorldWidth()-1)
        self.y = randint(0,getWorldWidth()-1)
        while getTerrainAt(self.x,self.y) != 0 or getObjectAt(self.x,self.y) != 0 or getAgentAt(self.x,self.y) != 0:
            self.x = randint(0,getWorldWidth()-1)
            self.y = randint(0,getWorldHeight()-1)
        setAgentAt(self.x,self.y,self.type)
        return

    def move(self):
        pass 

    def move2(self,xNew,yNew):
        success = False
        if getObjectAt( (self.x+xNew+worldWidth)%worldWidth , (self.y+yNew+worldHeight)%worldHeight ) == 0 and getAgentAt(self.x,self.y) != 0: 
            setAgentAt( self.x, self.y, noAgentId)
            self.x = ( self.x + xNew + worldWidth ) % worldWidth
            self.y = ( self.y + yNew + worldHeight ) % worldHeight
            setAgentAt( self.x, self.y, self.type)
            success = True
        if verbose == True:
            if success == False and verbose:
                print ("agent of type ",str(self.type)," cannot move.")
            else:
                print ("agent of type ",str(self.type)," moved to (",self.x,",",self.y,")")
        return

    def getPosition(self):
        return (self.x,self.y)
    
    def getDirection(self):
        return (self.dirX, self.dirY)

    def getType(self):
        return self.type

    def reproduce(self):  
        for i in agentsInformation['agents']:
            for p in [-1, 0, 1]:
                for q in [-1, 0, 1]:
                    if i != self and i.type == self.type:
                        if (self.x + p, self.y + q) == (i.x, i.y):
                            #if self.energy > 0:
                            return (self.x + p, self.y + q)
        return (None, None)
    
    def killAgent(self):
        setAgentAt(self.x,self.y,noAgentId)
        agentsInformation['agents'].remove(self)
        del self
        return 

    def loseEnergy(self):
        self.energy -= CONCENTRATION*getSameKind(self.type)
    
    def setEnergy(self, x):
        self.energy = self.energy + x

 ######################   
    def setCheatCodeEnergy(self, min, energyBoost):
        if getSameKind(self.type) == min:
            for i in agentsInformation['agents']:
                if i.type == self.type:
                    i.energy += energyBoost 
            #agentsInformation['fish_pheromones'] = [x[:] for x in [[0] * worldWidth] * worldHeight]
        return 
 #######################

class Poisson(BasicAgent):
    fishEnergy = 30
    maxFish = round(CONCENTRATION*pourcentageArbre)//(3*size)
    minFish = round(CONCENTRATION*0.008)
    pReprodFish = 0.0005
    def __init__(self, imageId = 2, x = None, y = None):
        BasicAgent.__init__(self, imageId, x, y, Poisson.fishEnergy)

    def move(self):
        xNew = self.x
        yNew = self.y
        attempt = 5
        if random() < 0.5:
            xNew = ( self.x + [-1,+1][randint(0,1)] + getWorldWidth() ) % getWorldWidth()
            while getTerrainAt(xNew,self.y) == 1:
                xNew = ( self.x + [-1,+1][randint(0,1)] + getWorldWidth() ) % getWorldWidth()
                attempt = attempt - 1
                if attempt > 0:
                    return 
            
        else:
            yNew = ( self.y + [-1,+1][randint(0,1)] + getWorldHeight() ) % getWorldHeight()
            while (getTerrainAt(self.x,yNew) == 1):
                yNew = ( self.y + [-1,+1][randint(0,1)] + getWorldHeight() ) % getWorldHeight()
                attempt = attempt - 1
                if attempt > 0:
                    return
        
        if getObjectAt(xNew,yNew) in {waterId, cacaId} and getAgentAt(xNew,yNew) != fishId and getAgentAt(xNew, yNew) == noAgentId: #don't collide with object and an instance of same kind
            setAgentAt(self.x,self.y,noAgentId)
            self.x = xNew
            self.y = yNew
            setAgentAt(self.x,self.y,self.type)
            setFishPheromonesAt(self.x, self.y, 1)
            #self.eatCaca()
            #self.loseEnergy()
        if verbose == True:
            print ("agent of type ",str(self.type),"located at (",self.x,",",self.y,")")
        return

    def moveToMate(self):
        buffer = getMooreNeighborhood(self.x, self.y)
        max_pheromones = max(buffer.keys())
        xNew, yNew = buffer[max_pheromones]
        xNew = (xNew + getWorldWidth()) % getWorldWidth()
        yNew = (yNew + getWorldHeight()) % getWorldHeight()

        if getObjectAt(xNew,yNew) in {waterId, cacaId} and getTerrainAt(xNew,yNew) != 1 and getAgentAt(xNew, yNew) == noAgentId: # dont move if collide with object or is on land
            setAgentAt(self.x,self.y,noAgentId)
            self.x = xNew
            self.y = yNew
            setAgentAt(self.x,self.y,self.type)
            setFishPheromonesAt(self.x, self.y, 1)
            self.setCheatCodeEnergy(Poisson.minFish,Poisson.fishEnergy)
        if verbose == True:
            print ("agent of type ",str(self.type),"located at (",self.x,",",self.y,")")
        return


    """
    def moveToMate(self):
        buffer = getMooreNeighborhood(self.x, self.y)
        max_pheromones = max(buffer.keys())
        xNew, yNew = buffer[max_pheromones]
        disparait=True

        if (xNew>getWorldWidth() or xNew<0 or yNew>getWorldHeight() or yNew<0) and random() < (0.5):#ajouter a la proba le nombre de phero dans la map diviser 1000
            disparait=False

        xNew = (xNew + getWorldWidth()) % getWorldWidth()
        yNew = (yNew + getWorldHeight()) % getWorldHeight()
        if not disparait :
            if getObjectAt(xNew,yNew) == 0 and getTerrainAt(xNew,yNew) != 1 and getAgentAt(xNew,yNew) != fishId: # bouge si pas d'objet, ni de terre, ni d'autres agents
                setAgentAt(self.x,self.y,noAgentId)
                self.x = xNew
                self.y = yNew
                setAgentAt(self.x,self.y,self.type)
                setFishPheromonesAt(self.x, self.y, 1)
                self.loseEnergy()
            if verbose == True:
                print ("agent of type ",str(self.type),"located at (",self.x,",",self.y,")")
        else :
            pass
            #self.killAgent()
        return
    """

    def reproduce(self):  
        xNew, yNew = BasicAgent.reproduce(self)
        if (xNew is not None and yNew is not None and Poisson.maxFish > getSameKind(self.type)) or getSameKind(self.type) < Poisson.minFish and random() < Poisson.pReprodFish:
            newFish = Poisson(fishId)
            agentsInformation['agents'].append(newFish)
            self.energy = self.energy - 2
            if verbose == True:
                print ("agent of type ",str(self.type),"reproduced at (",self.x,",",self.y,")")
        return
    
    def eatCaca(self):
        if (self.x, self.y) in shitList:
            shitList.remove((self.x, self.y))
            setObjectAt(self.x, self.y, noObjectId)
            if verbose == True:
                print ("agent of type ",str(self.type),"ate at (",self.x,",",self.y,")")


class Ours(BasicAgent):
    maxBear = round(0.015*CONCENTRATION) 
    minBear = 5
    bearEnergy = 15
    pReprodBear = 0.5
    def __init__(self, imageId = 3, x = None, y = None):
        self.manger = -1
        super().__init__(imageId, x, y, Ours.bearEnergy)
        super().move2(getWorldWidth() // 2, getWorldHeight() // 2)
    
    def move(self):
        if getAgentAt(self.x, self.y) == fishId:
            self.eatFish()
        elif getObjectAt(self.x, self.y) == honeyId:
            self.eatHoney()

        xNew = self.x
        yNew = self.y
        if random() < 0.5:
            xNew = ( self.x + [-1,+1][randint(0,1)] + getWorldWidth() ) % getWorldWidth()
        else:
            yNew = ( self.y + [-1,+1][randint(0,1)] + getWorldHeight() ) % getWorldHeight()
        #can move anywhere
        setAgentAt(self.x,self.y,noAgentId)
        self.x = xNew
        self.y = yNew
        setAgentAt(self.x,self.y,self.type)
        self.loseEnergy()
        
        """
        if self.manger <= -1:
            if getAgentAt(self.x, self.y) == fishId:
                self.eatFish()
            elif getObjectAt(self.x, self.y) == honeyId:
                self.eatHoney()
        """
        if self.manger == 0:
            if getObjectAt(self.x, self.y) in {treeId,burnedTreeId}:
                setObjectAt(self.x, self.y, cacaArbreId)
                shitTreeList.append((self.x, self.y))
            else:
                setObjectAt(self.x, self.y, cacaId)
                shitList.append((self.x, self.y))
            if verbose == True:
                print ("agent of type ",str(self.type),"took a shit at (",self.x,",",self.y,")")
        if verbose == True:
            print ("agent of type ",str(self.type),"located at (",self.x,",",self.y,")")
        return
        
    
    def move2(self, xNew, yNew):
        if getAgentAt(self.x, self.y) == fishId:
            self.eatFish()
        elif getObjectAt(self.x, self.y) == honeyId:
            self.eatHoney()
        success = False
  
        setAgentAt( self.x, self.y, noAgentId)
        self.x = ( self.x + xNew + worldWidth ) % worldWidth
        self.y = ( self.y + yNew + worldHeight ) % worldHeight
        setAgentAt( self.x, self.y, self.type)
        success = True

        """
        if self.manger <= -1:
            if getAgentAt(self.x, self.y) == fishId:
                self.eatFish()
            elif getObjectAt(self.x, self.y) == honeyId:
                self.eatHoney()
        """
        if self.manger == 0:
            if getObjectAt(self.x, self.y) in {treeId,burnedTreeId}:
                setObjectAt(self.x, self.y, cacaArbreId)
                shitTreeList.append((self.x, self.y))
            else:
                setObjectAt(self.x, self.y, cacaId)
                shitList.append((self.x, self.y)) 
            if verbose == True:
                print ("agent of type ",str(self.type),"took a shit at (",self.x,",",self.y,")")
        if verbose == True:
            if success == False and verbose:
                print ("agent of type ",str(self.type)," cannot move.")
            else:
                print ("agent of type ",str(self.type)," moved to (",self.x,",",self.y,")")
        return
    
    
    def move3(self):
        
        if getAgentAt(self.x, self.y) == fishId:
            self.eatFish()
        elif getObjectAt(self.x, self.y) == honeyId:
            self.eatHoney()

        xNew = self.x
        yNew = self.y
        if random() < 0.5:
            self.dirX = [-1, 0, +1][randint(0,2)]
        else:
            self.dirY = [-1, 0, +1][randint(0,2)]
        xNew = ( self.x + self.dirX + getWorldWidth() ) % getWorldWidth()
        yNew = ( self.y + self.dirY + getWorldHeight() ) % getWorldHeight()
        #can move anywhere
        setAgentAt(self.x,self.y,noAgentId)
        self.x = xNew
        self.y = yNew
        setAgentAt(self.x,self.y,self.type)
        self.loseEnergy()
        
        """
        if self.manger <= -1:
            if getAgentAt(self.x, self.y) == fishId:
                self.eatFish()
            elif getObjectAt(self.x, self.y) == honeyId:
                self.eatHoney()
        """
        if self.manger == 0:
            if getObjectAt(self.x, self.y) in {treeId,burnedTreeId}:
                setObjectAt(self.x, self.y, cacaArbreId)
                shitTreeList.append((self.x, self.y))
            else:
                setObjectAt(self.x, self.y, cacaId)
                shitList.append((self.x, self.y))
            if verbose == True:
                print ("agent of type ",str(self.type),"took a shit at (",self.x,",",self.y,")")
        if verbose == True:
            print ("agent of type ",str(self.type),"located at (",self.x,",",self.y,")")
        return

    def reproduce(self):  
        xNew, yNew = BasicAgent.reproduce(self)
        if xNew is not None and yNew is not None and Ours.maxBear > getSameKind(self.type)or getSameKind(self.type) < Ours.minBear and random() < Ours.pReprodBear:
            newBear = Ours(bearId, xNew, yNew)
            agentsInformation['agents'].append(newBear)
            if verbose == True:
                print ("agent of type ",str(self.type),"reproduced at (",self.x,",",self.y,")")
        return
    
    def eatFish(self):
        for p in [-1, 0, 1]:
            for q in [-1, 0, 1]:
                if getAgentAt((self.x + p + getWorldWidth())%getWorldWidth(), (self.y + q + getWorldHeight())%getWorldHeight()) == fishId:
                    prey = getInstanceAt((self.x + p + getWorldWidth())%getWorldWidth(), (self.y + q + getWorldHeight())%getWorldHeight())
                    if prey is not None:
                        prey.killAgent()
                        self.setEnergy(1)
                        if self.manger < 0:
                            self.manger = 10
                        if verbose == True:
                            print ("agent of type ",str(self.type),"ate a fish at (",self.x,",",self.y,")")

    
    def eatHoney(self):
        for p in [-1, 0, 1]:
            for q in [-1, 0, 1]:
                if getObjectAt((self.x + p + getWorldWidth())%getWorldWidth(), (self.y + q + getWorldHeight())%getWorldHeight()) == honeyId:
                        self.energy += math.ceil(CONCENTRATION*pourcentageMiel)
                        if self.manger < 0:
                            self.manger = 10
                        if verbose == True:
                            print ("agent of type ",str(self.type),"ate honey at (",self.x,",",self.y,")")
    
    def getEnergy(self):
        print("Energie : ", self.energy)
        return
    
    def nearestFood(self):
        honeyX, honeyY = honeyPos[0]
        dist1 = getDistance(honeyX, honeyY, self.x, self.y)
        for i in honeyPos:
            posX, posY = i 
            dist1 = getDistance(honeyX, honeyY, self.x, self.y)
            dist2 = getDistance(posX, posY, self.x, self.y)
            if dist2 < dist1:
                honeyX, honeyY = posX, posY 
        

        fishX, fishY = 0, 0
        dist1 = getDistance(fishX, fishY, self.x, self.y)
        for i in agentsInformation['agents']:
            if i.type == fishId:
                dist1 = getDistance(fishX, fishY, self.x, self.y)
                dist2 = getDistance(i.x, i.y, self.x, self.y)
                if dist2 < dist1:
                    fishX, fishY = i.x, i.y 
        
        return min((honeyX, honeyY), (fishX, fishY))
    
    def moveToNearestFood(self):
        X, Y = self.nearestFood()
        tmpX = X 
        tmpY = Y  
        if tmpX > 0:
            if tmpY > 0:
                self.move2(1, 1)
            elif tmpY < 0 :
                self.move2(1, - 1)
            else:
                self.move2(1, 0 )
        elif tmpX == 0:
            if tmpY > 0:
                self.move2(0, 1)
            else:
                self.move2(0,-1)
        else:
            if tmpY > 0:
                self.move2(-1, 1)
            elif tmpY < 0 :
                self.move2(-1, -1)
            else:
                self.move2(-1, 0)       
        
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### AJOUTS ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###

def setCoord(x_offset, y_offset, terrain, hauteur):
    for x in range( len( terrain[0] ) ):
        for y in range( len( terrain ) ):
            setTerrainAt( x+x_offset, y+y_offset, terrain[x][y] )
            setHeightAt( x+x_offset, y+y_offset, hauteur[x][y] )
            setObjectAt( x+x_offset, y+y_offset, -1 ) # add a virtual object: not displayed, but used to forbid agent(s) to come here.

def setCoord2(x_offset, y_offset, terrain, hauteur):# version accumulative
    for x in range( len( terrain[0] ) ):
        for y in range( len( terrain ) ):
            if terrain[x][y]!=0:
                setTerrainAt( x+x_offset, y+y_offset, terrain[x][y] )
                setHeightAt2( x+x_offset, y+y_offset, hauteur[x][y] )
                setObjectAt( x+x_offset, y+y_offset, 0 ) # add a virtual object: not displayed, but used to forbid agent(s) to come here.


### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
            #SHAPE
# add squarre shape
carre = [
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
]
carreHauteur = [
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
]

# L shape
L = [
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
]
LHauteur = [
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
]
# I Shape
I = [
    [ 1, 1, 1, 1, 1 ],
    [ 0, 1, 1, 1, 0 ],
    [ 0, 0, 1, 0, 0 ],
    [ 0, 1, 1, 1, 0 ],
    [ 1, 1, 1, 1, 1 ],
]
IHauteur = [
    [ 1, 1, 1, 1, 1 ],
    [ 0, 1, 1, 1, 0 ],
    [ 0, 0, 1, 0, 0 ],
    [ 0, 1, 1, 1, 0 ],
    [ 1, 1, 1, 1, 1 ],
]
#Zshape
Z = [
    [ 1, 1, 1, 1, 1 ],
    [ 0, 0, 1, 1, 0 ],
    [ 0, 1, 1, 0, 0 ],
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 1, 1, 1 ],
]
ZHauteur = [
    [ 1, 1, 1, 1, 1 ],
    [ 0, 0, 1, 1, 0 ],
    [ 0, 1, 1, 0, 0 ],
    [ 1, 1, 0, 0, 0 ],
    [ 1, 1, 1, 1, 1 ],
]
#E-shape

E = [
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 0, 0 ],
    [ 1, 1, 1, 1, 0 ],
    [ 1, 1, 1, 0, 0 ],
    [ 1, 1, 1, 1, 1 ],
]
EHauteur = [
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 0, 0 ],
    [ 1, 1, 1, 1, 0 ],
    [ 1, 1, 1, 0, 0 ],
    [ 1, 1, 1, 1, 1 ],
]
# add another pyramid-shape building with a tree on top
building2TerrainMap = [
    [ 0, 1, 1, 1, 0 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 0, 1, 1, 1, 0 ]
]
building2HeightMap = [
    [ 0, 1, 1, 1, 0 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 1, 1, 1, 1, 1 ],
    [ 0, 1, 1, 1, 0 ]
]

patternmap =[(carre,carreHauteur),(L,LHauteur),(I,IHauteur),(Z,ZHauteur),(E,EHauteur),(building2TerrainMap,building2HeightMap)]

rotation =[[[0,0,0,0,1],
            [0,0,0,1,0],
            [0,0,1,0,0],
            [0,1,0,0,0],
            [1,0,0,0,0],],
            [[1,0,0,0,0],
            [0,1,0,0,0],
            [0,0,1,0,0],
            [0,0,0,1,0],
            [0,0,0,0,1],]]

#MULTIPLIE DES MATRIX UNIQUEMENT POUR MATRICE CARRE
def multMatrix(M1,M2):
    result=[[0 for i in range(len(M2))] for j in range(len(M2))]
    for i in range(len(M1)):
        for j in range(len(M2[0])):
            for k in range(len(M2)):
                result[i][j] += M1[i][k] * M2[k][j]
    return result
###########################################################################

def randCollePattern(offsetX,offsetY, listpattern) :
    patternTerrain,patternHauteur=listpattern[randint(0,len(listpattern)-1)] #on prend l'element et on defait le couple

    #opelem gauss colone
    randrotC=rotation[randint(0,1)] 
    patternTerrain,patternHauteur=multMatrix(patternTerrain,randrotC),multMatrix(patternHauteur,randrotC)

    #opelem gauss ligne
    randrotL=rotation[randint(0,1)] 
    patternTerrain,patternHauteur=multMatrix(randrotL,patternTerrain),multMatrix(randrotL,patternHauteur)

    #on colle le pattern sur la map
    setCoord2(offsetX, offsetY,patternTerrain,patternHauteur)
    return

def initWorld():
    global xAgent, yAgent

    #on prend un pattern au hasard et on colle au milieux de la map
    X=(worldHeight//2-1)
    Y=(worldWidth//2-1)
    for i in range(worldHeight//3): #c'est ici qu'on regle de ratio de terre
        #on repete l'operation factoriel taille de la map pour avoir une terre pleine
        #ile en forme de carre
        [randCollePattern(  (X+randint((-i) ,(i)))%(worldHeight-(5+3))+3 ,(Y+randint((-i) ,(i)))%(worldWidth-(5+3))+3 , patternmap) for y in range(2*i)] 
        #ile en forme d'etoile
        #[randCollePattern(  (X+i*[1,-1,0][randint(0,2)]+randint((-3),(3)))%(worldHeight-(5+3))+3 ,(Y+i*[1,-1,0][randint(0,2)]+randint((-3),(3)))%(worldWidth-(5+3))+3 , patternmap) for y in range(i)] 

    x_offset = 4
    y_offset = 13
    for x in range( len( building2TerrainMap[0] ) ):
        for y in range( len( building2TerrainMap ) ):
            setTerrainAt( x+x_offset, y+y_offset, building2TerrainMap[y][x] )
            setHeightAt( x+x_offset, y+y_offset, building2HeightMap[y][x] )
            setObjectAt( x+x_offset, y+y_offset, -1 ) # add a virtual object: not displayed, but used to forbid agent(s) to come here.
    setObjectAt( x_offset+3, y_offset+4, 7 )

    for i in range(Poisson.minFish):
        agentsInformation['agents'].append(Poisson(fishId))
    for i in range(Ours.minBear):
        agentsInformation['agents'].append(Ours(bearId))

    nbTrees =  math.ceil(CONCENTRATION*pourcentageArbre ) 
    #print("ARBRE:",nbTrees)
    for i in range(nbTrees):
        x = randint(0,getWorldWidth()-1)
        y = randint(0,getWorldHeight()-1)
        while getTerrainAt(x,y) != 1 and getObjectAt(x,y, 1) != 1:
            x = randint(0,getWorldWidth()-1)
            y = randint(0,getWorldHeight()-1)
        setObjectAt(x,y,treeId)
        treeList.append((x, y))
    """
    nbBurningTrees = 15
    for i in range(nbBurningTrees):
        x = randint(0,getWorldWidth()-1)
        y = randint(0,getWorldHeight()-1)
        while getTerrainAt(x,y) != 1 and getObjectAt(x,y, 1) != 1:
            x = randint(0,getWorldWidth()-1)
            y = randint(0,getWorldHeight()-1)
        setObjectAt(x, y,burningTreeId)
    """

    nbHoney = math.ceil(CONCENTRATION*pourcentageMiel)
    for i in range(nbHoney):
        x = randint(0,getWorldWidth()-1)
        y = randint(0,getWorldHeight()-1)
        while getTerrainAt(x,y) != 1 and getObjectAt(x,y, 1) != 1:
            x = randint(0,getWorldWidth()-1)
            y = randint(0,getWorldHeight()-1)
        setObjectAt(x,y,honeyId)
        honeyPos.append((x, y))

    
    

##

def stepWorld( it = 0 ):
    global xAgent, yAgent, xViewOffset, yViewOffset

    pygame.draw.rect(screen, (0,0,0), (0, 0, screenWidth, screenHeight), 0) # overkill - can be optimized. (most sprites are already "naturally" overwritten)
    

    for y in range(getViewHeight()):
        for x in range(getViewWidth()):
            # assume: north-is-upper-right

            xTile = ( xViewOffset + x + getWorldWidth() ) % getWorldWidth()
            yTile = ( yViewOffset + y + getWorldHeight() ) % getWorldHeight()

            heightNoise = -8 #en pixel (permet de reajuster le niveau de l'eau)

            if addNoise % 3 == 1: # mode1
                if terrainMap[yTile][xTile]==0:
                    # v1.
                    heightNoise = math.sin((it)/23+yTile) * math.sin((it)/7+xTile) * heightMultiplier/10 + math.cos((it)/17+yTile+xTile) * math.cos((it)/31+yTile) * heightMultiplier
                    heightNoise = math.sin((it)/199) * heightNoise
            elif addNoise % 3 == 2:
                if terrainMap[yTile][xTile]==0:
                    # v2.
                    heightNoise = math.sin((it)/13+yTile*19) * math.cos((it)/17+xTile*41) * heightMultiplier
                    heightNoise = math.sin((it)/199) * heightNoise


            height = getHeightAt( xTile , yTile ) * heightMultiplier + heightNoise

            xScreen = xScreenOffset + x * tileTotalWidth / 2 - y * tileTotalWidth / 2
            yScreen = yScreenOffset + y * tileVisibleHeight / 2 + x * tileVisibleHeight / 2 - height

            

            screen.blit( tileType[ getTerrainAt( xTile , yTile ) ] , (xScreen, yScreen)) # display terrain

            for level in range(objectMapLevels):
                if getObjectAt( xTile , yTile , level)  > 0: # object on terrain?
                    screen.blit( objectType[ getObjectAt( xTile , yTile, level) ] , (xScreen, yScreen - heightMultiplier*(level+1) ))

            if getAgentAt( xTile, yTile ) != 0: # agent on terrain?
                screen.blit( agentType[ getAgentAt( xTile, yTile ) ] , (xScreen, yScreen - heightMultiplier ))

    return

def stepAgents(it = 0):
    # move agent
    if it % (maxFps/10) == 0:
        shuffle(agentsInformation['agents']) # shuffle agents in in-place (i.e. agents is modified)
        
        for a in agentsInformation['agents']:   
            if a.type == fishId and random() < 0.5:
                a.moveToMate()
            else:
                if a.type == bearId:
                    a.manger-=1
                    
                    if a.manger <= 0:
                        a.moveToNearestFood()
                        #continue
                    
                    if a.manger > 0:
                        a.move3()
                        continue
                    
                a.move()
            #if random() < 0.08:
            a.reproduce()
    return
### ### ### ### ### ### ### #### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### FIRE ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### #### ### ### ### ### ### ### ### ###

#firstFire = False 
#xFire, yFire = None, None

def noMoreObject(obj, level = 1):
    boolean = True 
    for i in range(getWorldWidth()):
        for j in range(getWorldHeight()):
            if getObjectAt(i, j, level) == obj:
                boolean = False
    return boolean

"""
def spreadFire(x, y):
    treeNeighbors = []
    for i in [-1, 0, 1]:
        for j in [-1, 0, 1]:
            if i == 0 and j == 0:
                continue
            if getObjectAt(x+i, y+j, 1) in {1, 5}:#arbre caca ou normal
                setObjectAt(x+i, y+j, burningTreeId)
                treeNeighbors.append((x+i, y+j))
    return treeNeighbors

def neighborsFire(x, y, rayon = 1):
    treeNeighbors = []
    for i in range(-rayon, rayon+1):
        for j in range(-rayon, rayon+1):
            if i == 0 and j == 0: #cas où on tombe sur notre case actuelle, on saute !
                continue
            xNeighbor = (x + i + getWorldWidth()) % getWorldWidth()
            yNeighbor = (y + j + getWorldHeight()) % getWorldHeight()
            treeNeighbors.append((xNeighbor, yNeighbor))
    return treeNeighbors 
"""

def startFire():
    """
    x = randint(0,getWorldWidth()-1)
    y = randint(0,getWorldHeight()-1)
    while getTerrainAt(x,y) != grassId and getObjectAt(x,y,1) != treeId:
        x = randint(0,getWorldWidth()-1)
        y = randint(0,getWorldHeight()-1)
    """
    if len(treeList) > 0:
        shuffle(treeList)
        x,y=treeList[0]
        setObjectAt(x,y,noObjectId)
        setObjectAt(x,y,burningTreeId)
        treeList.remove((x, y))
        burningTreeList.append((x, y))
        return x, y 

def startFire2(x, y):
    setObjectAt(x,y,noObjectId)
    setObjectAt(x,y,burningTreeId)
    treeList.remove((x, y))
    burningTreeList.append((x, y))
    return x, y 

def spreadFire(rayon = 2):
    moore = {i for i in range(-rayon,rayon+1)}
    copyTree = copy.deepcopy(treeList)
    copyBTree = copy.deepcopy(burningTreeList)

    newBurningTreeList = []
    for i1, i2 in copyBTree:
        for j1, j2 in copyTree:
            if j1-i1 in moore and j2-i2 in moore :
                x,y=startFire2(j1, j2)
                copyTree.remove((x,y))
                newBurningTreeList.append((x, y))
    #on remplace tous les arbre qui brule par des arbre eteint.
    for x,y in copyBTree:
        setObjectAt(x,y,burnedTreeId)

    burningTreeList.clear()
    return newBurningTreeList
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### COMPTEUR ### ### ### ### ### ### ### ##
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###

def MajScore(font,it):
    a=getSameKind(bearId)
    b=getSameKind(fishId)
    c=len(treeList)
    ScOurs = font.render(f"Nb Ours : {a} / {Ours.maxBear}", True, (255, 255, 255))
    screen.blit(ScOurs, (0, 0))
    ScFish = font.render(f"Nb Poisson : {b} / {Poisson.maxFish}", True, (255, 255, 255))
    screen.blit(ScFish, (0, 20))
    ScArbre= font.render(f"Nb Arbre : {c} / {NBArbre}", True, (255, 255, 255))
    screen.blit(ScArbre,(0,40))
    csvappend(filename,[[it, a,b,c]])

def Fin(font):
    affiche = font.render(f"Game Over", True, (255, 255, 255))
    screen.blit(affiche, (((screenWidth-6*37)/2), 2*37))

def Pause():
    pause=True
    
    while pause==True:
        for event in pygame.event.get():
            #quitte la simu quand on veut
            if event.type == QUIT:
                pygame.quit()
                sys.exit()
            if event.type == KEYUP:
                #idem
                if event.key == K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                #barra space: pour dépause
                if event.key == K_SPACE:
                    pause=False



### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###

timestamp = datetime.datetime.now().timestamp()

displayWelcomeMessage()

initWorld()
NBArbre=len(treeList)
font = pygame.font.SysFont(None, 25)
font2= pygame.font.SysFont(None, 60)
print ("initWorld:",datetime.datetime.now().timestamp()-timestamp,"second(s)")
timeStampStart = timeStamp = datetime.datetime.now().timestamp()

it = itStamp = 0

userExit = False
Affichage=False
while userExit == False:
    if it != 0 and it % 100 == 0 and verboseFps:
        print ("[fps] ", ( it - itStamp ) / ( datetime.datetime.now().timestamp()-timeStamp ) )
        timeStamp = datetime.datetime.now().timestamp()
        itStamp = it

    #screen.blit(pygame.font.render(str(currentFps), True, (255,255,255)), (screenWidth-100, screenHeight-50))

    stepWorld(it)

    if treeList==[] and burningTreeList ==[]:#condition de game over
        Fin(font2)
    else:
        stepAgents(it)

    #if getSameKind(fishId) == 0:
    #setFire()
    if random() < (len(shitList) + len(shitTreeList)) / (100*len(treeList)+1):
        startFire()
    if(it%150==0):
        burningTreeList =spreadFire()

    ####################Key COMMAND######################
    # continuous stroke
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT] and not ( keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] ) and xViewOffset > 0:
        xViewOffset  = (xViewOffset - 1 + getWorldWidth() ) % getWorldWidth()
        if verbose:
            print("View at (",xViewOffset ,",",yViewOffset,")")
    elif keys[pygame.K_RIGHT] and not ( keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] ) and xViewOffset + viewWidth < getWorldWidth():
        xViewOffset = (xViewOffset + 1 ) % getWorldWidth()
        if verbose:
            print("View at (",xViewOffset ,",",yViewOffset,")")
    elif keys[pygame.K_DOWN] and not ( keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] ) and (yViewOffset + viewHeight < getWorldHeight()):
        yViewOffset = (yViewOffset + 1 )
        if verbose:
            print("View at (",xViewOffset,",",yViewOffset,")")
    elif keys[pygame.K_UP] and not ( keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] ) and yViewOffset > 0:
        yViewOffset = (yViewOffset - 1 + getWorldHeight() ) % getWorldHeight()
        if verbose:
            print("View at (",xViewOffset,",",yViewOffset,")")

    # single stroke
    for event in pygame.event.get():
        #condition d'arret
        if event.type == QUIT:
            pygame.quit()
            sys.exit()
        #si on relache le bouton
        if event.type == KEYUP:
            #echap: pour sortir du jeux
            if event.key == K_ESCAPE:
                userExit = True
            #barra space: pour pause
            elif event.key == K_SPACE:
                Pause()
            #Shit+n: pour changer les vagues
            elif event.key == pygame.K_n and pygame.key.get_mods() & pygame.KMOD_SHIFT:
                addNoise +=1
                print ("noise is",addNoise%3==0)
            #shift+a: pour mettre l'affichage
            elif pygame.key.get_mods() & pygame.KMOD_SHIFT and event.key == pygame.K_a:
                Affichage=not Affichage
            #s: prend des screenshots
            elif event.key == pygame.K_s:
                pygame.image.save(screen, "capture"+str(it)+".png")
            #v: pour verbose (afficher les details)
            elif event.key == pygame.K_v:
                verbose = not(verbose)
                print ("verbose is",verbose)
            #f: affiche les fps (toutes les 100 iteration)
            elif event.key == pygame.K_f:
                verboseFps = not(verboseFps)
                print ("verbose FPS is",verboseFps)
            #fleche: les direction de la camera
            elif event.key == pygame.K_LEFT and pygame.key.get_mods() & pygame.KMOD_SHIFT and xViewOffset > 0:
                xViewOffset  = (xViewOffset - 1 + getWorldWidth() ) % getWorldWidth()
                if verbose:
                    print("View at (",xViewOffset ,",",yViewOffset,")")
            elif event.key == pygame.K_RIGHT and pygame.key.get_mods() & pygame.KMOD_SHIFT and xViewOffset + viewWidth < getWorldWidth() :
                xViewOffsevt = (xViewOffset + 1 ) % getWorldWidth()
                if verbose:
                    print("View at (",xViewOffset ,",",yViewOffset,")")
            elif event.key == pygame.K_DOWN and pygame.key.get_mods() & pygame.KMOD_SHIFT and yViewOffset + viewHeight < getWorldHeight():
                yViewOffset = (yViewOffset + 1 + getWorldHeight()) % getWorldHeight() 
                if verbose:
                    print("View at (",xViewOffset,",",yViewOffset,")")
            elif event.key == pygame.K_UP and pygame.key.get_mods() & pygame.KMOD_SHIFT and yViewOffset > 0 :
                yViewOffset = (yViewOffset - 1 + getWorldHeight() ) % getWorldHeight()
                if verbose:
                    print("View at (",xViewOffset,",",yViewOffset,")")
            #SHIFT+o: aggrandi le nombre de case mais pas de zoom et/ou dezoom
            elif event.key == pygame.K_o and not( pygame.key.get_mods() & pygame.KMOD_SHIFT ) :
                if viewWidth > 1:
                    viewWidth = viewWidth - 1
                    viewHeight = viewHeight - 1
                if verbose:
                    print ("View surface is (",viewWidth,",",viewHeight,")")
            #o: retreci le nombre de case du monde!
            elif event.key == pygame.K_o and pygame.key.get_mods() & pygame.KMOD_SHIFT:
                if viewWidth < worldWidth :
                    viewWidth = viewWidth + 1
                    viewHeight = viewHeight + 1
                if verbose:
                    print ("View surface is (",viewWidth,",",viewHeight,")")
    ##################FIN KEY COMMAND#########################################
    if Affichage :
        MajScore(font, it)
    pygame.display.flip()
    
    fpsClock.tick(maxFps) # recommended: 30 fps

    it += 1
    

fps = it / ( datetime.datetime.now().timestamp()-timeStampStart )
print ("[Quit] (", fps,"frames per second )")

pygame.quit()
sys.exit()