# -*- coding: utf-8 -*-
"""
Created on Thu Dec  3 23:30:10 2026

@author: Neo-PC
"""

#Remasterizacion de los niveles
import math
import random
import pygame
from config import *
import arte

W = Ventana_ancho
H = Ventana_alto
SUELO = H - 150
ANCHO_PROPS = 1800

#Utilidades
def _conv(superficie):
    if pygame.display.get_surface() is not None:
        return superficie.convert_alpha()
    return superficie

def _mezclar(a, b, t):
    return (int(a[0] + (b[0] - a[0]) * t), int(a[1] + (b[1] - a[1]) * t), int(a[2] + (b[2] - a[2]) * t))

def _gradiente(paradas):
    #Cielo en degradado vertical
    superficie = pygame.Surface((W,H))
    for y in range(H):
        k = y / H
        color = paradas[-1][1]
        for i in range(len(paradas) - 1):
            p0, c0 = paradas[i]
            p1, c1 = paradas[i + 1]
            if k <= p1:
                t = 0.0 if p1 == p0 else max(0.0, min(1.0, (k-p0) / (p1 - p0)))
                color = _mezclar(c0, c1, t)
                break
        pygame.draw.line(superficie, color, (0, y), (W, y))
    return superficie

def _cresta(ancho, base, ondas, semilla, pico = False):
    #Lineas de montaña
    rng = random.Random(semilla)
    fases = [rng.uniform(0, 6.283) for _ in ondas]
    puntos = []
    for x in range(0, ancho + 1, 12):
        y = base
        for (amplitud, k), fase in zip(ondas, fases):
            if pico:
                v = 1 - abs(math.sin(math.pi * k * x / ancho + fase))
            else:
                v = 0.5 + 0.5 * math.sin(2 * math.pi * k * x / ancho + fase)
            y -= amplitud * v
        puntos.append((x, y))
    return puntos

def _capa_montañas(alto, base, ondas, color, semilla, pico = False, nieve = None, umbral = None):
    superficie = pygame.Surface((W, alto), pygame.SRCALPHA)
    puntos = _cresta(W, base, ondas, semilla, pico)
    pygame.draw.polygon(superficie, color, puntos + [(W, alto), (0, alto)])
    
    #Cumbres nevadas
    if nieve is not None and umbral is not None:
        for(x0, y0), (x1, y1) in zip(puntos, puntos[1:]):
            if y0 < umbral and y1 < umbral:
                pygame.draw.polygon(superficie, nieve, [(x0, y0), (x1, y1), (x1, y1 + 10 + 8 * abs(math.sin(x1 * 0.3))), (x0, y0 + 10 + 8 * abs(math.sin(x0 * 0.3)))])
    return _conv(superficie), puntos

def _sprite_nube(tam, color, sombra):
    ancho = int(tam*4.2)
    alto = int(tam*2.4)
    superficie = pygame.Surface((ancho,alto), pygame.SRCALPHA)
    circulos = ((0.7, 1.5, 0.6), (1.4, 1.2, 0.9), (2.2, 1.0, 1.0), (3.0, 1.25, 0.8), (3.5, 1.55, 0.5))
    for cx, cy, r in circulos:
        pygame.draw.circle(superficie, sombra, (int(cx * tam), int(cy * tam + tam * 0.14)), int(r * tam))
    for cx, cy, r in circulos:
        pygame.draw.circle(superficie, color, (int(cx * tam), int(cy * tam)), int(r * tam))
    return _conv(superficie)

def _blit_capa(pantalla, capa):
    ancho = capa['ancho']
    x0 = int(capa['off']) % ancho
    pantalla.blit(capa['surf'], (x0 - ancho, capa['y']))
    pantalla.blit(capa['surf'], (x0, capa['y']))
    
def _pino(s, x, base, h, color, claro = None):
    pygame.draw.rect(s, arte.sombrear(color, 0.6), (int(x - 3), int(base - h * 0.14), 6, int(h * 0.14) + 1))
    ancho = h * 0.5
    for i in range(4):
        top = base - h + i * h * 0.2
        w = ancho * (0.45 + 0.18 * i)
        pygame.draw.polygon(s, color, [(x, top), (x - w / 2, top + h * 0.34), (x + w / 2, top + h * 0.34)])
        if claro is not None:
            pygame.draw.polygon(s, claro, [(x, top), (x - w / 2, top + h * 0.34), (x - w * 0.1, top + h * 0.34)])

def _roble(s, x, base, h, color, claro):
    pygame.draw.rect(s, (70,48,32), (int(x - h * 0.05), int(base - h * 0.5), int(h * 0.1), int(h * 0.5)))
    for dx, dy, r in ((0, -0.68, 0.3), (-0.2, -0.5, 0.22), (0.2, -0.5, 0.22), (0.0, -0.9, 0.2)):
        pygame.draw.circle(s, color, (int(x + dx * h), int(base + dy * h)), int(r * h))
    pygame.draw.circle(s, claro, (int(x - 0.1 * h), int(base - 0.78 * h)), int(h * 0.12))
    
def _arbol_muerto(s, x, base, h, color):
    def rama(x0, y0, x1, y1, grosor, nivel):
        pygame.draw.line(s, color, (x0, y0), (x1, y1), max(1, grosor))
        if nivel > 0:
            largo = math.hypot(x1 - x0, y1 - y0) * 0.72
            ang = math.atan2(y1 - y0, x1 - x0)
            for giro in (-0.6, 0.55):
                a = ang + giro
                rama(x1, y1, x1 + math.cos(a) * largo, y1 + math.sin(a) * largo, grosor - 2, nivel - 1)
    rama(x, base, x + h * 0.06, base - h * 0.45, 9, 3)

def _capa_bosque(alto, n, hmin, hmax, color, claro, semilla, tipo = 'pino'):
    superficie = pygame.Surface((W, alto), pygame.SRCALPHA)
    rng = random.Random(semilla)
    for i in range(n):
        x = (i + rng.uniform(0.1, 0.9)) * W / n
        h = rng.uniform(hmin, hmax)
        for dx in (-W, 0, W):
            if tipo == 'pino':
                _pino(superficie, x + dx, alto, h, color, claro)
            elif tipo == 'roble':
                _roble(superficie, x + dx, alto, h, color, claro)
            else:
                _arbol_muerto(superficie, x + dx, alto, h, color)
    return _conv(superficie)

def _capa_niebla(alto, color, semilla):
    superficie = pygame.Surface((W,alto), pygame.SRCALPHA)
    rng = random.Random(semilla)
    for _ in range(14):
        x = rng.uniform(0, W)
        y = rng.uniform(alto * 0.3, alto * 0.8)
        ancho = rng.uniform(260, 460)
        for dx in (-W, 0, W):
            pygame.draw.ellipse(superficie, color, (int(x + dx - ancho / 2), int(y - 24), int(ancho), 48))
    return _conv(superficie)

