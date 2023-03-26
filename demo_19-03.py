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
#from Agent import *

import pygame
from pygame.locals import *

###

versionTag = "2023-03-19_3h03"

### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###

# display screen dimensions
screenWidth = 930 #930
screenHeight = 640 #640

# world dimensions (ie. nb of cells in total)
worldWidth = 32*1
worldHeight = 32*1

# concentration de map pour un multiple de 32
# après avoir fait un echantillonage, on obtient une equation du type ax = y 
# avec x la taille de la map, a le coef directeur et y la concentration
CONCENTRATION = 1559/(32**2 * 2)*worldWidth*worldHeight
pourcentageArbre = 0.2

# set surface of displayed tiles (ie. nb of cells that are rendered) -- must be superior to worldWidth and worldHeight
viewWidth = 32 #32
viewHeight = 32 #32

scaleMultiplier = 0.25 # re-scaling of loaded images

objectMapLevels = 8 # number of levels for the objectMap. This determines how many objects you can pile upon one another.

def parameterInit():
    # display screen dimensions
    screenWidth = int(input("Display of screen's width : ")) #930
    screenHeight = int(input("Display of screen's height : ")) #640

    # world dimensions (ie. nb of cells in total)
    worldWidth = int(input("World's width : "))
    worldHeight = int(input("World's heigth : "))

    # set surface of displayed tiles (ie. nb of cells that are rendered) -- must be superior to worldWidth and worldHeight
    viewWidth = int(input("View of world's width : ")) #32
    viewHeight = int(input("View of world's height")) #32

    scaleMultiplier = int(input("Zoom : ")) # re-scaling of loaded images

    objectMapLevels = int(input("Donner la hauteur maximale : ")) # number of levels for the objectMap. This determines how many objects you can pile upon one another.


# set scope of displayed tiles
xViewOffset = 0
yViewOffset = 0

addNoise = 0

maxFps = 30 # set up maximum number of frames-per-second

verbose = False # display message in console on/off
verboseFps = False # display FPS every once in a while



### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###


pygame.init()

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
    loadImage('assets/basic111x128/platformerTile_48_ret.png'), # grass
    loadImage('assets/basic111x128/platformerTile_33.png'), # brick
    loadImage('assets/basic111x128/abstractTile_12.png'), # blue grass (?)
    loadImage('assets/basic111x128/abstractTile_09.png'), # grey brock
    loadImage('assets/basic111x128/platformerTile_04.png'), #sand
]

