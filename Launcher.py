import sys
import datetime
from random import *
import math
import time
import copy

import pygame
from pygame.locals import *
pygame.init()

def debut():
    LscreenWidth =440
    LscreenHeight=440
    pygame.key.set_repeat(5, 5)
    fpsClock = pygame.time.Clock()
    screen = pygame.display.set_mode((LscreenWidth, LscreenHeight+40), DOUBLEBUF)

    #load and resize of images
    nyan = [pygame.image.load("nyanp/frame_0_delay-0.1s.png"), pygame.image.load("nyanp/frame_1_delay-0.1s.png"),
            pygame.image.load("nyanp/frame_2_delay-0.1s.png"), pygame.image.load("nyanp/frame_3_delay-0.1s.png"),
            pygame.image.load("nyanp/frame_4_delay-0.1s.png"), pygame.image.load("nyanp/frame_5_delay-0.1s.png"),
            pygame.image.load("nyanp/frame_6_delay-0.1s.png"), pygame.image.load("nyanp/frame_7_delay-0.1s.png"),
            pygame.image.load("nyanp/frame_8_delay-0.1s.png")]
    for i in range(len(nyan)):
        nyan[i]=pygame.transform.scale(nyan[i], (LscreenWidth, LscreenWidth))

    #Font
    Lfont = pygame.font.SysFont(None, 20)

    pygame.display.set_caption('Launcher Echo-System')
    LUserExit = False
    current_frame = 0
    while not LUserExit:
        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                sys.exit()

            elif event.type == KEYUP:
                if event.key == K_SPACE:
                    LUserExit = True
                if event.key == K_ESCAPE:
                    pygame.quit()
                    sys.exit(1)

        screen.fill((51, 0, 104)) 
        screen.blit(nyan[current_frame% len(nyan)], (0, 0))  
        current_frame +=1
        pos_text = Lfont.render("Appuyer sur     ESAPCE    pour lancer l'ile", True, (255, 255, 255))
        screen.blit(pos_text, (55, LscreenHeight)) 
        pygame.display.flip()
        pygame.time.wait(100)

        
debut()
pygame.quit()
sys.exit()
