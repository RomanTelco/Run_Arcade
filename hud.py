# -*- coding: utf-8 -*-
"""
Created on Wed Nov 25 22:49:05 2026

@author: Neo-PC
"""

#Interfaz la pantalla de la interfaz
import math
import pygame
from config import *
import arte
from arte import sprite_cacheado, texto_contorno

_fuentes = {}
_paneles = {}
_estado = {'puntos': 0, 'pulso': 0}

def _fuente(tamaño):
    fuente = _fuentes.get(tamaño)
    if fuente is None:
        fuente = pygame.font.Font(None, tamaño)
        _fuentes[tamaño] = fuente
    return fuente

def _panel(pantalla, rect, borde = (100, 90, 170)):
    #Panel oscuro semitransparente
    clave = (rect.w, rect.h, borde)
    superficie = _paneles.get(clave)
    if superficie is None:
        superficie = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
        pygame.draw.rect(superficie, (10,6,24,190), (0,0,rect.w, rect.h), border_radius=10)
        pygame.draw.rect(superficie, (255,255,255,22), (5,5,rect.w - 10, 8), border_radius=4)
        pygame.draw.rect(superficie, tuple(borde) + (255,), (0,0,rect.w, rect.h), 3, border_radius=10)
        _paneles[clave] = superficie
    pantalla.blit(superficie, rect.topleft)
    
    
#Iconos 
def _dib_corazon(s, ox, oy, lleno):
    color = (235,50,70) if lleno else (62,48,84)
    pygame.draw.circle(s, color, (ox + 7, oy + 8), 7)
    pygame.draw.circle(s, color, (ox + 19, oy + 8), 7)
    pygame.draw.polygon(s, color, [(ox + 0, oy + 11), (ox + 26, oy + 11), (ox + 13, oy + 25)])
    if lleno:
        pygame.draw.circle(s, (255,170,180), (ox + 6, oy + 6), 3)

def _dib_blaster(s, ox, oy):
    pygame.draw.rect(s, (60,64,86), (ox + 8, oy + 14, 10, 12), border_radius=2)
    pygame.draw.rect(s, (98,106,132), (ox + 4, oy + 4, 28, 16), border_radius=4)
    pygame.draw.rect(s, (160,170,196), (ox + 5, oy + 4, 26, 4), border_radius=2)
    pygame.draw.rect(s, (140,150,175), (ox + 30, oy + 8, 12, 9), border_radius=2)
    pygame.draw.rect(s, (255,200,60), (ox + 40, oy + 7, 4, 11), border_radius=2)
    pygame.draw.circle(s, (90,240,255), (ox + 16, oy + 11), 3)
    
def _dib_misil_grande(s, ox, oy):
    pygame.draw.polygon(s, (210,50,50), [(ox + 26, oy + 0), (ox + 38, oy + 7), (ox + 26, oy + 14)])
    pygame.draw.rect(s, (190,190,205), (ox + 2, oy + 2, 26, 10), border_radius=3)
    pygame.draw.polygon(s, (210,50,50), [(ox + 2, oy + 0), (ox + 8, oy + 2), (ox + 8, oy + 12), (ox +2, oy + 14)])
    pygame.draw.rect(s, (255,255,255), (ox + 12, oy + 4, 8, 2))
    
def _dib_misil_mini(s, ox, oy, listo):
    cuerpo = (190, 190,205) if listo else (70, 64, 92)
    rojo = (215, 55, 55) if listo else (90,40,56)
    pygame.draw.rect(s, cuerpo, (ox + 2, oy + 1, 14, 8))
    pygame.draw.polygon(s, rojo, [(ox + 16, oy + 0), (ox + 22, oy + 5), (ox + 16, oy + 10)])
    pygame.draw.polygon(s, rojo, [(ox + 0, oy + 0), (ox + 5, oy + 1), (ox + 5, oy + 9), (ox + 0, oy + 10)])
    
def _dib_moneda(s, ox, oy):
    pygame.draw.circle(s, (255,215,0), (ox + 10, oy + 10), 10)
    pygame.draw.circle(s, (255,240,120), (ox + 10, oy + 10), 6)
    pygame.draw.rect(s, (220,160,0), (ox + 8, oy + 6, 4, 8))
    
def _icono(clave, ancho, alto, dibujar, margen = 6):
    return sprite_cacheado(clave, ancho, alto, dibujar, factor = 2, margen = margen)