objectType = [
    None, # default -- never drawn
    loadImage('assets/basic111x128/tree_small_NW_ret.png'), # normal tree
    loadImage('assets/basic111x128/blockHuge_N_ret.png'), # construction block
    loadImage('assets/basic111x128/tree_small_NW_ret_red.png') # burning tree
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
invaderId = 1
fishId = 2
bearId = 3
blockId = 2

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
agents = {
    'fish' : [], #Liste de tous les agents poisson
    'bear' : [], #Liste de tous les agents ours
    'fish_positions' : {}, #dico pos de tous agents fish
    'bear_positions' : {},  #dico pos de tous agents ours
    'fish_pheromones' : [x[:] for x in [[0] * worldWidth] * worldHeight]
    #'bear_pheromones' : [x[:] for x in [[0] * worldWidth] * worldHeight]
}



### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###


def displayWelcomeMessage():

    print ("")
    print ("=-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-= =-=")
    print ("=-=  World of Isotiles                          =-=")
    print ("=-=                                             =-=")
    print ("=-=  nicolas.bredeche(at)sorbonne-universite.fr =-=")
    print ("=-=  licence CC:BY:SA                           =-=")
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
    return agents['fish_pheromones'][x][y]

def setFishPheromonesAt(x, y, ph):
    agents['fish_pheromones'][x][y] += ph 

def getMooreNeighborhood(x, y):
    neighborhood = {}
    for i in [-1, 0, 1]:
        for j in [-1, 0, 1]:
            if i != 0 and j != 0:
                neighborhood.update({getFishPheromones(i, j) : (x + i, y + j)})
    return neighborhood

### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### Agents
###
###

class BasicAgent:
    compte = 0
    def __init__(self,imageId):
        self.type = imageId
        BasicAgent.compte = BasicAgent.compte + 1
        self.id = BasicAgent.compte
        self.reset()
        return

    def reset(self):

        self.x = randint(0,getWorldWidth()-1)
        self.y = randint(0,getWorldWidth()-1)

        while getTerrainAt(self.x,self.y) != 0 or getObjectAt(self.x,self.y) != 0 or getAgentAt(self.x,self.y) != 0:
            self.x = randint(0,getWorldWidth()-1)
            self.y = randint(0,getWorldHeight()-1)
        setAgentAt(self.x,self.y,self.type)
        return

    """
    def __init__(self,imageId,x=-1,y=-1, terre = False):
        self.type = imageId
        if (x==-1 and y==-1):
            self.reset()
        else :
            self.reset2(terre)
            

    def reset(self):
        self.x = randint(0,getWorldWidth()-1)
        self.y = randint(0,getWorldWidth()-1)
        while getTerrainAt(self.x,self.y) != 0 or getObjectAt(self.x,self.y) != 0 or getAgentAt(self.x,self.y) != 0:
            self.x = randint(0,getWorldWidth()-1)
            self.y = randint(0,getWorldHeight()-1)
        setAgentAt(self.x,self.y,self.type)
        return

    def reset2(self, terre):
        x = self.x
        y = self.y
        liste = shuffle([(x+1,y-1),(x+1,y),(x+1,y+1),(x,y-1),(x,y+1),(x-1,y-1),(x-1,y),(x-1,y+1)])
        for t in liste:
            xi, yi = t 
            if terrainMap[xi][yi]==0 or ( terre == True  and terrainMap[xi][yi]==1) :
                setAgentAt(xi, yi, self.type)
                break
        return
    """
    def move(self):
        pass 

    def move2(self):
        pass

    def getPosition(self):
        return (self.x,self.y)

    def getType(self):
        return self.type
    
    def reproduce(self, proliferation, id):
        posX, posY = self.getPosition()
        reproduction = False 
        #voisinage demoore
        if(self.type == id):
            for i in agents:
                if posX + 1 == i.x and posY - 1 == i.y and i.type == id:
                    reproduction = True
                elif posX + 1 == i.x and posY == i.y and i.type == id:
                    reproduction = True
                elif posX + 1 == i.x and posY + 1 == i.y and i.type == id:
                    reproduction = True 
                elif posX == i.x and posY - 1 == i.y and i.type == id:
                    reproduction = True
                elif posX == i.x and posY + 1 == i.y and i.type == id:
                    reproduction = True 
                elif posX - 1 == i.x and posY - 1 == i.y and i.type == id:
                    reproduction = True
                elif posX - 1 == i.x and posY == i.y and i.type == id:
                    reproduction = True 
                elif posX - 1 == i.x and posY + 1 == i.y and i.type == id:
                    reproduction = True 
            if random() < proliferation:
                if id==2: #fish
                    agents.append(Poisson(posX,posY))
                elif id==3:#ours
                    agents.append(Ours(posX,posY))

    
class Poisson(BasicAgent):
    fishEnergy = 5
    def __init__(self, x = -1, y = -1, imageId = 2):
        #BasicAgent.__init__(self, imageId, x, y, False)
        BasicAgent.__init__(self, imageId)
        fishEnergy = Poisson.fishEnergy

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
        
        
            
        if getObjectAt(xNew,yNew) == 0 and getAgentAt(xNew,yNew) != fishId: # dont move if collide with object (note that negative values means cell cannot be walked on)
            setAgentAt(self.x,self.y,noAgentId)
            self.x = xNew
            self.y = yNew
            setAgentAt(self.x,self.y,self.type)
            agents['fish_positions'].update({self.id : (self.x, self.y)})
            setFishPheromonesAt(self.x, self.y, 1)
        if verbose == True:
            print ("agent of type ",str(self.type),"located at (",self.x,",",self.y,")")
        return

    def move2(self,xNew,yNew):
        success = False
        if getObjectAt( (self.x+xNew+worldWidth)%worldWidth , (self.y+yNew+worldHeight)%worldHeight ) == 0 and getAgentAt(self.x,self.y) != 0: 
            setAgentAt( self.x, self.y, noAgentId)
            self.x = ( self.x + xNew + worldWidth ) % worldWidth
            self.y = ( self.y + yNew + worldHeight ) % worldHeight
            setAgentAt( self.x, self.y, self.type)
            agents['fish_positions'].update({self.id : (self.x, self.y)})
            setFishPheromonesAt(self.x, self.y, 1)
            success = True
        if verbose == True:
            if success == False:
                print ("agent of type ",str(self.type)," cannot move.")
            else:
                print ("agent of type ",str(self.type)," moved to (",self.x,",",self.y,")")
        return
    
    def moveToMate(self):
        buffer = getMooreNeighborhood(self.x, self.y)
        max_pheromones = max(buffer.keys())
        xNew, yNew = buffer[max_pheromones]
        disparait=True

        if (xNew>getWorldWidth() or xNew<0 or yNew>getWorldHeight() or yNew<0) and random() < (0.3):#ajouter a la proba le nombre de phero dans la map diviser 1000
            disparait=False

        xNew = (xNew + getWorldWidth()) % getWorldWidth()
        yNew = (yNew + getWorldHeight()) % getWorldHeight()
        if not disparait:
            if getObjectAt(xNew,yNew) == 0 and getTerrainAt(xNew,yNew) != 1 and getAgentAt(xNew,yNew) != fishId: # bouge si pas d'objet, ni de terre, ni d'autres agents
                setAgentAt(self.x,self.y,noAgentId)
                self.x = xNew
                self.y = yNew
                setAgentAt(self.x,self.y,self.type)
                agents['fish_positions'].update({self.id : (self.x, self.y)})
                setFishPheromonesAt(self.x, self.y, 1)
            
            if verbose == True:
                print ("agent of type ",str(self.type),"located at (",self.x,",",self.y,")")
        else :
            pass #faire fonction de disparition 
        return

    def reproduce(self):  
        for key, value in agents['fish_positions'].items():
            for p in [-1, 0, 1]:
                for q in [-1, 0, 1]:
                    if key != self.id:
                        if (self.x + p, self.y + q) == value:
                            if self.fishEnergy > 0:
                                newFish = Poisson(fishId)
                                agents['fish'].append(newFish)
                                agents['fish_positions'].update({newFish.id : (newFish.x, newFish.y)})
                                self.fishEnergy = self.fishEnergy // 5
                                if verbose == True:
                                    print ("agent of type ",str(self.type),"reproduced at (",self.x,",",self.y,")")
                                return

    
    

class Ours(BasicAgent):
    def __init__(self, x=-1, y=-1 ,imageId = 3):
    #def __init__(self, imageId = 3):
        #BasicAgent.__init__(self, imageId, x, y, True)
        BasicAgent.__init__(self, imageId)
        #move2(getWorldWidth() // 2, getWorldHeight() // 2)
        """
        here's the problem with rendering 
        if we forcefully set bear agents on those
        positions they will pop around and 
        won't be properly refreshed on the screen.
        like maybe they are first set at elsewhere
        and since we're forcelly setting them 
        at the center of the map 
        other loaded image will just freeze
        """
        #self.x = x
        #self.y = y
    
    def move(self):
        xNew = self.x
        yNew = self.y
        if random() < 0.5:
            xNew = ( self.x + [-1,+1][randint(0,1)] + getWorldWidth() ) % getWorldWidth()
        else:
            yNew = ( self.y + [-1,+1][randint(0,1)] + getWorldHeight() ) % getWorldHeight()
        if getObjectAt(xNew,yNew) == 0: # dont move if collide with object (note that negative values means cell cannot be walked on)
            setAgentAt(self.x,self.y,noAgentId)
            self.x = xNew
            self.y = yNew
            setAgentAt(self.x,self.y,self.type)
            agents['bear_positions'].update({self.id : (self.x, self.y)})
        if verbose == True:
            print ("agent of type ",str(self.type),"located at (",self.x,",",self.y,")")
        return
    

    def move2(self,xNew,yNew):
        success = False
        if getObjectAt( (self.x+xNew+worldWidth)%worldWidth , (self.y+yNew+worldHeight)%worldHeight ) == 0: # dont move if collide with object (note that negative values means cell cannot be walked on)
            setAgentAt( self.x, self.y, noAgentId)
            self.x = ( self.x + xNew + worldWidth ) % worldWidth
            self.y = ( self.y + yNew + worldHeight ) % worldHeight
            setAgentAt( self.x, self.y, self.type)
            agents['bear_positions'].update({self.id : (self.x, self.y)})
            success = True
        if verbose == True:
            if success == False:
                print ("agent of type ",str(self.type)," cannot move.")
            else:
                print ("agent of type ",str(self.type)," moved to (",self.x,",",self.y,")")
        return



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
    setObjectAt( x_offset+3, y_offset+4, treeId )

    
    

    #ARCH
    """
    for c in [(20,2),(30,2),(30,12),(20,12)]:
        for level in range(0,objectMapLevels):
            setObjectAt(c[0],c[1],blockId,level)
    
    for i in range(9):
        setObjectAt(21+i,2,blockId,objectMapLevels-1)
        setObjectAt(21+i,12,blockId,objectMapLevels-1)
        setObjectAt(20,3+i,blockId,objectMapLevels-1)
        setObjectAt(30,3+i,blockId,objectMapLevels-1)
    """
    """
    xAgent = yAgent = 0
    while getTerrainAt(xAgent,yAgent) != 0:
        xAgent = randint(0,getWorldWidth()-1)
        yAgent = randint(0,getWorldHeight()-1)
    setAgentAt(xAgent,yAgent,invaderId)
    """

    for i in range(5):
        newFish = Poisson(fishId)
        agents['fish'].append(newFish)
        agents['fish_positions'].update({newFish.id : (newFish.x, newFish.y)})
        newBear = Ours(getWorldWidth() // 2, getWorldHeight() // 2,bearId)
        agents['bear'].append(newBear)
        agents['bear_positions'].update({newBear.id : (newBear.x, newBear.y)})
        #agents.append(Ours(bearId))

    nbTrees =  math.ceil(CONCENTRATION*pourcentageArbre ) 
    #print("ARBRE:",nbTrees)
    for i in range(nbTrees):
        x = randint(0,getWorldWidth()-1)
        y = randint(0,getWorldHeight()-1)
        while getTerrainAt(x,y) != 1 and getObjectAt(x,y, 1) != 1:
            x = randint(0,getWorldWidth()-1)
            y = randint(0,getWorldHeight()-1)
        setObjectAt(x,y,treeId)

    
    nbBurningTrees = 15
    for i in range(nbBurningTrees):
        x = randint(0,getWorldWidth()-1)
        y = randint(0,getWorldHeight()-1)
        while getTerrainAt(x,y) != 1 and getObjectAt(x,y, 1) != 1:
            x = randint(0,getWorldWidth()-1)
            y = randint(0,getWorldHeight()-1)
        setObjectAt(x, y,burningTreeId)
    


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
                
                           

    """
    # move agent
    if it % (maxFps/10) == 0:
        xAgentNew = xAgent
        yAgentNew = yAgent
        if random() < 0.5:
            xAgentNew = ( xAgent + [-1,+1][randint(0,1)] + getWorldWidth() ) % getWorldWidth()
        else:
            yAgentNew = ( yAgent + [-1,+1][randint(0,1)] + getWorldHeight() ) % getWorldHeight()
        if getObjectAt(xAgentNew,yAgentNew) == 0: # dont move if collide with object (note that negative values means cell cannot be walked on)
            setAgentAt(xAgent,yAgent,noAgentId)
            xAgent = xAgentNew
            yAgent = yAgentNew
            setAgentAt(xAgent,yAgent,fishId)
        if verbose == True:
           print (it,": agent(",xAgent,",",yAgent,")")
    """
    return


def stepAgents(it = 0):
    # move agent
    if it % (maxFps/10) == 0:
        shuffle(agents['bear'])
        
        for a in agents['bear']:   # shuffle agents in in-place (i.e. agents is modified)
            a.move()
        
        shuffle(agents['fish'])
        for a in agents['fish']:
            if random() > 0.5:
                a.moveToMate()
            else:
                a.move()
            if random() < 0.01:
                a.reproduce()

    return

### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###
### ### ### ### ### ### ### ### ### ### ### ### ### ### ### ###

timestamp = datetime.datetime.now().timestamp()

displayWelcomeMessage()

initWorld()

print ("initWorld:",datetime.datetime.now().timestamp()-timestamp,"second(s)")
timeStampStart = timeStamp = datetime.datetime.now().timestamp()

it = itStamp = 0

userExit = False

while userExit == False:
    if it != 0 and it % 100 == 0 and verboseFps:
        print ("[fps] ", ( it - itStamp ) / ( datetime.datetime.now().timestamp()-timeStamp ) )
        timeStamp = datetime.datetime.now().timestamp()
        itStamp = it

    #screen.blit(pygame.font.render(str(currentFps), True, (255,255,255)), (screenWidth-100, screenHeight-50))

    stepWorld(it)
    stepAgents(it)

    #print(agents['bear_positions'])
    #print(agents['bear'])
    #print(agents['fish_pheromones'])

    """
    nbLand = 0
    for x in range( len( terrainMap[0] ) ):
        for y in range( len( terrainMap ) ):
            if terrainMap[x][y] == 1:
                nbLand = nbLand + 1
    print("#################################################")
    print("Concentration :", nbLand/worldWidth*worldHeight)
    """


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
            #Shit+n: pour changer les vagues
            elif event.key == pygame.K_n and pygame.key.get_mods() & pygame.KMOD_SHIFT:
                addNoise +=1
                print ("noise is",addNoise%3==0) # easter-egg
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
                xViewOffset = (xViewOffset + 1 ) % getWorldWidth()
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
    pygame.display.flip()
    
    fpsClock.tick(maxFps) # recommended: 30 fps

    it += 1
    

fps = it / ( datetime.datetime.now().timestamp()-timeStampStart )
print ("[Quit] (", fps,"frames per second )")

pygame.quit()
sys.exit()