def _p_arbusto(s, x, y, r, color, claro):
    oscuro = arte.sombrear(color, 0.7)
    partes = ((0, -0.7, 1.0), (-0.9, -0.4, 0.8), (0.9, - 0.4, 0.8))
    for dx, dy, rr in partes:
        pygame.draw.circle(s, oscuro, (int(x + dx * r), int(y + dy * r + 3)), int(rr * r))
    for dx, dy, rr in partes:
        pygame.draw.circle(s, color, (int(x + dx * r), int(y + dy * r)), int(rr * r))
    pygame.draw.circle(s, claro, (int(x - 0.3 *r), int(y - r)), max(2, int(r * 0.35)))

def _p_flor(s, x, y, h, color):
    pygame.draw.line(s, (50,140,60), (x, y), (x, y - h), 2)
    for k in range(5):
        a = k * 1.2566
        pygame.draw.circle(s, color, (int(x + math.cos(a) * 4), int(y - h + math.sin(a) * 4)), 3)
    pygame.draw.circle(s, (255,200,40), (int(x), int(y - h)), 2)
    
def _p_roca(s, x, y, r, color, claro):
    pygame.draw.polygon(s, color, [(x - r, y), (x - r * 0.7, y - r * 0.7), (x - r * 0.1, y - r), (x + r * 0.7, y - r * 0.6), (x + r, y)])
    pygame.draw.polygon(s, claro, [(x - r * 0.7, y - r * 0.7), (x - r * 0.1, y - r), (x, y - r * 0.5)])

def _p_seta(s, x, y, r):
    pygame.draw.rect(s, (235,225,200), (int(x - r * 0.22), int(y - r * 0.9), int(r * 0.44), int(r * 0.9)))
    pygame.draw.ellipse(s, (210,50,50), (int(x - r * 0.9), int(y - r * 1.5), int(r * 1.8), int(r * 1.1)))
    for dx, dy in ((-0.4, -1.2), (0.1, -1.35), (0.45, -1.1)):
        pygame.draw.circle(s, (255,255,255), (int(x + dx * r), int(y + dy * r)), max(2, int(r * 0.13)))

def _p_cristal(s, x, y, h, color, claro):
    w = h * 0.28
    pygame.draw.polygon(s, color, [(x - w, y), (x - w * 0.8, y - h * 0.7), (x, y - h), (x + w * 0.8, y - h * 0.7), (x + w, y)])
    pygame.draw.polygon(s, claro, [(x - w, y), (x - w * 0.8, y - h * 0.7), (x, y-h), (x,y)])

def _p_lapida(s, x, y, h):
    gris = (110,106,130)
    pygame.draw.rect(s, gris, (int(x - h * 0.3), int(y - h * 0.8), int(h * 0.6), int(h * 0.8)))
    pygame.draw.circle(s, gris, (int(x), int(y - h * 0.8)), int(h * 0.3))
    pygame.draw.line(s, (60,56,80), (x, y - h * 0.95), (x, y - h * 0.45), 3)
    pygame.draw.line(s, (60,56,80), (x - h * 0.15, y - h * 0.75), (x + h * 0.15, y - h * 0.75), 3)
    
def _p_muñeco(s, x, y, r):
    blanco = (240,248,255)
    sombra = (190,210,240)
    for cy, rr in ((y - r, r), (y - r * 2.3, r * 0.75), (y - r * 3.3, r * 0.55)):
        cabeza = y - r * 3.3
        pygame.draw.circle(s, sombra, (int(x + 2), int(cy + 2)), int(rr))
        pygame.draw.circle(s, blanco, (int(x), int(cy)), int(rr))
    pygame.draw.circle(s, (30,30,40), (int(x - r * 0.2), int(cabeza - 3)), 2)
    pygame.draw.circle(s, (30,30,40), (int(x + r * 0.2), int(cabeza - 3)), 2)
    pygame.draw.polygon(s, (255,140,40), [(x, cabeza), (x + r * 0.7, cabeza + 2), (x, cabeza + 4)])
    pygame.draw.rect(s, (220,50,60), (int(x - r * 0.6), int(cabeza + r * 0.5), int(r * 1.2), 4))
    
def _suelo_tile(tierra, tierra2, borde, borde_claro, detalle, semilla):
    alto = 170
    superficie = pygame.Surface((W, alto), pygame.SRCALPHA)
    rng = random.Random(semilla)
    for i in range(6):
        pygame.draw.rect(superficie, _mezclar(tierra, tierra2, i / 5), (0, 14 + i * 26, W, 26))
    pygame.draw.rect(superficie, borde, (0,10,W,20))
    pygame.draw.rect(superficie, borde_claro, (0,10,W,6))
    for x in range(0,W,16):
        pygame.draw.polygon(superficie, borde, [(x + 2, 10), (x + 6, 10 - rng.randint(3, 8)), (x + 10, 10)])
        pygame.draw.polygon(superficie, borde, [(x,29), (x + 16, 29), (x + 8, 29 + rng.randint(4, 10))])
    detalle(superficie, rng)
    return _conv(superficie)

