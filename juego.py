# -*- coding: utf-8 -*-
"""
Created on Sat Mar 28 15:12:53 2026

@author: Neo-PC
"""

import pygame
import sys
import math
from config import *
from jugador import Jugador
from mundo import Mundo
from nivel import Nivel
from misil import crear_imagen_misil, dibujar_misil
import arte
from menu import MenuPrincipal
from hud import dibujar_hud
from mando import Mando

#Fichero con las funciones principales del juego
class Juego:
    def __init__(self):
        pygame.init()
        pygame.font.init()
        
        #Ventana principal del juego
        self.pantalla_real = pygame.display.set_mode((Ventana_ancho,Ventana_alto), pygame.SCALED | pygame.FULLSCREEN)
        self.ancho_real, self.alto_real = self.pantalla_real.get_size()
        self.pantalla = pygame.Surface((Ventana_ancho, Ventana_alto))
        pygame.display.set_caption("Run Arcade")
        
        #FPS del juego
        self.reloj = pygame.time.Clock()
        
        #Estados principales del juego
        self.estado = 'MENU'
        self.nivel_actual = 0
        self.puntuacion_total = 0
        
        self.mensaje_preparacion = ""
        
        #Elementos del juego
        self.jugador = None
        self.mundo = None
        self.nivel = None
        self.balas = []
        
        #Fuentes del juego
        self.fuente_grande = pygame.font.Font(None,72)
        self.fuente_media = pygame.font.Font(None, 48)
        self.fuente_pequeña = pygame.font.Font(None, 36)
        self.fuente_muy_pequeña = pygame.font.Font(None, 24)
        self.menu = MenuPrincipal()
        self.mando = Mando()
        
        #Posicion del raton
        self.mouse_pos = (Ventana_ancho//2, Ventana_alto//2)
        self.bala_surf_base = pygame.Surface((Balas['Ancho'], Balas['Alto']), pygame.SRCALPHA)
        self.click_derecho = False
        self.bala_surf_base.fill(Colores['Bala'])
        pygame.draw.rect(self.bala_surf_base, (255,255,200), (0,0,Balas['Ancho'],Balas['Alto']),1)
        pygame.draw.rect(self.bala_surf_base, (255,255,150), (2,1,Balas['Ancho']-4,Balas['Alto']-2),1)
        
        
        #Inicializacion del juego
        self.inicializar_juego(mostrar_preparacion = False)
        
    def inicializar_juego(self, mostrar_preparacion = False):
        #Creacion del mundo del juego
        self.mundo = Mundo(self.nivel_actual)
        
        #Creacion del jugador
        suelo_y = Ventana_alto - 150
        self.jugador = Jugador(100, suelo_y - Config_Jugador['Alto'])
        
        #Creacion del nivel
        self.nivel = Nivel(self.nivel_actual, self.mundo)
        
        #Renovar en pantalla el numero de balas
        self.balas = []
        
        if hasattr(self, 'mando') and self.mando:
            self.mando.reiniciar_mira()
        
        if mostrar_preparacion:
            self.mensaje_preparacion = Niveles[self.nivel_actual]['Nombre']
            self.estado = 'Preparando Nivel'
    
    def reiniciar_cronometro_mundo(self):
        if self.mundo:
            self.mundo.iniciar_cronometro()
    
    def manejar_eventos(self):
        #Eventos del juego
        mouse_click = False
        self.click_derecho = False
        self.mando.actualizar()
        self.mando.publicar_teclas(self.estado, self.menu.pantalla_actual == 'principal')
        
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if evento.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN):
                self.mando.usar_raton()
                
            if evento.type == pygame.MOUSEMOTION:
                self.mouse_pos = self.convertir_coordenadas_raton(evento.pos)
            
            if self.estado == 'MENU':
                accion = self.menu.manejar_evento(evento, self.convertir_coordenadas_raton)
                if accion == 'iniciar':
                    self.mensaje_preparacion = Niveles[self.nivel_actual]['Nombre']
                    self.estado = 'Preparando Nivel'
                elif accion == 'salir':
                    pygame.quit()
                    sys.exit()
                continue
            
            if evento.type == pygame.KEYDOWN:
                #Menu del juego
                if self.estado == 'MENU':
                    if evento.key == pygame.K_RETURN:
                        self.mensaje_preparacion = Niveles[self.nivel_actual]['Nombre']
                        self.estado = 'Preparando Nivel'
                    elif evento.key == pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit()
                        
                elif self.estado == 'Preparando Nivel':
                    if evento.key == pygame.K_RETURN:
                        self.estado = 'JUGANDO'
                        #Se reinicia el contador de tiempo del nivel
                        self.nivel.tiempo_inicio = pygame.time.get_ticks()
                
                #Durante el juego
                elif self.estado == 'JUGANDO':
                    if evento.key == pygame.K_p:
                        self.estado = 'PAUSA'
                    elif evento.key == pygame.K_ESCAPE:
                        self.estado = 'MENU'
                
                elif self.estado == 'PAUSA':
                    if evento.key == pygame.K_p:
                        self.estado = 'JUGANDO'
                    elif evento.key == pygame.K_ESCAPE:
                        self.estado = 'MENU'
                
                #Juego completado o GAME OVER
                elif self.estado in ['GAME OVER', 'COMPLETADO']:
                    if evento.key == pygame.K_r:
                        self.nivel_actual = 0
                        self.puntuacion_total = 0
                        self.balas = []
                        self.inicializar_juego(mostrar_preparacion = False)
                        self.estado = 'JUGANDO'
                        self.nivel.tiempo_inicio = pygame.time.get_ticks()
                        
                        
            #Click para el raton del disparo
            if evento.type == pygame.MOUSEBUTTONDOWN and self.estado == 'JUGANDO':
                if evento.button == 1:
                    self.mouse_pos = self.convertir_coordenadas_raton(evento.pos)
                    mouse_click = True
                elif evento.button == 3:
                    self.mouse_pos = self.convertir_coordenadas_raton(evento.pos)
                    self.click_derecho = True
                    
            if evento.type == pygame.MOUSEBUTTONUP and self.estado == 'JUGANDO':
                if evento.button == 1:
                    mouse_click = False
        if self.estado == 'JUGANDO' and self.mando.modo_mando:
            if self.mando.pulsado.get('disparar'):
                mouse_click = True
            if self.mando.pulsado.get('misil'):
                self.click_derecho = True
            
        return mouse_click
    
    def actualizar(self, mouse_click):
        #Pantalla de carga
        if self.estado == 'CARGANDO':
            if pygame.time.get_ticks() - self.carga_inicio >= self.carga_duracion:
                self.estado = 'Preparando Nivel'
            return
        
        #Actualizacion del estado del jugador
        if self.estado != 'JUGANDO':
            return
        
        #Obtencion de las teclas presionadas
        # teclas = pygame.key.get_pressed()
        teclas = self.mando.combinar(pygame.key.get_pressed())
        if self.mando.modo_mando:
            self.mouse_pos = self.mando.punto_de_mira(self.jugador)
        
        #Actualizacion del jugador y obtancion de nuevas balas
        nuevas_balas = self.jugador.actualizar(teclas, mouse_click, self.mouse_pos, self.click_derecho)
        self.balas.extend(nuevas_balas)
        
        #Actualizacion dle mundo
        self.mundo.actualizar()
        
        #Actualizacion del nivel
        self.nivel.actualizar(self.jugador, self.balas)
        
        #Actualizacion de las balas
        for bala in self.balas[:]:
            if 'velocidad_x' in bala and 'velocidad_y' in bala:
                bala['x'] += bala['velocidad_x']
                bala['y'] += bala['velocidad_y']
            else:
                bala['x'] += bala.get('velocidad',15)
            
            #Eliminamos balas fuera de pantalla
            if bala['x'] < -100 or bala['x'] > Ventana_ancho + 100 or bala['y'] < -100 or bala['y'] > Ventana_alto + 100:
                self.balas.remove(bala)
                
        #Verificacion del estado del jugador : vivo o muerto
        if self.jugador.muerto:
            self.estado = 'GAME OVER'
            self.puntuacion_total += self.jugador.puntuacion
        
        #Verificacion del estado del nivel: completado o no
        elif self.nivel.completado:
            self.puntuacion_total += self.jugador.puntuacion
            
            #Siguiente nivel
            if self.nivel_actual < len(Niveles) - 1:
                self.nivel_actual += 1
                self.inicializar_juego(mostrar_preparacion = True)
                #Pantalla de carga entre niveles
                if self.nivel_actual in Pantallas_carga:
                    self.iniciar_carga()
            else:
                self.estado = 'COMPLETADO'
        elif self.jugador.muerto:
            self.estado = 'GAME OVER'
            self.puntuacion_total += self.jugador.puntuacion
       
    def dibujar(self):
        #Lo que aparece en pantalla
        
        if self.estado == 'MENU':
            self.dibujar_menu()
        elif self.estado == 'Preparando Nivel':
            self.dibujar_preparando_nivel()
        elif self.estado == 'CARGANDO':
            self.dibujar_carga()
        elif self.estado == 'JUGANDO':
            self.dibujar_juego()
        elif self.estado == 'PAUSA':
            self.dibujar_juego()
            self.dibujar_pausa()
        elif self.estado == 'GAME OVER':
            self.dibujar_juego()
            self.dibujar_game_over()
        elif self.estado == 'COMPLETADO':
            self.dibujar_juego()
            self.dibujar_completado()
        
        # if self.mundo:
        #     self.mundo.controlar_sonido_lluvia(self.estado == 'JUGANDO')
        
        if self.mundo:
            self.mundo.controlar_sonido_lluvia(self.estado == 'JUGANDO')
        arte.aplicar_crt(self.pantalla)
        if self.menu.mostrar_fps:
            fps = self.fuente_pequeña.render(f"FPS: {int(self.reloj.get_fps())}", True, (255,255,120))
            self.pantalla.blit(fps, (Ventana_ancho - fps.get_width() - 12, 8))
            
        self.presentar()
        
    def dibujar_menu(self):
        #Pantalla del menu principal
        self.menu.dibujar(self.pantalla)
        # #Fondo
        # self.pantalla.fill(Colores['Cielo'])
        
        # #Titulo
        # titulo = self.fuente_grande.render("RUN ARCADE", True, Colores['Jugador'])
        # sombra = self.fuente_grande.render("RUN ARCADE", True, Colores['Texto_sombra'])
        # self.pantalla.blit(sombra, (Ventana_ancho//2 - titulo.get_width()//2 + 3, 103))
        # self.pantalla.blit(titulo, (Ventana_ancho//2 - titulo.get_width()//2, 100))
        
        # #Subtitulo
        # subtitulo = self.fuente_media.render("Corre, Salta y Dispara", True, Colores['Texto'])
        # self.pantalla.blit(subtitulo, (Ventana_ancho//2 - subtitulo.get_width()//2,180))
        
        # #Controles
        # controles = [
        #     "CONTROLES:",
        #     "<-- --> / A D: Moverse",
        #     "ESPACIO / W : Saltar",
        #     "DOBLE ESPACIO: Dobrle salto",
        #     "Click Izquierdo: Disparar",
        #     "P: Pausar juego",
        #     "ESC : Volver al Menu"
        #     ]
        
        # for i, texto in enumerate(controles):
        #     render = self.fuente_pequeña.render(texto, True, Colores['Texto'])
        #     self.pantalla.blit(render, (Ventana_ancho//2 - render.get_width()//2, 250 + i * 35))
            
        # #Instrucciones para comenzar
        # comenzar = self.fuente_media.render("Presiona ENTER para comenzar", True, Colores['Jugador'])
        # self.pantalla.blit(comenzar, (Ventana_ancho//2 - comenzar.get_width()//2,500))
        
        # #Version
        # version = self.fuente_muy_pequeña.render("4 Niveles de Aventura", True, (200,200,200))
        # self.pantalla.blit(version, (Ventana_ancho//2 - version.get_width()//2, 580))
    
    def dibujar_preparando_nivel(self):
        #Congelamos el nivel
        self.mundo.dibujar(self.pantalla)
        self.nivel.dibujar(self.pantalla)
        self.jugador.dibujar(self.pantalla)
        
        #Panel semitransparente
        overlay = pygame.Surface((Ventana_ancho, Ventana_alto), pygame.SRCALPHA)
        overlay.fill((0,0,0,180))
        self.pantalla.blit(overlay, (0,0))
        
        texto_preparacion = self.fuente_media.render("Preparate para el", True, Colores['Texto'])
        texto_nivel = self.fuente_grande.render(f"{self.mensaje_preparacion}", True, Colores['Moneda'])
        texto_instruccion = self.fuente_pequeña.render("Presiona Enter para comenzar", True, Colores['Texto'])
        
        #Posiciones centrales
        ancho_prep = texto_preparacion.get_width()
        ancho_nivel = texto_nivel.get_width()
        ancho_inst = texto_instruccion.get_width()
        
        y_centro = Ventana_alto // 2
        self.pantalla.blit(texto_preparacion, (Ventana_ancho//2 - ancho_prep//2, y_centro - 80))
        self.pantalla.blit(texto_nivel, (Ventana_ancho//2 - ancho_nivel//2, y_centro - 20))
        self.pantalla.blit(texto_instruccion, (Ventana_ancho//2 - ancho_inst//2, y_centro + 50))
    
    def dibujar_juego(self):
        #Juego en progreso
        
        #Mundo
        self.mundo.dibujar(self.pantalla)
        
        #Nivel
        self.nivel.dibujar(self.pantalla)
        
        #Balas
        for bala in self.balas:
            if bala.get('tipo') == 'misil':
                if not hasattr(self, 'misil_imagen'):
                    self.misil_imagen = crear_imagen_misil()
                dibujar_misil(self.pantalla, bala, self.misil_imagen)
            elif 'angulo' in bala:             
                #Rotacion de la bala segun el angulo
                angulo_grados = -math.degrees(bala['angulo'])
                bala_rotada = pygame.transform.rotate(self.bala_surf_base, angulo_grados)
                
                #Rectangulo centrado
                rect = bala_rotada.get_rect(center = (bala['x'] + bala['ancho']//2, bala['y'] + bala['alto']//2))
                self.pantalla.blit(bala_rotada, rect)
            else:
                pygame.draw.rect(self.pantalla, bala['color'], (bala['x'], bala['y'], bala['ancho'], bala['alto']))
            
        #Jugador
        self.jugador.dibujar(self.pantalla)
        # if self.mando.modo_mando and self.estado == 'JUGANDO':
        #     self.mando.dibujar_mira(self.pantalla, self.mouse_pos)
        
        #Interfaz
        self.dibujar_interfaz()
        #arte.aplicar_crt(self.pantalla)
        
    def dibujar_interfaz(self):
        #Interfaz del usuario
        dibujar_hud(self.pantalla, self.jugador, self.nivel, self.mundo, self.nivel_actual)
        # #Panel superior
        # panel = pygame.Surface((Ventana_ancho, 80), pygame.SRCALPHA)
        # panel.fill((0,0,0,128))
        # self.pantalla.blit(panel,(0,0))
        
        # #Vidas
        # vidas_texto = self.fuente_pequeña.render(f"VIDAS: {self.jugador.vidas}", True, Colores['Barra_vida'])
        # self.pantalla.blit(vidas_texto, (20,10))
        
        # #Balas
        # balas_texto = self.fuente_pequeña.render(f"BALAS: {self.jugador.balas}", True, Colores['Bala'])
        # self.pantalla.blit(balas_texto, (20,45))
        
        # #Misiles
        # misiles_texto = self.fuente_pequeña.render(f"MISILES: {self.jugador.misiles}", True, (255,120,80))
        # self.pantalla.blit(misiles_texto, (410,10))
        
        # #Puntos
        # puntos_texto = self.fuente_pequeña.render(f"PUNTOS: {self.jugador.puntuacion}", True, Colores['Texto'])
        # self.pantalla.blit(puntos_texto, (200, 10))
        
        # #Monedas 
        # monedas_texto = self.fuente_pequeña.render(f"MONEDAS: {self.jugador.monedas}", True, Colores['Moneda'])
        # self.pantalla.blit(monedas_texto, (200, 45))
        
        # #Nivel
        # nivel_nombre = Niveles[self.nivel_actual]['Nombre']
        # nivel_texto = self.fuente_pequeña.render(f"NIVEL: {nivel_nombre}", True, Colores['Texto'])
        # self.pantalla.blit(nivel_texto, (Ventana_ancho - 300, 10))
        
        # #Tiempo
        # minutos = self.nivel.tiempo_restante // 60
        # segundos = self.nivel.tiempo_restante % 60
        # tiempo_texto = self.fuente_pequeña.render(f"TIEMPO: {minutos:02d}:{segundos:02d}", True, Colores['Texto'])
        # self.pantalla.blit(tiempo_texto, (Ventana_ancho - 300, 45))
        
        # #Barra de progreso
        # barra_x = Ventana_ancho//2 - 100
        # barra_y = 65
        # barra_ancho = 200
        # barra_alto = 10
        
        # pygame.draw.rect(self.pantalla, (100,100,100), (barra_x, barra_y, barra_ancho, barra_alto), 2)
        
        # relleno_ancho = int(barra_ancho * (self.mundo.progreso / 100))
        # pygame.draw.rect(self.pantalla, Colores['Texto'], (barra_x, barra_y, relleno_ancho, barra_alto))
        
        # pygame.draw.rect(self.pantalla, Colores['Texto'], (barra_x, barra_y, barra_ancho, barra_alto), 2)
        
        
        
    def dibujar_pausa(self):
        #Pausa del juego
        overlay = pygame.Surface((Ventana_ancho, Ventana_alto), pygame.SRCALPHA)
        overlay.fill((0,0,0,150))
        self.pantalla.blit(overlay, (0,0))
        
        pausa = self.fuente_grande.render("PAUSA", True, Colores['Texto'])
        self.pantalla.blit(pausa, (Ventana_ancho//2 - pausa.get_width()//2, Ventana_alto//2 - 50))
        
        continuar = self.fuente_media.render("Presiona P para continuar", True, Colores['Jugador'])
        self.pantalla.blit(continuar, (Ventana_ancho//2 - continuar.get_width()//2, Ventana_alto//2 + 30))
        
    def dibujar_game_over(self):
        #Game over
        overlay = pygame.Surface((Ventana_ancho, Ventana_alto), pygame.SRCALPHA)
        overlay.fill((0,0,0,200))
        self.pantalla.blit(overlay, (0,0))
        
        game_over = self.fuente_grande.render("GAME OVER", True, (255, 50, 50))
        self.pantalla.blit(game_over, (Ventana_ancho//2 - game_over.get_width()//2, Ventana_alto//2 - 80))
        
        puntos = self.fuente_media.render(f"PUNTUACION: {self.jugador.puntuacion}", True, Colores['Texto'])
        self.pantalla.blit(puntos, (Ventana_ancho//2 - puntos.get_width()//2, Ventana_alto//2 - 20))
        
        nivel = self.fuente_pequeña.render(f"NIVEL ALCANZADO: {self.nivel_actual + 1}", True, Colores['Texto'])
        self.pantalla.blit(nivel, (Ventana_ancho//2 - nivel.get_width()//2, Ventana_alto//2 + 20))
        
        reiniciar = self.fuente_pequeña.render("Presiona R para reiniciar", True, Colores['Texto'])
        self.pantalla.blit(reiniciar, (Ventana_ancho//2 - reiniciar.get_width()//2, Ventana_alto//2 + 80))
        
    def dibujar_completado(self):
        #Cuando el nivel se complete en el juego
        overlay = pygame.Surface((Ventana_ancho, Ventana_alto), pygame.SRCALPHA)
        overlay.fill((0,0,0,200))
        self.pantalla.blit(overlay, (0,0))
        
        completado = self.fuente_grande.render("JUEGO COMPLETADO", True, Colores['Moneda'])
        self.pantalla.blit(completado, (Ventana_ancho//2 - completado.get_width()//2, Ventana_alto//2 - 80))
        
        puntos = self.fuente_media.render(f"PUNTUACION TOTAL: {self.puntuacion_total}", True, Colores['Texto'])
        self.pantalla.blit(puntos, (Ventana_ancho//2 - puntos.get_width()//2, Ventana_alto//2 - 20))
        
        reiniciar = self.fuente_pequeña.render("Presiona R para jugar de nuevo", True, Colores['Texto'])
        self.pantalla.blit(reiniciar, (Ventana_ancho//2 - reiniciar.get_width()//2, Ventana_alto//2 + 40))
        
    def ejecutar(self):
        #Bucle principal
        while True:
            mouse_click = self.manejar_eventos()
            self.actualizar(mouse_click)
            self.dibujar()
            self.reloj.tick(FPS)
            
    def presentar(self):
        if(self.ancho_real, self.alto_real) == (Ventana_ancho, Ventana_alto):
            self.pantalla_real.blit(self.pantalla, (0,0))
            pygame.display.flip()
            return
        
        ratio_objetivo = Ventana_ancho / Ventana_alto
        ratio_pantalla = self.ancho_real / self.alto_real
        
        if ratio_pantalla > ratio_objetivo:
            alto_dest = self.alto_real
            ancho_dest = int(alto_dest * ratio_objetivo)
        else:
            ancho_dest = self.ancho_real
            alto_dest = int(ancho_dest / ratio_objetivo)
        
        #Escalamos
        escalada = pygame.transform.smoothscale(self.pantalla, (ancho_dest, alto_dest))
        
        #Centramos el fondo
        self.pantalla_real.fill((0,0,0))
        x = (self.ancho_real - ancho_dest) // 2
        y = (self.alto_real - alto_dest) // 2
        self.pantalla_real.blit(escalada, (x,y))
                    
        pygame.display.flip()
        
    def convertir_coordenadas_raton(self, pos_real):
        ratio_objetivo = Ventana_ancho / Ventana_alto
        ratio_pantalla = self.ancho_real / self.alto_real
        
        if ratio_pantalla > ratio_objetivo:
            alto_dest = self.alto_real
            ancho_dest = int(alto_dest * ratio_objetivo)
        else:
            ancho_dest = self.ancho_real
            alto_dest = int(ancho_dest / ratio_objetivo)
            
        offset_x = (self.ancho_real - ancho_dest) // 2
        offset_y = (self.alto_real - alto_dest) // 2
        
        x = (pos_real[0] - offset_x) * Ventana_ancho / ancho_dest
        y = (pos_real[1] - offset_y) * Ventana_alto / alto_dest
        
        return (x,y)
        
    def iniciar_carga(self):
        datos = Pantallas_carga[self.nivel_actual]
        self.carga_inicio = pygame.time.get_ticks() 
        self.carga_duracion = datos['Duracion']
        self.carga_consejo = datos['Consejo']
        self.estado = 'CARGANDO'
    
    def dibujar_carga(self):
        self.pantalla.fill((20,20,40))
        tiempo = pygame.time.get_ticks() - self.carga_inicio
        progreso = min(1, tiempo / self.carga_duracion)
        centro = Ventana_ancho // 2

        titulo = self.fuente_grande.render("Cargando", True, Colores['Texto'])
        puntos = self.fuente_grande.render("." * (1 + (tiempo // 400) % 3), True, Colores['Texto'])
        titulo_x = centro - titulo.get_width() // 2
        self.pantalla.blit(titulo, (titulo_x, 180))
        self.pantalla.blit(puntos, (titulo_x + titulo.get_width(), 180))
        nombre = self.fuente_media.render((self.mensaje_preparacion), True, (255,215,0))
        self.pantalla.blit(nombre, (centro - nombre.get_width() // 2, 260))
        
        #Barra de progreso
        barra_ancho = 500
        barra_alto = 24
        barra_x = centro - barra_ancho // 2
        barra_y = 400
        pygame.draw.rect(self.pantalla, (50,50,70), (barra_x, barra_y, barra_ancho, barra_alto))
        pygame.draw.rect(self.pantalla, Colores['Barra_vida'], (barra_x, barra_y, int(barra_ancho * progreso), barra_alto))
        pygame.draw.rect(self.pantalla, (255,255,255), (barra_x, barra_y, barra_ancho, barra_alto), 2)
        
        
        # #Corredor que avanza por la barra
        # salto = abs(math.sin(tiempo * 0.012)) * 14
        # corredor_x = barra_x + int(barra_ancho * progreso) - 10
        # pygame.draw.rect(self.pantalla, Colores['Jugador'], (corredor_x, barra_y - 36 - int(salto), 20, 32))
        
        #Porcentaje y consejo
        porcentaje = self.fuente_pequeña.render(f"{int(progreso * 100)}%", True, Colores['Texto'])
        self.pantalla.blit(porcentaje, (centro - porcentaje.get_width() // 2, barra_y + 40))
        consejo = self.fuente_muy_pequeña.render((self.carga_consejo), True, (200,200,220))
        self.pantalla.blit(consejo, (centro - consejo.get_width() // 2, 540))
        