def _blit_icono(pantalla, icono, x, y):
    sprite, ox, oy = icono
    pantalla.blit(sprite, (int(x) - ox, int(y) - oy))
    
def _dibujar_vidas(pantalla, jugador, t):
    rect = pygame.Rect(16, 8, 232, 66)
    _panel(pantalla, rect, (150,70,110))
    texto_contorno(pantalla, _fuente(22), "VIDAS", rect.x + 12, rect.y + 6, (255,200,215), (30,8,30), 1, False)
    #Con una sola vida el corazon parpadea
    parpadeo = jugador.vidas == 1 and (pygame.time.get_ticks() // 300) % 2 == 0
    for i in range(5):
        lleno = i < jugador.vidas and not parpadeo
        icono = _icono(('hud_corazon', lleno), 26, 26, lambda s, x, y, l = lleno: _dib_corazon(s, x, y, l))
        _blit_icono(pantalla, icono, rect.x + 12 + i * 42, rect.y + 30)

def _dibujar_puntos(pantalla, jugador):
    rect = pygame.Rect(Ventana_ancho - 16 - 280, 8, 280, 66)
    _panel(pantalla, rect, (150, 130, 50))
    texto_contorno(pantalla, _fuente(22), "PUNTOS", rect.x + 12, rect.y + 6, (255,230,150), (40,25,5), 1, False)
    #El numero parpadea en blanco cuando sube la puntuacion
    puntos = max(0, int(jugador.puntuacion))
    if puntos > _estado['puntos']:
        _estado['pulso'] = 14
    _estado['puntos'] = puntos
    if _estado['pulso'] > 0:
        _estado['pulso'] -=1
    
    color = (255,255,255) if _estado['pulso'] > 0 and _estado['pulso'] % 4 < 2 else (255,214,64)
    texto = f"{puntos:07d}"
    ancho = _fuente(52).size(texto)[0]
    texto_contorno(pantalla, _fuente(52), texto, rect.right - 14 - ancho, rect.y + 20, color, (70,35,10), 2, False)
    
def _dibujar_centro(pantalla, nivel, mundo, nivel_actual, t):
    rect = pygame.Rect(Ventana_ancho // 2 - 160, 8, 320, 66)
    _panel(pantalla, rect)
    
    #Nombre del nivel
    nombre = Niveles[nivel_actual]['Nombre']
    texto_contorno(pantalla, _fuente(22), nombre, rect.centerx, rect.y + 6, (200,220,255), (15,10,40), 1)
    
    #Tiempo (los ultimos 10 segundos parpadea)
    restante = int(nivel.tiempo_restante)
    color_tiempo = (255,255,255)
    if restante <= 10 and (t // 300) % 2 == 0:
        color_tiempo = (255,80,80)
    texto_contorno(pantalla, _fuente(32), f"{restante // 60:02d}:{restante % 60:02d}", rect.x + 14, rect.y + 30, color_tiempo, (20,10,30), 2, False)
    
    #Barra de progreso
    barra = pygame.Rect(rect.x + 112, rect.y + 38, 176, 14)
    pygame.draw.rect(pantalla, (36,28,66), barra)
    relleno = int(barra.w * max(0, min(100, mundo.progreso)) / 100)
    pygame.draw.rect(pantalla, (70,215,90), (barra.x, barra.y, relleno, barra.h))
    pygame.draw.rect(pantalla, (150,255,160), (barra.x, barra.y, relleno, 4))
    pygame.draw.rect(pantalla, (255,255,255), barra, 2)
    
    #Marcador del jugador y bandera de meta
    pygame.draw.circle(pantalla, (255,255,255), (barra.x + relleno, barra.centery), 6)
    pygame.draw.circle(pantalla, (225,52,62), (barra.x + relleno, barra.centery), 4)
    color_bandera = (255,70,70) if nivel.tiene_jefe else (255,214,64)
    pygame.draw.line(pantalla, (230,230,240), (barra.right + 8, barra.y - 8), (barra.right + 8, barra.bottom + 2), 2)
    pygame.draw.polygon(pantalla, color_bandera, [(barra.right + 8, barra.y - 8), (barra.right + 8, barra.y), (barra.right + 2, barra.y - 4)])
    
def _dibujar_armas(pantalla, jugador, t):
    rect = pygame.Rect(16, Ventana_alto - 112, 400, 100)
    _panel(pantalla, rect, (60,120,160))
    
    #Blaster
    _blit_icono(pantalla, _icono(('hud_blaster',), 46, 28, _dib_blaster), rect.x + 12, rect.y + 12)
    texto_contorno(pantalla, _fuente(20), "BLASTER (CLICK IZQ)", rect.x + 66, rect.y + 6, (200,255,255), (15,10,40), 1, False)   
    maximo = Balas['Maximo_Balas']
    pocas = jugador.balas <= 5
    color_bala = (255,214,64)
    if pocas:
        color_bala = (255,80,70) if (t//250) % 2 == 0 else (150,40,40) 
    ancho_seg = min(8, 240 // maximo)
    for i in range(maximo):
        x = rect.x + 66 + i * ancho_seg
        relleno = i < jugador.balas
        pygame.draw.rect(pantalla, color_bala if relleno else (40,32,70), (x, rect.y + 26, ancho_seg - 2, 14))
        if relleno:
            pygame.draw.rect(pantalla, (255,255,220), (x, rect.y + 26, ancho_seg - 2, 4)) 
    color_num = (255,90,80) if jugador.balas == 0 else (255,255,255)
    texto_contorno(pantalla, _fuente(32), f"{jugador.balas:02d}/{maximo}", rect.x + 66 + maximo * ancho_seg + 12, rect.y + 24, color_num, (20,10,30), 2, False)
    
    
    
    #Misiles
    _blit_icono(pantalla, _icono(('hud_misil_grande',), 38, 14, _dib_misil_grande), rect.x + 14, rect.y + 66)
    texto_contorno(pantalla, _fuente(20), "MISIL (CLICK DER)", rect.x + 66, rect.y + 50, (255,200,180), (40,10,10), 1, False)
    
    for i in range(jugador.max_misiles):
        listo = i < jugador.misiles
        icono = _icono(('hud_misil_mini', listo), 22, 10, lambda s, x, y, l = listo: _dib_misil_mini(s, x, y, l), 4)
        _blit_icono(pantalla, icono, rect.x + 66 + i * 25, rect.y + 68)
        
    #Barra de enfriamiento
    if jugador.tiempo_entre_misil > 0:
        proporcion = 1 - jugador.tiempo_entre_misil / 40
        pygame.draw.rect(pantalla, (40, 32, 70), (rect.x + 66, rect.y + 86, 246, 4))
        pygame.draw.rect(pantalla, (255, 150, 60), (rect.x + 66, rect.y + 86, int(246 * proporcion), 4))
        
    color_misil = (255,90,80) if jugador.misiles == 0 else (255,255,255)
    texto_contorno(pantalla, _fuente(32), f"x{jugador.misiles}", rect.x + 66 + 10 * 25 + 8, rect.y + 62, color_misil, (20,10,30), 2, False)
    
def _dibujar_monedas(pantalla, jugador):
    rect = pygame.Rect(Ventana_ancho - 16 - 230, Ventana_alto - 62, 230, 50)
    _panel(pantalla, rect, (150, 130, 50))
    _blit_icono(pantalla, _icono(('hud_moneda',), 20, 20, _dib_moneda), rect.x + 12, rect.y + 15)
    texto_contorno(pantalla, _fuente(32), f"x{jugador.monedas}", rect.x + 40, rect.y + 14, (255,230,120), (50,30,0), 2, False)
    #5 monedas = 1 bala
    texto_contorno(pantalla, _fuente(18), "SIGUIENTE BALA", rect.x + 118, rect.y + 5, (190,190,220), (15,10,40), 1, False)
    for i in range(5):
        pygame.draw.circle(pantalla, (255,215,0) if i < jugador.monedas % 5 else (50,40,80), (rect.x + 126 + i * 20, rect.y + 34), 6)
        pygame.draw.circle(pantalla, (255,255,255), (rect.x + 126 + i * 20, rect.y + 34), 6, 1)

def dibujar_hud(pantalla, jugador, nivel, mundo, nivel_actual):
    t = pygame.time.get_ticks()
    _dibujar_vidas(pantalla, jugador, t)
    _dibujar_puntos(pantalla, jugador)
    _dibujar_centro(pantalla, nivel, mundo, nivel_actual, t)
    _dibujar_armas(pantalla, jugador, t)
    _dibujar_monedas(pantalla, jugador)
        
    
    
    
    
    
    