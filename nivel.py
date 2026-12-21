# -*- coding: utf-8 -*-
"""
Created on Mon Mar 23 19:33:14 2026

@author: Neo-PC
"""

import pygame
import random
import math
from config import *
from obstaculo import Obstaculo
from jefe import Jefe
from jefe_ent import JefeEnt
from jefe_golem import JefeGolem
from jefe_dragon import JefeDragon
from jefe_reina import JefeReina
from jefe_caballero import JefeCaballero
from jefe_soberano import JefeSoberano

#Clase de jefes que se usan en el juego
TIPOS_JEFE = {'Ent': JefeEnt, 'Golem': JefeGolem, 'Dragon': JefeDragon, 'Reina': JefeReina, 'Caballero': JefeCaballero, 'Soberano': JefeSoberano}

#Fichero con niveles utilizados en el juego
class Nivel:
    def __init__(self, numero, mundo):
        self.numero = numero
        self.mundo = mundo
        self.config = Niveles[numero]
        
        #Estado del nivel
        self.completado = False
        self.tiempo_inicio = pygame.time.get_ticks()
        self.tiempo_limite = self.config['Tiempo_limite']
        self.tiempo_restante = self.tiempo_limite
        
        self.mundo.iniciar_cronometro()
        
        #Elementos que se encuentran en el nivel
        self.obstaculos = []
        self.monedas = []
        
        #Generacion de obstaculos
        self.enemigos_restantes = {'Bloque': self.config['Enemigos']['Bloque'], 'Andante': self.config['Enemigos']['Andante'], 'Volador': self.config['Enemigos']['Volador']}
        
        #Timer para generacion continua
        self.ultimo_tiempo_generacion = pygame.time.get_ticks()
        self.tiempo_entre_generaciones = 2000 
        
        #Contador de oleadas
        self.oleada_actual = 0
        
        #Jefe final nivel 1
        self.tiene_jefe = numero in Jefes
        self.jefe = None
        self.jefe_derrotado = False
        
        #Como se generan los elementos
        self.generar_monedas()
        
        #Para debugear
        print(f"\n=== NIVEL {self.config['Nombre']} ===")
        print(f"Enemigos por generar: {self.enemigos_restantes}")
        
        #Generamos la primera oleada
        self.generar_oleada()
        
        
    # def generar_oleada(self):
    #     #Generamos enemigos para el nivel
    #     self.oleada_actual += 1
        
    #     #Calculo de cuantos enemigos se generan
    #     total_restantes = sum(self.enemigos_restantes.values())
    #     if total_restantes <= 0:
    #         return
        
    #     #Numero de enemigos por oleada
    #     num_enemigos = min(random.randint(2,5), total_restantes)
    #     print(f"\n --- Oleada {self.oleada_actual} ---")
    #     print(f"Generando {num_enemigos} enemigos")
        
    #     for i in range(num_enemigos):
    #         #Tipo de enemigo
    #         tipos_disponibles = []
    #         if self.enemigos_restantes['Bloque'] > 0:
    #             tipos_disponibles.append('Bloque')
    #         if self.enemigos_restantes['Andante'] > 0:
    #             tipos_disponibles.append('Andante')
    #         if self.enemigos_restantes['Volador'] > 0:
    #             tipos_disponibles.append('Volador')
                
    #         if not tipos_disponibles:
    #             break
            
    #         tipo = random.choice(tipos_disponibles)
            
    #         #Posiciones en los que aparecen los enemigos
    #         if len(self.obstaculos) > 0:
    #             #Aparicion despues del ultimo enemigo
    #             ultimo_x = max([o.x for o in self.obstaculos])
    #             x = ultimo_x + random.randint(300, 600)
    #         else:
    #             x = Ventana_ancho + random.randint(100, 300)
             
    #         #Bloque    
    #         if tipo == 'Bloque':
    #             if random.random() < 0.7:
    #                 y = self.mundo.suelo_y - Enemigos['Bloque']['Alto']
    #             else:
    #                 y = random.randint(200, 500)
            
    #         elif tipo == 'Andante':
    #             y = self.mundo.suelo_y - Enemigos['Andante']['Alto']
            
    #         #Volador
    #         else:
    #             y = random.randint(100, 400)
                
    #         #Se crea el enemigo
    #         self.obstaculos.append(Obstaculo(tipo, x, y, self.numero + 1))
    #         self.enemigos_restantes[tipo] -= 1
    #         print(f" - {tipo} en posicion x = {x: .0f}")
        
    #     #Se muestran enemigos resatntes
    #     print(f"Restantes: {self.enemigos_restantes}")
    
    def tipo_aleatorio(self):
        #Tipo de enmigo se elige segun las proporciones de config.py
        tipos = ['Bloque', 'Andante', 'Volador']
        pesos = [self.config['Enemigos'][tipo] for tipo in tipos]
        return random.choices(tipos, weights=pesos)[0]
    
    def generar_oleada(self):
        #Generacion continua
        if len(self.obstaculos) > 0:
            ultimo_x = max([o.x for o in self.obstaculos])
        else:
            ultimo_x = None
        
        #Separacion de los enemigos
        reduccion = 1 - 0.25 * (self.mundo.progreso / 100)
        sep_min = int (300 * reduccion)
        sep_max = int(600 * reduccion)
        
        #Se crean si hay mas sitio
        while ultimo_x is None or ultimo_x + sep_max <= Ventana_ancho + 500:
            tipo = self.tipo_aleatorio()
            
            if ultimo_x is None:
                x = Ventana_ancho + random.randint(100, 300)
            else:
                x = ultimo_x + random.randint(sep_min, sep_max)
            
            if tipo == 'Bloque':
                if random.random() < 0.7:
                    y = self.mundo.suelo_y - Enemigos['Bloque']['Alto']
                else:
                    y = random.randint(200, 500)
            elif tipo == 'Andante':
                y = self.mundo.suelo_y - Enemigos['Andante']['Alto']
            else:
                y = random.randint(100, 400)
            
            self.obstaculos.append(Obstaculo(tipo, x, y, self.numero + 1))
            ultimo_x = x
                    
    
    def generar_monedas(self):
        #Generamos monedas a utilizar en el juego
        for i in range(self.config['Monedas']):
            x=Ventana_ancho + random.randint(50, 6000)
            y=random.randint(150, 500)
            self.monedas.append({'x':x, 'y':y, 'radio': 12, 'animacion': 0, 'recolectada': False, 'tipo': 'normal'})
            
        #Moneda de invencibilidad
        cantidad_especiales = max(3, self.config['Monedas'] // 10)
        for i in range(cantidad_especiales):
            x=Ventana_ancho + random.randint(200, 6000)
            y=random.randint(150, 450)
            self.monedas.append({'x':x, 'y':y, 'radio': 15, 'animacion': 0, 'recolectada': False, 'tipo': 'invencible'})
    
    def actualizar(self, jugador, balas):
        #Actualizamos el nivel
        
        #Tiempo
        tiempo_actual = pygame.time.get_ticks()
        tiempo_transcurrido = (tiempo_actual - self.tiempo_inicio) // 1000
        self.tiempo_restante = max(0, self.tiempo_limite - tiempo_transcurrido)
        
        # #Generacion de nuevas oleadas
        # total_restantes = sum(self.enemigos_restantes.values())
        # if total_restantes > 0:
        #     if tiempo_actual - self.ultimo_tiempo_generacion > self.tiempo_entre_generaciones:
        #         self.generar_oleada()
        #         self.ultimo_tiempo_generacion = tiempo_actual
        #         #Reducimos tiempo entre oleadas durante el nivel
        #         if self.tiempo_entre_generaciones > 800:
        #             self.tiempo_entre_generaciones -= 50
        
        #Generacion continua de enemigos
        if self.jefe is None and self.mundo.progreso < 100:
            self.generar_oleada()
        
        #Actualizamos obstaculos
        for obstaculo in self.obstaculos[:]:
            if not obstaculo.activo:
                self.obstaculos.remove(obstaculo)
                continue
            
            #Movemos el obstaculo segun la velocidad del nivel
            obstaculo.x += self.mundo.velocidad
            obstaculo.actualizar(self.mundo.velocidad)
            
            #Verificamos el daño hecho por las balas
            for bala in balas[:]:
                puntos = obstaculo.recibir_daño_bala(bala)
                if puntos > 0:
                    jugador.puntuacion += puntos
                    if bala in balas:
                        balas.remove(bala)
            
            #Verificamos la colision con el jugador
            if obstaculo.colisionar_jugador(jugador):
                if not obstaculo.activo:
                    if obstaculo in self.obstaculos:
                        self.obstaculos.remove(obstaculo)
        
                
        #Monedas
        for moneda in self.monedas[:]:
            if moneda['recolectada']:
                self.monedas.remove(moneda)
                continue
            
            #Movimiento del mundo
            moneda['x'] += self.mundo.velocidad
            moneda['animacion'] = (moneda['animacion'] + 0.2) % (3.14 * 2)
            
            #Las monedas se eliminan cuando salen de la pantalla
            if moneda['x'] < -50:
                self.monedas.remove(moneda)
                continue
            
            #Verificamos la recoleccion por parte del jugador
            moneda_rect = pygame.Rect(moneda['x'] - moneda['radio'], moneda['y'] - moneda['radio'], moneda['radio'] * 2, moneda['radio'] * 2)
            
            if moneda_rect.colliderect(jugador.rect):
                moneda['recolectada'] = True
                if moneda.get('tipo') == 'invencible':
                    jugador.activar_invencibilidad_moneda()
                    jugador.puntuacion += 100
                    print("Invencible")
                else:
                    jugador.recolectar_moneda()
        
        
        #Generar nuevas monedas
        if len(self.monedas) < 20:
            nuevas_monedas = random.randint(3, 8)
            for i in range(nuevas_monedas):
                x=Ventana_ancho + random.randint(50, 800)
                y= random.randint(150, 500)
                tipo = 'invencible' if random.random() < 0.08 else 'normal'
                radio = 15 if tipo == 'invencible' else 12
                self.monedas.append({'x':x, 'y':y, 'radio': radio, 'animacion':0, 'recolectada': False, 'tipo': tipo})
        
        #Jefe final
        if self.tiene_jefe and self.mundo.progreso >= 100 and not self.jefe_derrotado:
            if self.jefe is None:
                self.iniciar_jefe(jugador)
            jugador.puntuacion += self.jefe.actualizar(jugador, balas)
            if self.jefe.derrotado:
                self.jefe_derrotado = True
        
        #Nivel completado?
        elif self.mundo.progreso >= 100:
            self.completado = True
            jugador.puntuacion += self.tiempo_restante * 10
            print(f"\n Nivel Completado! Puntuacion: {jugador.puntuacion}")
        
        #Tiempo terminado?
        elif self.tiempo_restante <= 0:
            jugador.morir()
            print("\n Tiempo Agotado!")
    
    def dibujar(self,pantalla):
        #Elementos del nivel
        
        #Monedas
        for moneda in self.monedas:
            if not moneda['recolectada']:
                #Flotante
                y_offset = math.sin(moneda['animacion']) * 5
                x = int(moneda['x'])
                y = int(moneda['y'] + y_offset)
                
                if moneda.get('tipo') == 'invencible':
                    pulso = int(3+ math.sin(moneda['animacion']*2)*2)
                    pygame.draw.circle(pantalla,(0,100,200),(x,y),moneda['radio'] + pulso)
                    pygame.draw.circle(pantalla,Colores['Moneda_invencible'], (x,y),moneda['radio'])
                    pygame.draw.circle(pantalla,Colores['Moneda_invencible_brillo'],(x,y), moneda['radio'] - 4)
                
                    #Simbolo central de la moneda
                    pygame.draw.circle(pantalla, (255,255,255), (x,y), 4)
                else:    
                    #Moneda exterior
                    pygame.draw.circle(pantalla, Colores['Moneda'], (int(moneda['x']),int(moneda['y'] + y_offset)), moneda['radio'])
                    
                    #Moneda interior
                    pygame.draw.circle(pantalla, (255,230,0), (int(moneda['x']), int(moneda['y'] + y_offset)), moneda['radio']-4)
                    #Centro de la moneda
                    pygame.draw.circle(pantalla, (255,200,0), (int(moneda['x']), int(moneda['y'] + y_offset)), moneda['radio']-8)
                
        #Obstaculos
        for obstaculo in self.obstaculos:
            obstaculo.dibujar(pantalla)
        
        #Jefe final
        if self.jefe:
            self.jefe.dibujar(pantalla)
            
    def iniciar_jefe(self, jugador):
        #Comienzo del combate
        config_jefe = Jefes[self.numero]
        clase_jefe = TIPOS_JEFE.get(config_jefe.get('Tipo'), Jefe)
        self.jefe = clase_jefe(config_jefe, self.mundo.suelo_y)
        jugador.recargar_misiles(3)
        
        #Desaparecen enemigos
        for tipo in self.enemigos_restantes:
            self.enemigos_restantes[tipo] = 0
        self.obstaculos = [o for o in self.obstaculos if o.x < Ventana_ancho]
        
        #Balas extras
        jugador.recargar_balas(config_jefe.get('Balas_extra', 10))
        print(f"\n JEFE FINAL: {self.jefe.nombre}")
        