# -*- coding: utf-8 -*-
"""
Created on Mon Dec 21 12:02:05 2026

@author: roman
"""

import math
import pygame
import arte

def osc(color, k = 0.62):
    return arte.sombrear(color, k)

def cla(color, k= 1.3):
    return arte.sombrear(color, k)

def elipse3d(s, rect, color):
    x, y, w, h = rect
    pygame.draw.ellipse(s, osc(color), (x, y, w, h))
    pygame.draw.ellipse(s, color, (x + 2, y + 1, max(2, w - 6), max(2, h - 6)))

def rect3d(s, rect, color, radio = 4):
    x, y, w, h = rect
    pygame.draw.rect(s, osc(color), (x, y, w, h), border_radius=radio)
    pygame.draw.rect(s, color, (x + 2, y + 2, max(2, w - 5), max(2, h - 5)), border_radius=radio)
    pygame.draw.rect(s, cla(color), (x + 3, y + 3, max(2, w - 10), 4), border_radius=2)
    
def poly3d(s, puntos, color):
    cx = sum(p[0] for p in puntos) / len(puntos)
    cy = sum(p[1] for p in puntos) / len(puntos)
    pygame.draw.polygon(s, osc(color), puntos)
    interior = [(cx + (px - cx) * 0.8 - 1, cy + (py - cy) * 0.8 - 1) for px, py in puntos]
    pygame.draw.polygon(s, color, interior)
    
def circulo3d(s, centro, r, color):
    x, y = centro
    pygame.draw.circle(s, osc(color), (int(x), int(y)), int(r))
    pygame.draw.circle(s, color, (int(x - r * 0.1), int(y - r * 0.1)), max(1, int(r * 0.82)))
    pygame.draw.circle(s, cla(color), (int(x - r * 0.3), int(y - r * 0.32)), max(1, int(r * 0.3)))
    
def ojo_brillante(s, centro, r, color):
    x, y = int(centro[0]), int(centro[1])
    pygame.draw.circle(s, osc(color, 0.4), (x, y), r + 2)
    pygame.draw.circle(s, color, (x,y), r)
    pygame.draw.circle(s, (255,255,255), (x - r // 3, y - r // 3), max(1, r // 3))
    