def _detalle_camino(s, rng):
    oscuro = (0,0,0,40)
    for i in range(0, W, 60):
        if(i // 60) % 2 == 0:
            pygame.draw.rect(s, (130,90,55), (i, 82, 40, 8))
    for _ in range(70):
        pygame.draw.rect(s, (150,110,75), (rng.randint(0,W - 6), rng.randint(40, 160), rng.randint(3,7), 3))
        
def _detalle_piedras(s, rng):
    for _ in range(40):
        x = rng.randint(0, W - 30)
        y = rng.randint(40, 150)
        pygame.draw.ellipse(s, (95,92,100), (x, y, rng.randint(10,26), rng.randint(6,12)))
    for y in (70, 110, 150):
        for x in range(0, W, 90):
            pygame.draw.line(s, (80,76,86), (x,y), (x + 40, y + 3), 2)

def _detalle_ladrillos(s, rng):
    for fila in range(5):
        y = 34 + fila * 26
        pygame.draw.line(s, (30,26,44), (0,y), (W, y), 2)
        for x in range((fila % 2) * 40, W, 80):
            pygame.draw.line(s, (30,26,44), (x, y), (x, y + 26), 2)

def _detalle_vacio(s, rng):
    pass

#Escenario
class Escenario:
    def __init__(self, nivel):
        self.nivel = nivel 
        self.t = 0
        self.rng = random.Random(500 + nivel)
        
        self.cielo = None
        self.estrellas = []
        self.nubes = []
        self.capas = []
        self.suelo = None
        self.medio = None
        self.luces = []
        self.grietas = []
        self.grietas_color = ((120,30,10), (255,170,50))
        self.particulas = []
        self.aves = []
        self.murcielagos = False
        self.flash = 0
        self.flash_surf = None
        self.rayo = []
        self.prox_rayo = 300
        self.crater = None
        self.volcan = None
        self.ventanas = []
        self.ventanas_capa = None
        self.molino = None
        self.brillos = []
        self.fugaces = []
        
        getattr(self, '_construir_%d' % nivel)()
    
    #Herramientas de construccion
    def _sol(self, x, y, r, color, brillo):
        arte.resplandor(self.cielo, x, y, r * 3.4, brillo, 1.0)
        pygame.draw.circle(self.cielo, color, (x,y), r)
        pygame.draw.circle(self.cielo, arte.sombrear(color, 1.12), (x - r // 5, y - r // 5), int(r * 0.7))
        
    def _luna(self, x, y, r):
        arte.resplandor(self.cielo, x, y, r * 3.0, (70,70,110), 1.0)
        pygame.draw.circle(self.cielo, (236,232,250), (x,y), r)
        for dx, dy, rr in ((-0.3, -0.2, 0.2), (0.25, 0.25, 0.15), (0.2, -0.4, 0.1)):
            pygame.draw.circle(self.cielo, (206,204,226), (int(x + dx * r), int(y + dy * r)), int(rr * r))
    
    def _estrellas(self, n, ymax):
        for _ in range(n):
            self.estrellas.append((self.rng.randint(0, W), self.rng.randint(0, ymax), self.rng.uniform(0, 6.28), self.rng.choice((1,2,2,3))))
    
    def _nubes(self, n, ymin, ymax, tmin, tmax, color, sombra, factor):
        for _ in range(n):
            tam = self.rng.randint(tmin, tmax)
            self.nubes.append({'x': self.rng.uniform(0, W), 'y': self.rng.randint(ymin, ymax), 'spr': _sprite_nube(tam, color, sombra), 'factor': factor * self.rng.uniform(0.7, 1.3), 'deriva': self.rng.uniform(-0.3, -0.05)})
    
    def _capa(self, superficie, factor, alto = None):
        alto = superficie.get_height()
        capa = {'surf': superficie, 'ancho': superficie.get_width(), 'y': SUELO - alto, 'factor': factor, 'off': 0.0}
        self.capas.append(capa)
        return capa
    
    def _suelo(self, tierra, tierra2, borde, borde_claro, detalle, semilla):
        self.suelo = {'surf': _suelo_tile(tierra, tierra2, borde, borde_claro, detalle, semilla), 'ancho': W, 'y': SUELO - 20, 'factor': 1.0, 'off': 0.0}
    
    def _props(self, alto, dibujar):
        superficie = pygame.Surface((ANCHO_PROPS, alto), pygame.SRCALPHA)
        dibujar(superficie, ANCHO_PROPS, alto)
        self.medio = {'surf': _conv(superficie), 'ancho': ANCHO_PROPS, 'y': SUELO - 6 -  alto, 'factor': 1.0, 'off': 0.0}
    
    def _aves(self, n, ymin, ymax, color, grande = 1.0):
        for _ in range(n):
            self.aves.append({'x': self.rng.uniform(0, W), 'y': float(self.rng.randint(ymin, ymax)), 'y0': float(self.rng.randint(ymin, ymax)), 'vx': self.rng.uniform(-1.4, -0.6), 'fase': self.rng.uniform(0, 6.28), 'color': color, 'g':grande, 'ymin': ymin, 'ymax': ymax})
    
    def _niebla(self, alto, color, factor, y_extra = 0):
        superficie = _capa_niebla(alto, color, 7 + self.nivel)
        capa = {'surf': superficie, 'ancho': W, 'y': SUELO - alto + y_extra, 'factor': factor, 'off': 0.0}
        self.capas.append(capa)
    
    #Niveles
    #Nivel 0
    def _construir_0(self):
        self.cielo = _gradiente([(0,(80,165,235)), (0.6, (150,215,250)), (1, (215,242,255))])
        self._sol(960, 120, 44, (255,244,170), (255,220,120))
        self._nubes(6, 40, 230, 28, 50, (255,255,255), (214,232,248), 0.10)
        for alto, base, ondas, color, sem, f in ((300,150,[(80,1), (40,3)], (125,195,140), 1, 0.12), (230,110,[(60,2), (30,5)], (92,178,108), 2, 0.28), (160,70, [(40,3), (18,7)], (66,158,86), 3, 0.55)):
            superficie, _ = _capa_montañas(alto, base, ondas, color, sem)
            self._capa(superficie, f)
        self._suelo((205,160,110), (165,125,85), (92,205,72), (130,235,95), _detalle_camino, 11)
        
        def props(s, ancho, alto):
            rng = random.Random(21)
            y = alto - 4
            for i in range(10):
                x = i * ancho / 10 + rng.randint(-30, 30)
                r = rng.randint(18, 32)
                for dx in (-ancho, 0, ancho):
                    _p_arbusto(s, x + dx, y, r, (40,150,60), (90,205,95))
                
            for _ in range(26):
                x = rng.uniform(0, ancho)
                color = rng.choice(((255,90,120), (255,220,70), (255,255,255), (170,120,255)))
                h = rng.randint(14, 26)
                for dx in (-ancho, 0, ancho):
                    _p_flor(s, x + dx, y, h, color)
        self._props(90, props)
        self._aves(3, 80, 220, (40,50,70))
        for _ in range(7):
            self.particulas.append({'x': self.rng.uniform(0, W), 'y': self.rng.uniform(380, 520), 'fase': self.rng.uniform(0, 6.28), 'vx': self.rng.uniform(-0.6, -0.1), 'color': self.rng.choice(((255,150,60), (255,220,80), (255,120,180)))})
        
    def _adelante_0(self, pantalla):
        #Mariposas
        for p in self.particulas:
            ala = 3 + 4 * abs(math.sin(self.t * 0.25 + p['fase']))
            x, y = int(p['x']), int(p['y'] + math.sin(self.t * 0.05 + p['fase']) * 14)
            pygame.draw.ellipse(pantalla, p['color'], (x - ala, y - 5, ala, 8))
            pygame.draw.ellipse(pantalla, p['color'], (x, y - 5, ala, 8))
            pygame.draw.line(pantalla, (60,40,40), (x, y - 4), (x, y + 3), 2)
    
    def _act_0(self, v):
        for p in self.particulas:
            p['x'] += p['vx'] + v * 0.2
            if p['x'] < -20:
                p['x'] = W + 20
    
    #Nivel 1
    def _construir_1(self):
        self.cielo = _gradiente([(0,(70,150,230)), (0.55, (140,205,245)), (1, (255,236,190))])
        self._sol(880, 250, 52, (255,238,170), (255,190,110))
        self._nubes(7, 30, 220, 26, 48, (255,252,245), (240,220,210), 0.14)
        lejanas, _ = _capa_montañas(330, 190, [(90,2), (50,5)], (150,172,215), 4, pico = True)
        self._capa(lejanas, 0.10)
        colinas, puntos = _capa_montañas(250, 130, [(70,2), (30,5)], (96,180,110), 5)
        
        #Molino
        x_molino = 396
        y_base = puntos[x_molino // 12][1]
        s = pygame.Surface((W,250), pygame.SRCALPHA)
        s.blit(colinas, (0,0))
        pygame.draw.polygon(s, (230,220,205), [(x_molino - 14, y_base + 4), (x_molino + 14, y_base + 4), (x_molino + 8, y_base - 70), (x_molino - 8, y_base - 70)])
        pygame.draw.polygon(s, (190,80,70), [(x_molino - 12, y_base - 68), (x_molino + 12, y_base - 68), (x_molino, y_base - 86)])
        pygame.draw.rect(s, (110, 80, 60), (x_molino - 4, y_base - 14, 8, 18))
        capa = self._capa(_conv(s), 0.28)
        self.molino = {'capa': capa, 'x': x_molino, 'y': 250 -250 + y_base - 70}
        cercanas, _ = _capa_montañas(170, 80, [(44,3), (20,7)], (66,160,86), 6)
        self._capa(cercanas, 0.55)
        self._suelo((205,160,110), (165,125,85), (110,220,70), (150,245,95), _detalle_camino, 12)
        
        def props(s, ancho, alto):
            rng = random.Random(31)
            y = alto - 4
            for i in range(9):
                x = i * ancho / 9 + rng.randint(-30, 30)
                r = rng.randint(18, 30)
                for dx in (-ancho, 0, ancho):
                    _p_arbusto(s, x + dx, y, r, (50,160,60), (110,215,100))
                
            for _ in range(40):
                x = rng.uniform(0, ancho)
                color = rng.choice(((255,90,120), (255,220,70), (255,255,255), (255,255,255), (255,150,60)))
                h = rng.randint(14, 28)
                for dx in (-ancho, 0, ancho):
                    _p_flor(s, x + dx, y, h, color)
        self._props(90, props)
        self._aves(4, 70, 230, (40,50,70))
        for _ in range(40):
            self.particulas.append({'x': self.rng.uniform(0, W), 'y': self.rng.uniform(80, 540), 'vx': self.rng.uniform(-8, -4), 'fase': self.rng.uniform(0, 6.28), 'tam': self.rng.choice((2,3,3,4)), 'color': self.rng.choice(((120,210,90), (255,200,220), (255,255,255), (230,190,90)))})
        self.rachas = [{'x': self.rng.uniform(0, W), 'y': self.rng.uniform(80, 500), 'largo': self.rng.randint(60, 140)} for _ in range(10)]
    
    def _sobre_1(self, pantalla):
        #Aspas del molino
        capa = self.molino['capa']
        cx = int(capa['off']) % W + self.molino['x']
        for desplazamiento in (-W, 0):
            x = cx + desplazamiento
            if -120 < x < W + 120:
                y = capa['y'] + self.molino['y']
                for k in range(4):
                    a = self.t * 0.03 + k * math.pi / 2
                    punta = (x + math.cos(a) * 46, y + math.sin(a) * 46)
                    pygame.draw.line(pantalla, (245,240,230), (x,y), punta, 4)
                    lado = (x + math.cos(a) * 30 - math.sin(a) * 7, y + math.sin(a) * 30 + math.cos(a) * 7)
                    pygame.draw.polygon(pantalla, (225,215,200), [(x + math.cos(a) * 12, y + math.sin(a) * 12), punta, lado])
                pygame.draw.circle(pantalla, (120,90,70), (x,y), 5)
    
    def _adelante_1(self, pantalla):
        for r in self.rachas:
            pygame.draw.line(pantalla, (255,255,255), (int(r['x']), int(r['y'])), (int(r['x'] + r['largo']), int(r['y'])), 1)
        for p in self.particulas:
            y = int(p['y'] + math.sin(self.t * 0.08 + p['fase']) * 18)
            pygame.draw.rect(pantalla, p['color'], (int(p['x']), y, p['tam'] + 1, p['tam']))
    
    def _act_1(self,v):
        for p in self.particulas:
            p['x'] += p['vx'] + v * 0.3
            if p['x'] < -20:
                p['x'] = W + 20
                p['y'] = self.rng.uniform(80,540)
        for r in self.rachas:
            r['x'] -= 22
            if r['x'] + r['largo'] < 0:
                r['x'] = W + self.rng.randint(0, 300)
                r['y'] = self.rng.uniform(80, 500)
    
    #Nivel 2
    def _construir_2(self):
        #Bosque: lluvia, niebla y relampagos
        self.cielo = _gradiente([(0, (34,52,56)), (0.6, (64,94,86)), (1, (104,134,116))])
        self._nubes(8, 20, 180, 40, 64, (84,98,102), (58,70,76), 0.10)
        self._capa(_capa_bosque(300, 22, 140, 230, (46,82,70), (68,108,92), 1, 'pino'), 0.15)
        self._niebla(200, (170,195,185,26), 0.08, -60)
        self._capa(_capa_bosque(280, 14, 170, 260, (30,62,48), (48,86,66), 2, 'roble'), 0.30)
        self._capa(_capa_bosque(300, 9, 220, 300, (20,46,34), (32,66,48), 3, 'pino'), 0.58)
        self._niebla(120, (180,205,195,30), 0.2, 0)
        
        def charcos(s, rng):
            for _ in range(8):
                x = rng.randint(0, W - 120)
                pygame.draw.ellipse(s, (60,90,120), (x, 12, rng.randint(60,110), 14))
                pygame.draw.ellipse(s, (120,160,190), (x + 8, 14, 26, 4))
            for _ in range(40):
                pygame.draw.rect(s, (60,40,28), (rng.randint(0, W - 6), rng.randint(50,160), rng.randint(3,8), 3))
        self._suelo((78,56,40), (50,36,28), (44,118,66), (70,160,88), charcos, 13)
        
        def props(s, ancho, alto):
            rng = random.Random(41)
            y = alto - 4
            for i in range(9):
                x = i * ancho / 9 + rng.randint(-30, 30)
                for dx in(-ancho, 0, ancho):
                    _p_arbusto(s, x + dx, y, rng.randint(16,26), (30,100,56), (60,150,84))
            for _ in range(16):
                x = rng.uniform(0, ancho)
                r = rng.randint(10, 20)
                for dx in (-ancho, 0, ancho):
                    _p_seta(s, x + dx, y, r)
        self._props(90, props)
        self.lluvia = []
        for i in range(170):
            self.lluvia.append(self._gota(i % 3 == 0, True))
        self.salpicaduras = []
        self.flash_surf = pygame.Surface((W, H))
        self.flash_surf.fill((235,240,255))
    
    def _gota(self, cerca, inicial = False):
        return {'x': self.rng.uniform(0, W + 200), 'y': self.rng.uniform(-H, H) if inicial else self.rng.uniform(-100, 0), 'vy': self.rng.uniform(18, 24) if cerca else self.rng.uniform(12, 17), 'vx': self.rng.uniform(-3.5, -2.5) if cerca else self.rng.uniform(-2.5, -1.5), 'largo': self.rng.randint(16, 26) if cerca else self.rng.randint(8, 14), 'cerca': cerca, 'fin': SUELO + 5 + self.rng.uniform(0, 110)}
    
    def _act_2(self, v):
        for i, g in enumerate(self.lluvia):
            g['y'] += g['vy']
            g['x'] += g['vx']
            if g['y'] > g['fin'] or g['x'] < -20:
                if g['cerca'] and g['y'] > g['fin'] and len(self.salpicaduras) < 40:
                    self.salpicaduras.append({'x': g['x'], 'y': g['fin'], 'vida': 8})
                nueva = self._gota(g['cerca'])
                g.update(nueva)
        for s in self.salpicaduras[:]:
            s['vida'] -= 1
            s['x'] += v
            if s['vida'] <= 0:
                self.salpicaduras.remove(s)
        
        #Relampagos
        if self.flash > 0:
            self.flash -= 1
        self.prox_rayo -= 1
        if self.prox_rayo <= 0:
            self.prox_rayo = self.rng.randint(420, 900)
            self.flash = 14
            x = self.rng.uniform(200, W - 200)
            self.rayo = [(x, 0)]
            y = 0
            while y < SUELO - 120:
                y += self.rng.uniform(30, 60)
                x += self.rng.uniform(-30, 30)
                self.rayo.append((x, y))
                
    def _adelante_2(self, pantalla):
        for g in self.lluvia:
            x, y = int(g['x']), int(g['y'])
            color = (200,222,255) if g['cerca'] else (130,160,200)
            pygame.draw.line(pantalla, color, (int(x - g['vx'] * 2), y - g['largo']), (x,y), 2 if g['cerca'] else 1)
        for s in self.salpicaduras:
            r = 2 + (8 - s['vida']) * 1.3
            pygame.draw.ellipse(pantalla, (200, 222, 255), (int(s['x'] - r), int(s['y'] - r * 0.35), int(r * 2), max(2, int(r * 0.7))), 1)
        if self.flash > 0:
            if self.flash > 8 and len(self.rayo) > 1:
                pygame.draw.lines(pantalla, (255,255,200), False, self.rayo, 5)
                pygame.draw.lines(pantalla, (255,255,255), False, self.rayo, 2)
            self.flash_surf.set_alpha(min(200, self.flash * 12))
            pantalla.blit(self.flash_surf, (0,0))
    
    #Nivel 3
    def _construir_3(self):
        #Montaña
        self.cielo = _gradiente([(0, (56,84,160)), (0.5, (196,148,172)), (0.8, (255,190,120)), (1, (255,224,164))])
        self._sol(300, 340, 62, (255,236,178), (255,170,100))
        self._nubes(6, 60, 260, 30, 56, (255,236,178), (214,150,150), 0.08)
        lejanas, _ = _capa_montañas(400, 290, [(150,2), (80,3), (40,7)], (118,112,164), 7, pico = True, nieve = (255,245,250), umbral = 170)
        self._capa(lejanas, 0.09)
        medias, _ = _capa_montañas(330, 210, [(110,3), (60,5), (30,9)], (86,84,130), 8, pico = True, nieve = (240,232,246), umbral = 150)
        self._capa(medias, 0.2)
        self._capa(_capa_bosque(260, 16, 100, 170, (44,70,72), (66,98,92), 4, 'pino'), 0.48)
        
        def roca(s, rng):
            _detalle_piedras(s, rng)
            for x in range(0, W, 24):
                pygame.draw.rect(s, (120,160,96), (x,12,12,4))
        self._suelo((150,138,132), (110,100,100), (110,152,92), (150,196,120), roca, 14)
            
        def props(s, ancho, alto):
            rng = random.Random(51)
            y = alto - 4
            for _ in range(14):
                x = rng.uniform(0, ancho)
                r = rng.randint(16, 34)
                for dx in (-ancho, 0, ancho):
                    _p_roca(s, x + dx, y, r, (112,106,114), (162,156,166))
            for _ in range(22):
                x = rng.uniform(0, ancho)
                for dx in (-ancho, 0, ancho):
                    _p_flor(s, x + dx, y, rng.randint(10, 20), rng.choice(((200,150,255), (255,255,255), (255,200,90))))
        self._props(80, props)
        self._aves(3, 90, 260, (60,50,70), 1.7)
        for _ in range(26):
            self.particulas.append({'x': self.rng.uniform(0,W), 'y': self.rng.uniform(260, 520), 'fase': self.rng.uniform(0, 6.28), 'vx': self.rng.uniform(-0.5, -0.1)})
            
    def _adelante_3(self, pantalla):
        #Luciernagas doradas
        for p in self.particulas:
            brillo = 0.5 + 0.5 *math.sin(self.t * 0.06 + p['fase'])
            x = int(p['x'] + math.sin(self.t * 0.02 + p['fase']) * 12)
            y = int(p['y'] + math.cos(self.t * 0.03 + p['fase']) * 10)
            arte.resplandor(pantalla, x, y, 12, (255, 220, 110), 0.5 + 0.5 * brillo)
            pygame.draw.circle(pantalla, (255,245,190), (x,y), 2)
    
    def _act_3(self, v):
        for p in self.particulas:
            p['x'] += p['vx'] + v * 0.4
            if p['x'] < -20:
                p['x'] = W + 20
                p['y'] = self.rng.uniform(260, 520)
    
    #Nivel 4
    #Volcan
    def _construir_4(self):
        self.cielo = _gradiente([(0,(26,8,16)), (0.45, (110,30,20)), (0.8, (236,100,36)), (1, (255,166,66))])
        arte.resplandor(self.cielo, 700, 330, 420, (200,60,20), 0.9)
        self._nubes(7, 20, 200, 40, 66, (80,40,36), (46,22,24), 0.10)
        
        #Volcan gigante
        s = pygame.Surface((W, 430), pygame.SRCALPHA)
        pygame.draw.polygon(s, (54,30,34), [(300,430), (540,130), (610,96), (790,96), (860,130), (1100,430)])
        pygame.draw.polygon(s, (74,42,44), [(540,130), (610,96), (700,96), (640,430), (440,430)])
        pygame.draw.ellipse(s, (255,120,30), (610,86,180,24))
        pygame.draw.ellipse(s, (255,210,90), (640,90,120,14))
        for ruta in (((690,100), (676,160), (700,220), (672,290), (690,360), (660,430)), ((730,100), (746, 170), (724,240), (752,320), (730,430)), ((650, 106), (620,170), (632, 250), (598, 330), (600,430))):
            pygame.draw.lines(s, (200,70,20), False, ruta, 9)
            pygame.draw.lines(s, (255,130,40), False, ruta, 5)
            pygame.draw.lines(s, (255,220,110), False, ruta, 2)
        self.volcan = self._capa(_conv(s), 0.12)
        self.crater = 700
        
        rocas, _ = _capa_montañas(320, 170, [(90,2), (50,2)], (62,28,30), 9, pico = True)
        self._capa(rocas, 0.22)
        
        #Rio de lava
        r = pygame.Surface((W,90), pygame.SRCALPHA)
        puntos = [(x, 28 + 6 * math.sin(2 * math.pi * 4 * x / W)) for x in range(0, W + 1, 12)]
        pygame.draw.polygon(r, (200,60,20), puntos + [(W,90), (0,90)])
        pygame.draw.polygon(r, (255,130,40), [(x, y + 10) for x, y in puntos] + [(W,90), (0,90)])
        self._capa(_capa_montañas(150, 70, [(40,3), (24,8)], (36,18,24), 10, pico = True)[0], 0.36)
        self._capa(_conv(r), 0.55)
        
        def basalto(s, rng):
            for _ in range(36):
                x = rng.randint(0, W - 40)
                y = rng.randint(40, 150)
                pygame.draw.polygon(s, (30,20,24), [(x, y + 8), (x + 12, y), (x + 30, y + 4), (x + 36, y + 12)])
        self._suelo((50,32,46), (26,16,20), (90,56,50), (130,82,66), basalto, 15)
        self.grietas = [(self.rng.randint(0, W), self.rng.randint(44, 140)) for _ in range(16)]
        self.grietas_color = ((150,40,10), (255,190,60))
        
        def props(s, ancho, alto):
            rng = random.Random(61)
            y = alto - 4
            for _ in range(16):
                x = rng.uniform(0, ancho)
                r = rng.randint(14, 30)
                for dx in (-ancho, 0, ancho):
                    _p_roca(s, x + dx, y, r, (52,34,38), (96,62,62))
        self._props(70, props)
        
        for _ in range(70):
            self.particulas.append(self._ascua(True))
        self.bolas = []
        self.humo = []
        self.prox_erupcion = 80
    
    def _ascua(self, inicial = False):
        return {'x': self.rng.uniform(0, W + 100), 'y': self.rng.uniform(SUELO - 300, H) if inicial else H + 10, 'vy': self.rng.uniform(0.7, 2.2), 'vx': self.rng.uniform(-1.2, -0.2), 'tam': self.rng.choice((1,2,2,3,4)), 'fase': self.rng.uniform(0, 6.28), 'color': self.rng.choice(((255,160,40), (255,210,80), (255,110,30)))}
    
    def _posicion_crater(self):
        cx = (self.crater + int(self.volcan['off'])) % W
        return cx, self.volcan['y'] + 92
    
    def _act_4(self, v):
        for p in self.particulas:
            p['y'] -= p['vy']
            p['x'] += p['vx'] + v * 0.5 + math.sin(self.t * 0.05 + p['fase']) * 0.6
            if p['y'] < -10 or p['x'] < -20:
                p.update(self._ascua())
        
        cx, cy = self._posicion_crater()
        self.prox_erupcion -= 1
        if self.prox_erupcion <= 0:
            self.prox_erupcion = self.rng.randint(90, 180)
            for _ in range(self.rng.randint(4, 7)):
                self.bolas.append({'x': cx + self.rng.uniform(-30, 30), 'y': cy, 'vx': self.rng.uniform(-3, 3), 'vy': -self.rng.uniform(9, 15)})
        for b in self.bolas[:]:
            b['vy'] += 0.22
            b['x'] += b['vx'] + v * 0.12
            b['y'] += b['vy']
            if b['y'] > SUELO - 120:
                self.bolas.remove(b)
                
        if self.t % 6 == 0 and len(self.humo) < 40:
            self.humo.append({'x': cx + self.rng.uniform(-40, 40), 'y': cy, 'r': 14.0, 'vx': self.rng.uniform(-0.6, 0.2), 'vy': -self.rng.uniform(0.8, 1.4)})
        for h in self.humo[:]:
            h['x'] += h['vx'] + v * 0.12
            h['y'] += h['vy']
            h['r'] += 0.35
            if h['y'] < -60:
                self.humo.remove(h)
    
    def _atras_4(self, pantalla):
        for h in self.humo:
            oscuridad = max(0.0, min(1.0, 1 - h['r'] / 70))
            color = _mezclar((46,30,32), (92,62,52), oscuridad)
            pygame.draw.circle(pantalla, color, (int(h['x']), int(h['y'])), int(h['r']))
        for b in self.bolas:
            arte.resplandor(pantalla, b['x'], b['y'], 24, (255,120,40), 0.9)
            pygame.draw.circle(pantalla, (255,210,90), (int(b['x']), int(b['y'])), 5)
    
    def _adelante_4(self, pantalla):
        for p in self.particulas:
            tam = p['tam']
            pygame.draw.rect(pantalla, p['color'], (int(p['x']), int(p['y']), tam, tam))
    
    #Nivel 5
    def _construir_5(self):
        #Hielo
        self.cielo = _gradiente([(0, (14,26,70)), (0.5, (70,120,190)), (1, (196,226,255))])
        self._estrellas(90,260)
        self._nubes(5, 40, 200, 34, 56, (210,228,250), (160,186,226), 0.07)
        lejanas, _ = _capa_montañas(400, 290, [(150,2), (80,3), (40,7)], (150,186,232), 11, pico = True, nieve = (255,255,255), umbral = 190)
        self._capa(lejanas, 0.09)
        medias, _ = _capa_montañas(320, 200, [(100,3), (60,5), (30,9)], (118,160,214), 12, pico = True, nieve = (245,250,255), umbral = 150)
        self._capa(medias, 0.2)
        self._capa(_capa_bosque(250, 15, 100, 170, (58,104,146), (230,244,255), 5, 'pino'), 0.48)
        
        def _hielo(s, rng):
            for _ in range(30):
                x = rng.randint(0, W - 60)
                y = rng.randint(50, 150)
                pygame.draw.line(s, (255,255,255), (x,y), (x + rng.randint(20,60), y + 2), 2)
            for _ in range(14):
                x = rng.randint(0, W - 30)
                pygame.draw.polygon(s, (190,226,250), [(x,150), (x + 8, 120 + rng.randint(0, 16)), (x + 16, 150)])
        self._suelo((228,240,252), (180,204,236), (240,250,255), (255,255,255), _hielo, 16)
        
        def props(s, ancho, alto):
            rng = random.Random(71)
            y = alto - 4
            for _ in range(12):
                x = rng.uniform(0, ancho)
                for dx in (-ancho, 0, ancho):
                    _p_cristal(s, x + dx, y, rng.randint(24, 54), (150, 214, 245), (226, 248, 255))
            for _ in range(2):
                x = rng.uniform(100, ancho - 100)
                for dx in (-ancho, 0, ancho):
                    _p_muñeco(s, x + dx, y, 14)
        self._props(120, props)
            
        self.aurora = pygame.Surface((W, 320), pygame.SRCALPHA)
        self.copos = []
        for i in range(150):
            self.copos.append(self._copo(i % 3 == 0, True))
        self.brillos = [(self.rng.randint(0, W), self.rng.randint(SUELO - 6, SUELO + 90), self.rng.uniform(0, 6.28)) for _ in range(26)]
        
    def _copo(self, cerca, inicial = False):
        return {'x': self.rng.uniform(0, W + 200), 'y': self.rng.uniform(-H, H) if inicial else self.rng.uniform(-100, 0), 'vy': self.rng.uniform(2.5, 4.5) if cerca else self.rng.uniform(1.2, 2.4), 'vx': self.rng.uniform(-2, -0.8) if cerca else self.rng.uniform(-1.2, -0.3), 'r': self.rng.randint(3, 5) if cerca else self.rng.randint(1, 2), 'fase': self.rng.uniform(0, 6.28), 'cerca': cerca, 'fin': SUELO + self.rng.uniform(0, 100)}
        
    def _act_5(self, v):
        for c in self.copos:
            c['fase'] += 0.05
            c['y'] += c['vy']
            c['x'] += c['vx'] + math.sin(c['fase']) * 0.8 + v * 0.1
            if c['y'] > c['fin'] or c['x'] < -20:
                c.update(self._copo(c['cerca']))
                
    def _atras_5(self, pantalla):
        aurora = self.aurora
        aurora.fill((0,0,0,0))
        for x in range(0, W, 6):
            y0 = 90 + 40 * math.sin(x * 0.006 + self.t * 0.02) + 22 * math.sin(x * 0.013 - self.t * 0.015)
            alto = 80 + 40 * math.sin(x * 0.01 + self.t * 0.01)
            k = 0.5 + 0.5 * math.sin(x * 0.004 + self.t * 0.008)
            color = _mezclar((60,255,170), (170,110,255), k)
            for i in range(4):
                a = 70 - i * 17
                pygame.draw.line(aurora, color + (a,), (x, int(y0 + i * alto / 4)), (x, int(y0 + (i + 1) * alto / 4)), 6)
        pantalla.blit(aurora, (0,0))
        
    def _adelante_5(self, pantalla):
        #Destellos de hielo
        for x, y, fase in self.brillos:
            if math.sin(self.t * 0.08 + fase) > 0.75:
                sx = (x + int(self.suelo['off'])) % W
                pygame.draw.line(pantalla, (255,255,255), (sx - 6, y), (sx + 6, y), 2)
                pygame.draw.line(pantalla, (255,255,255), (sx, y - 6), (sx, y + 6), 2)
        for c in self.copos:
            pygame.draw.circle(pantalla, (255,255,255), (int(c['x']), int(c['y'])), c['r'])
            
    def _construir_6(self):
        self.cielo = _gradiente([(0, (8,6,24)), (0.6, (38,22,58)), (1, (92,50,90))])
        self._luna(260, 150, 70)
        self._estrellas(60, 300)
        self._nubes(5, 40, 240, 40, 66, (56,40,84), (30,22,52), 0.08)
        
        #Castillo
        s = pygame.Surface((W, 470), pygame.SRCALPHA)
        piedra = (24,18,42)
        pygame.draw.rect(s, piedra, (540,330,640,140))
        for x in range(540, 1180, 28):
            pygame.draw.rect(s, piedra, (x,316,16,16))
        for x, y, w, h in ((600,200,80,270), (820,130,120,340), (1050,240,70,230)):
            pygame.draw.rect(s, piedra, (x,y,w,h))
            pygame.draw.polygon(s, (16,12,32), [(x - 8, y), (x + w + 8, y), (x + w // 2, y - 70)])
            for k in range(0, w, 20):
                pygame.draw.rect(s, piedra, (x + k, y - 12, 12, 12))
        pygame.draw.rect(s, (14,10,26), (700,380,60,90))
        pygame.draw.circle(s, (14,10,26), (730,380), 30)
        self.ventanas_capa = self._capa(_conv(s), 0.1)
        self.ventanas = [(630,250,12,12), (860,190,12,24), (900,270,12,24), (1076,290,10,20), (860,340,12,24), (620,380,10,20)]
        self.ventanas_fase = [self.rng.uniform(0, 6.28) for _ in self.ventanas]
            
        self._capa(_capa_bosque(300,12,170,280, (18,12,30), None, 6, 'muerto'), 0.3)
        self._niebla(150, (190,170,220,24), 0.18, 0)
        self._suelo((58,50,76), (34,28,50), (86,76,112), (120,108,150), _detalle_ladrillos, 17)
            
        def props(s, ancho, alto):
            rng = random.Random(81)
            y = alto - 4
            for _ in range(14):
                x = rng.uniform(0, ancho)
                for dx in (-ancho, 0, ancho):
                    _p_lapida(s, x + dx, y, rng.randint(26, 46))
        self._props(70, props)
        self.luces = [{'x': 300, 'tipo': 'antorcha'}, {'x': 900, 'tipo': 'antorcha'}, {'x': 1500, 'tipo':'antorcha'}]
        self.murcielagos = True
        self._aves(6, 60, 300, (10,6,18))
    
    def _sobre_6(self, pantalla):
        #Ventanas encendidas del castillo
        capa = self.ventanas_capa
        base_x = int(capa['off']) % W
        for (x, y, w, h), fase in zip(self.ventanas, self.ventanas_fase):
            parpadeo = 0.75 + 0.25 * math.sin(self.t * 0.15 + fase)
            color = (int(255 * parpadeo), int(190 * parpadeo), int(80 * parpadeo))
            for desplazamiento in (-W, 0):
                sx = base_x + x + desplazamiento
                if -40 < sx < W + 40:
                    pygame.draw.rect(pantalla, color, (sx, capa['y'] + y, w, h))
                    pygame.draw.circle(pantalla, color, (sx + w // 2, capa['y'] + y), w // 2)
    
    #Nivbel 7
    def _construir_7(self):
        self.cielo = _gradiente([(0, (4,2,16)), (0.5, (26,10,62)), (1, (74,28,106))])
        for x, y, r, c in ((250,180,300, (120,40,200)), (900,120,260,(30,110,200)), (620,330,340, (160,40,150)), (1100,380,240, (90,50,210))):
            arte.resplandor(self.cielo, x, y, r, c, 0.55)
        self._estrellas(130, 420)
        #Agujero negro con anillo
        pygame.draw.circle(self.cielo, (0,0,0), (860,190), 66)
        pygame.draw.ellipse(self.cielo, (255,170,90), (770,176,180,28), 4)
        pygame.draw.ellipse(self.cielo, (200,100,255), (760,170,200,40), 2)
        
        for alto, n, factor, color, sem in ((420,3,0.12, (36,26,70), 1), (420,3,0.26, (48,34,92), 2)):
            s = pygame.Surface((W, alto), pygame.SRCALPHA)
            rng = random.Random(sem)
            for i in range(n):
                cx = (i + rng.uniform(0.2, 0.8)) * W / n
                cy = rng.uniform(60, 250)
                ancho = rng.uniform(150, 260)
                alto_isla = rng.uniform(50, 90)
                for dx in (-W, 0, W):
                    pygame.draw.polygon(s, color, [(cx + dx - ancho / 2, cy), (cx + dx + ancho / 2, cy), (cx + dx + ancho * 0.3, cy + alto_isla * 0.5), (cx + dx, cy + alto_isla), (cx + dx - ancho * 0.3, cy + alto_isla * 0.5)])
                    pygame.draw.rect(s, arte.sombrear(color, 1.5), (int(cx + dx - ancho / 2), int(cy - 6), int(ancho), 8))
                    for k in range(3):
                        _p_cristal(s, cx + dx - 30 + k * 30, cy - 4, rng.randint(24, 56), (110,220,255), (200,250,255))
            self._capa(_conv(s), factor)
        
        s = pygame.Surface((W,300), pygame.SRCALPHA)
        rng = random.Random(9)
        for _ in range(22):
            x = rng.uniform(0, W)
            h = rng.randint(80, 260)
            for dx in (-W, 0, W):
                _p_cristal(s, x + dx, 300, h, (96,54,176), (160,110,240))
        self._capa(_conv(s), 0.45)
        
        self._suelo((24,16,44), (10,8,26), (74,52,140), (136,104,216), _detalle_vacio, 18)
        self.grietas = [(self.rng.randint(0, W), self.rng.randint(44, 140)) for _ in range(16)]
        self.grietas_color = ((90,40,170), (218,140,255))
        
        def props(s, ancho, alto):
            rng = random.Random(91)
            y = alto - 4
            for _ in range(16):
                x = rng.uniform(0, ancho)
                h = rng.randint(30, 70)
                for dx in (-ancho, 0, ancho):
                    _p_cristal(s, x + dx, y, h, (100,210,250), (200,248,255))
        self._props(90, props)
        self.luces = [{'x': 200, 'tipo':'cristal'}, {'x':760, 'tipo':'cristal'}, {'x': 1300, 'tipo': 'cristal'}]
        for _ in range(60):
            self.particulas.append(self._mota(True))
    
    def _mota(self, inicial = False):
        return {'x': self.rng.uniform(0, W + 100), 'y': self.rng.uniform(100, H) if inicial else H + 10, 'vy': self.rng.uniform(0.4, 1.6), 'vx': self.rng.uniform(-0.8, -0.1), 'tam': self.rng.choice((1,2,2,3)), 'fase': self.rng.uniform(0, 6.28), 'color': self.rng.choice(((190,120,255), (110,220,255), (255,150,230)))}
    
    def _act_7(self, v):
        for p in self.particulas:
            p['y'] -= p['vy']
            p['x'] += p['vx'] + v * 0.4
            if p['y'] < -10 or p['x'] < -20:
                p.update(self._mota())
        for f in self.fugaces[:]:
            f['x'] += f['vx']
            f['y'] += f['vy']
            f['vida'] -= 1
            if f['vida'] <= 0:
                self.fugaces.remove(f)
        self.prox_rayo -= 1
        if self.prox_rayo <= 0:
            self.prox_rayo = self.rng.randint(160, 420)
            self.fugaces.append({'x': self.rng.uniform(300, W), 'y': self.rng.uniform(20, 200), 'vx': -14, 'vy': 6, 'vida': 22})
    
    def _atras_7(self, pantalla):
        arte.resplandor(pantalla, 860, 190, 170, (150,60,255), 0.45 + 0.2 * math.sin(self.t * 0.03))
        for f in self.fugaces:
            pygame.draw.line(pantalla, (255,255,255), (int(f['x']), int(f['y'])), (int(f['x'] - f['vx'] * 3), int(f['y'] - f['vy'] * 3)), 2)
            
    def _adelante_7(self, pantalla):
        for p in self.particulas:
            if math.sin(self.t * 0.08 + p['fase']) > -0.3:
                pygame.draw.rect(pantalla, p['color'], (int(p['x']), int(p['y']), p['tam'], p['tam']))
    
    #Actualizar y dibujar
    def actualizar(self, velocidad):
        self.t += 1
        for capa in self.capas:
            capa['off'] += velocidad * capa['factor']
        self.suelo['off'] += velocidad
        self.medio['off'] += velocidad
        
        for nube in self.nubes:
            nube['x'] += velocidad * nube['factor'] + nube['deriva']
            if nube['x'] < -nube['spr'].get_width():
                nube['x'] = W + 20
        
        for a in self.aves:
            a['x'] += a['vx'] + velocidad * 0.1
            a['fase'] += 0.16 if not self.murcielagos else 0.35
            a['y'] = a['y0'] + math.sin(self.t * 0.02 + a['fase'] * 0.2) * 14
            if a['x'] < -60:
                a['x'] = W + 60
                a['y0'] = float(self.rng.randint(a['ymin'], a['ymax']))
        
        accion = getattr(self, '_act_%d' % self.nivel, None)
        if accion:
            accion(velocidad)
    
    def _dibujar_estrellas(self, pantalla):
        for x, y, fase, tam in self.estrellas:
            b = int(170 + 85 * math.sin(self.t * 0.04 + fase))
            pygame.draw.rect(pantalla, (b, b, min(255, b + 25)), (x, y, tam, tam))
    
    def _dibujar_grietas(self, pantalla):
        if not self.grietas:
            return
        oscuro, claro = self.grietas_color
        pulso = 0.5 + 0.5 * math.sin(self.t * 0.05)
        color = _mezclar(oscuro, claro, pulso)
        for x, dy in self.grietas:
            sx = (x + int(self.suelo['off'])) % W
            y = SUELO + dy - 20
            puntos = [(sx, y), (sx + 10, y + 8), (sx + 4, y + 16), (sx + 16, y + 24)]
            pygame.draw.lines(pantalla, color, False, puntos, 3)
            arte.resplandor(pantalla, sx + 8, y + 12, 26, claro, 0.18 + 0.15 * pulso)
            
    def _dibujar_luces(self, pantalla):
        for luz in self.luces:
            base_x = (luz['x'] + int(self.medio['off'])) % ANCHO_PROPS
            for cx in (base_x, base_x - ANCHO_PROPS):
                if not (-70 < cx < W + 70):
                    continue
                if luz['tipo'] == 'antorcha':
                    pygame.draw.rect(pantalla, (84,66,58), (cx - 3, SUELO - 70, 6, 66))
                    tiembla = math.sin(self.t * 0.3 + luz['x']) * 3
                    pygame.draw.polygon(pantalla, (60,48,44), [(cx - 10, SUELO - 74), (cx - 4 + tiembla, SUELO - 94), (cx + tiembla, SUELO - 108), (cx + 5 + tiembla, SUELO - 92), (cx + 4, SUELO - 74)])
                    pygame.draw.polygon(pantalla, (255,220,100), [(cx - 4, SUELO - 74), (cx + tiembla * 0.5, SUELO - 96), (cx + 4, SUELO - 74)])
                    arte.resplandor(pantalla, cx, SUELO - 84, 120, (255,140,40), 0.55 + 0.12 * math.sin(self.t * 0.2 + luz['x']))
                else:
                    arte.resplandor(pantalla, cx, SUELO - 34, 90, (120,200,255), 0.4 + 0.15 * math.sin(self.t * 0.06 + luz['x']))
    def _dibujar_aves(self, pantalla):
        for a in self.aves:
            x, y, g = int(a['x']), int(a['y']), a['g']
            ala = math.sin(a['fase']) * 6 * g
            if self.murcielagos:
                ala = math.sin(a['fase']) * 8
                pygame.draw.polygon(pantalla, a['color'], [(x - 3, y - 3), (x - 12, y - 9 + ala), (x - 24, y - 2 + ala * 0.6), (x - 16, y + 3), (x - 9, y + 1), (x - 4, y + 6), (x, y + 3), (x + 4, y + 6), (x + 9, y + 1), (x + 16, y + 3), (x + 24, y - 2 + ala * 0.6), (x + 12, y - 9 + ala), (x + 3, y - 3)])
            else:
                pygame.draw.lines(pantalla, a['color'], False, [(x - 12 * g, y - ala), (x, y + 2 * g), (x + 12 * g, y - ala)], 3)
    
    def dibujar(self, pantalla):
        pantalla.blit(self.cielo, (0, 0))
        if self.estrellas:
            self._dibujar_estrellas(pantalla)
        
        atras = getattr(self, '_atras_%d' % self.nivel, None)
        if atras:
            atras(pantalla)
        
        for nube in self.nubes:
            pantalla.blit(nube['spr'], (int(nube['x']), nube['y']))
        for capa in self.capas:
            _blit_capa(pantalla, capa)
        
        sobre = getattr(self, '_sobre_%d' % self.nivel, None)
        if sobre:
            sobre(pantalla)
        
        _blit_capa(pantalla, self.suelo)
        self._dibujar_grietas(pantalla)
        _blit_capa(pantalla, self.medio)
        self._dibujar_luces(pantalla)
        self._dibujar_aves(pantalla)
        
        adelante = getattr(self, '_adelante_%d' % self.nivel, None)
        if adelante:
            adelante(pantalla)
            

         

        
        
            
            
            
                
                
            
        
    
            
                                  



    
        

        
            
            
    
        
        
            