# -*- coding: utf-8 -*-
"""
Created on Thu Dec 24 16:45:49 2026

@author: Neo-PC
"""

#Clase de mando
import math
import pygame
from config import Ventana_ancho, Ventana_alto

try:
    from pygame._sdl2 import controller as _controller
except Exception:
    _controller = None
    
ZONA_MUERTA = 0.30
DISTANCIA_MIRA = 260

def _constante(nombre, defecto):
    return getattr(pygame, nombre, defecto)

class TeclasCombinadas:
    def __init__(self, teclas, mando):
        self.teclas = teclas
        self.mando = mando
    
    def __getitem__(self, teclas):
        if self.teclas[teclas]:
            return True
        return self.mando.tecla_virtual(teclas)
    
class Mando:
    def __init__(self):
        self.dispositivo = None
        self.tipo = None
        self.nombre = ''
        self.modo_mando = False
        self.contador = 0
        
        self.izq_x = 0.0
        self.izq_y = 0.0
        self.der_x = 0.0
        self.der_y = 0.0
        self.dir_horizontal = 1
        self.dir_apuntado = (1.0, 0.0)
        self.mira_x = None
        self.mira_y = None
        self.velocidad_mira = 25.0
        
        self.botones = {}
        self.previo = {}
        self.previos = {}
        self.pulsado = {}
        self.ignorar_salto = False
        
        if _controller is not None:
            try:
                _controller.init()
            except Exception:
                pass
        self._buscar()
    
    #Direccion del mando
    def _buscar(self):
        self._cerrar()
        if _controller is not None:
            try:
                for i in range(_controller.get_count()):
                    if _controller.is_controller(i):
                        self.dispositivo = _controller.Controller(i)
                        self.tipo = 'controller'
                        self.nombre = str(self.dispositivo.name)
                        return
            except Exception:
                self.dispositivo = None
        
        try:
            if pygame.joystick.get_count() > 0:
                joystick = pygame.joystick.Joystick(0)
                joystick.init()
                self.dispositivo = joystick
                self.tipo = 'joystick'
                self.nombre = joystick.get_name()
        except Exception:
            self.dispositivo = None
    
    def _cerrar(self):
        if self.dispositivo is not None and self.tipo == 'controller':
            try:
                self.dispositivo.quit()
            except Exception:
                pass
        self.dispositivo = None
        self.tipo = None
        self.nombre = ''
    
    def _sigue_conectado(self):
        try:
            if self.tipo == 'controller':
                return bool(self.dispositivo.attached())
            return pygame.joystick.get_count() > 0
        except Exception:
            return False
    
    @property
    def conectado(self):
        return self.dispositivo is not None
    
    #Lectura del estado
    def _leer_controller(self):
        d = self.dispositivo
        
        def eje(nombre, defecto):
            return d.get_axis(_constante(nombre, defecto)) / 32768.0
        
        def boton(nombre, defecto):
            return bool(d.get_button(_constante(nombre, defecto)))
        
        return {
                'lx': eje('CONTROLLER_AXIS_LEFTX', 0), 'ly': eje('CONTROLLER_AXIS_LEFTY', 1), 
                'rx': eje('CONTROLLER_AXIS_RIGHTX', 2), 'ry': eje('CONTROLLER_AXIS_RIGHTY', 3),
                'l2': max(0.0, eje('CONTROLLER_AXIS_TRIGGERLEFT', 4)), 'r2': max(0.0, eje('CONTROLLER_AXIS_TRIGGERRIGHT', 5)),
                'a': boton('CONTROLLER_BUTTON_A', 0), 'b': boton('CONTROLLER_BUTTON_B', 1), 'x': boton('CONTROLLER_BUTTON_X', 2), 'y': boton('CONTROLLER_BUTTON_Y', 3),
                'back': boton('CONTROLLER_BUTTON_BACK', 4), 'start': boton('CONTROLLER_BUTTON_START', 6),
                'l1': boton('CONTROLLER_BUTTON_LEFTSHOULDER', 9), 'r1': boton('CONTROLLER_BUTTON_RIGHTSHOULDER', 10),
                'up': boton('CONTROLLER_BUTTON_DRAD_UP', 11), 'down': boton('CONTROLLER_BUTTON_DRAD_DOWN', 12), 'left': boton('CONTROLLER_BUTTON_DRAD_LEFT', 13), 'right': boton('CONTROLLER_BUTTON_DRAD_RIGHT', 14)
                }
    
    
    def _leer_joystick(self):
        j = self.dispositivo
        n_ejes = j.get_numaxes()
        n_botones = j.get_numbuttons()
        
        def eje(i):
            return j.get_axis(i) if i < n_ejes else 0.0
        
        def boton(i):
            return bool(j.get_button(i)) if i < n_botones else False
        
        hx, hy = (0,0)
        if j.get_numhats() > 0:
            hx, hy = j.get_hat(0)
        return {
                'lx': eje(0),
                'ly': eje(1),
                'rx': eje(2) if n_ejes >= 4 else 0.0,
                'ry': eje(3) if n_ejes >= 4 else 0.0,
                'l2': 0.0,
                'r2': 0.0,
                'a': boton(0),
                'b': boton(1),
                'x': boton(2),
                'y': boton(3),
                'l1': boton(4),
                'r1': boton(5),
                'back': boton(6),
                'start': boton(7),
                'up': hy > 0,
                'down': hy < 0,
                'left': hx < 0,
                'right': hx > 0,
                }
    
    @staticmethod
    def _zona_muerta(x,y):
        magnitud = math.hypot(x, y)
        if magnitud < ZONA_MUERTA:
            return 0.0, 0.0
        magnitud = min(1.0, magnitud)
        factor = (magnitud - ZONA_MUERTA) / (1 - ZONA_MUERTA)
        return x / math.hypot(x, y) * factor, y / math.hypot(x, y) * factor
    
    def actualizar(self):
        self.contador += 1
        if self.dispositivo is None:
            if self.contador % 60 == 0:
                self._buscar()
            self.botones = {}
            self.pulsado = {}
            return
        if self.contador % 60 == 0 and not self._sigue_conectado():
            self._cerrar()
            self.botones = {}
            self.pulsado = {}
            self._poner_modo(False)
            return
        
        try:
            raw = self._leer_controller() if self.tipo == 'controller' else self._leer_joystick()
        except Exception:
            return
        
        self.izq_x, self.izq_y = self._zona_muerta(raw['lx'], raw['ly'])
        self.der_x, self.der_y = self._zona_muerta(raw['rx'], raw['ry'])
        
        actuales = {
                    'saltar': raw['a'],
                    'disparar': raw['r2'] > 0.5 or raw['r1'] or raw['x'],
                    'misil': raw['l2'] > 0.5 or raw['l1'] or raw['b'],
                    'inicio': raw['start'],
                    'atras': raw['back'],
                    'aceptar': raw['a'],
                    'cancelar': raw['b'],
                    'izquierda': raw['left'] or self.izq_x < -0.35,
                    'derecha': raw['right'] or self.izq_x > 0.35,
                    'arriba': raw['up'] or self.izq_y < -0.6,
                    'abajo': raw['down'] or self.izq_y > 0.6,
                    }
        
        if self.ignorar_salto:
            if raw['a']:
                actuales['saltar'] = False
            else:
                self.ignorar_salto = False
        
        self.pulsado = {nombre: valor and not self.previos.get(nombre, False) for nombre, valor in actuales.items()}
        self.previos = actuales
        self.botones = actuales
        
        if any(self.pulsado.values()) or abs(self.izq_x) > 0.1 or abs(self.der_x) > 0.1 or abs(self.der_y) > 0.1:
            self._poner_modo(True)
        
        if actuales['izquierda'] and not actuales['derecha']:
            self.dir_horizontal = -1
        elif actuales['derecha'] and not actuales['izquierda']:
            self.dir_horizontal = 1
        
        if self.der_x != 0 or self.der_y != 0:
            norma = math.hypot(self.der_x, self.der_y)
            self.dir_apuntado = (self.der_x / norma, self.der_y / norma)
        else:
            self.dir_apuntado = (float(self.dir_horizontal), 0.0)
        
    #Integracion con el juego
    def _poner_modo(self, activo):
        if self.modo_mando != activo:
            self.modo_mando = activo
        try:
            pygame.mouse.set_visible(not activo)
        except Exception:
            pass
    
    def usar_raton(self):
        if self.modo_mando:
            self._poner_modo(False)
            self.reiniciar_mira()
    
    def tecla_virtual(self, tecla):
        if self.dispositivo is None or not self.modo_mando:
            return False
        if tecla in (pygame.K_LEFT, pygame.K_a):
            return self.botones.get('izquierda', False)
        if tecla in (pygame.K_RIGHT, pygame.K_d):
            return self.botones.get('derecha', False)
        if tecla in (pygame.K_SPACE, pygame.K_w, pygame.K_UP):
            return self.botones.get('saltar', False)
        return False
    
    def combinar(self, teclas):
        if self.dispositivo is None:
            return teclas
        return TeclasCombinadas(teclas, self)
    
    def punto_de_mira(self, jugador):
        # cx = jugador.x + jugador.ancho / 2
        # cy = jugador.y + jugador.alto / 2
        # return (cx + self.dir_apuntado[0] * DISTANCIA_MIRA, cy + self.dir_apuntado[1] * DISTANCIA_MIRA)
        if self.mira_x is None or self.mira_y is None:
            self.mira_x = jugador.x + jugador.ancho / 2
            self.mira_y = jugador.y + jugador.alto / 2
        
        self.mira_x += self.der_x * self.velocidad_mira
        self.mira_y += self.der_y * self.velocidad_mira
        
        self.mira_x = max(10, min(Ventana_ancho - 10, self.mira_x))
        self.mira_y = max(90, min(Ventana_alto - 10, self.mira_y))
        
        cx = jugador.x + jugador.ancho / 2
        cy = jugador.y + jugador.alto / 2
        dx = self.mira_x - cx
        dy = self.mira_y - cy
        norma = math.hypot(dx, dy)
        
        if norma > 1e-6:
            self.dir_apuntado = (dx / norma, dy / norma)
        
        return (self.mira_x, self.mira_y)
    
    def reiniciar_mira(self):
        self.mira_x = None
        self.mira_y = None
    
    def publicar_teclas(self, estado, en_menu_principal):
        p = self.pulsado
        if not p:
            return
        
        def pulsar(tecla):
            pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key = tecla, mod = 0, unicode = '', scancode = 0))
            
        if estado == 'MENU':
            if p.get('arriba'):
                pulsar(pygame.K_UP)
            if p.get('abajo'):
                pulsar(pygame.K_DOWN)
            if p.get('aceptar') or p.get('inicio'):
                pulsar(pygame.K_RETURN)
                self.ignorar_salto = True
            if p.get('cancelar') and not en_menu_principal:
                pulsar(pygame.K_ESCAPE)
        elif estado == 'Preparando Nivel':
            if p.get('aceptar') or p.get('inicio'):
                pulsar(pygame.K_RETURN)
                self.ignorar_salto = True
        elif estado == 'JUGANDO':
            if p.get('inicio'):
                pulsar(pygame.K_p)
            if p.get('atras'):
                pulsar(pygame.K_ESCAPE)
        elif estado == 'PAUSA':
            if p.get('inicio'):
                pulsar(pygame.K_p)
            if p.get('atras'):
                pulsar(pygame.K_ESCAPE)
        elif estado in ('GAME OVER', 'COMPLETADO'):
            if p.get('aceptar') or p.get('inicio'):
                pulsar(pygame.K_r)
                self.ignorar_salto = True
    def dibujar_mira(self, pantalla, punto):
        x = int(max(10, min(pantalla.get_width() - 10, punto[0])))
        y = int(max(90, min(pantalla.get_height() - 10, punto[1])))
        for color, grosor in (((20,10,30), 5), ((255,230,90), 3)):
            pygame.draw.circle(pantalla, color, (x,y), 13, grosor - 1)
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                pygame.draw.line(pantalla, color, (x + dx * 9, y + dy * 9), (x + dx * 20, y + dy * 20), grosor)
    